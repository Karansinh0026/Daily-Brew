"""Knowledge-base retrieval (BM25) plus the safety rules from CLAUDE.md.

Safety rules (must never be removed):
  1. Medical-looking questions ALWAYS include kb-003.
  2. Order-status questions are flagged so they get the fixed hand-over (no LLM).
  3. Low retrieval confidence is flagged so we say "not sure" instead of guessing.
  4. Complaints are never sent to the generic "not sure" reply, and reports of a
     damaged/leaking/wrong item ALWAYS include kb-018 (the damaged-item policy).
     (Added after eval Q7 failed in run v1; see README.)
In a chat, rules 1 and 4 also look at the customer's earlier messages
(Retriever.retrieve_with_history), so a follow-up never loses kb-003 / kb-018.

Ranking uses BM25. Confidence uses word coverage (how many of the question's
meaningful words appear in the best entry), because on the dev questions the raw
BM25 score overlapped between in-scope and off-topic questions and coverage did not.
"""

import glob
import os
import re
from dataclasses import dataclass, replace

from rank_bm25 import BM25Okapi

from brewbuddy import config

KB_DIR = "kb"
MEDICAL_KB_ID = "kb-003"
DAMAGE_KB_ID = "kb-018"


@dataclass
class KBEntry:
    id: str
    topic: str
    text: str


@dataclass
class RetrievalResult:
    entries: list[KBEntry]   # what goes into the prompt, best first
    top_score: float         # BM25 score of the best match (0 if nothing matched)
    coverage: float          # share of the question's words found in the best match (0..1)
    is_medical: bool
    is_complaint: bool
    is_damage_report: bool
    is_order_status: bool
    low_confidence: bool
    # How earlier chat messages changed this result ("" = they didn't). For the results log.
    context: str = ""


# --- Text processing ---------------------------------------------------------------

# Common words that carry no topic meaning. Hinglish fillers included because
# customers mix Hindi and English ("cold brew kitne din chalega?").
STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "be", "been", "it", "its", "of", "to", "in",
    "on", "for", "and", "or", "i", "me", "my", "you", "your", "we", "our", "do", "does",
    "can", "how", "what", "which", "this", "that", "with", "at", "by", "from", "there",
    "any", "much", "many", "after", "have", "has", "will", "should", "would", "please",
    "am", "about", "really", "ever", "going", "so", "just", "very", "also", "if", "but",
    "hai", "hain", "ka", "ki", "ke", "ko", "mein", "me", "se", "kya", "kitna", "kitni",
    "kitne", "kaise", "aur", "bhi", "toh", "to", "ye", "yeh", "wo", "woh",
}

# A small, general Hinglish -> English word list so BM25 can match English KB text.
# Written as common vocabulary, not copied from the eval questions; the README
# notes that two eval questions benefit from it.
HINGLISH_TO_ENGLISH = {
    "din": "days", "chalega": "last", "chalti": "last", "rakhe": "store",
    "rakhna": "store", "rakhu": "store", "banaye": "make", "banana": "make",
    "banau": "make", "daam": "price", "keemat": "price", "kimat": "price",
    "paise": "price", "wapas": "refund", "vapas": "refund", "toota": "damaged",
    "tuta": "damaged", "kharab": "damaged", "dabba": "jar", "sasta": "offer",
    "chai": "coffee", "garam": "hot", "thanda": "cold", "doodh": "milk", "pani": "water",
}


def simple_stem(word: str) -> str:
    """Very small suffix stripper so 'opening'/'opened' match 'open'.

    Deliberately crude (no library): strips one of -ing, -ed, -s on longer words,
    then a final "e", so arrive / arrives / arrived / arriving all become "arriv".
    (Without the "e" step, "arrived" -> "arriv" but "arrives" -> "arrive": no match.)
    """
    for suffix in ("ing", "ed", "s"):
        if len(word) > len(suffix) + 3 and word.endswith(suffix):
            word = word[: -len(suffix)]
            break
    if len(word) > 4 and word.endswith("e"):
        word = word[:-1]
    return word


def tokenize(text: str) -> list[str]:
    """Lowercase, split into words, translate Hinglish words, drop stopwords, stem."""
    # The KB writes prices as "₹399" and never says "price", so treat ₹ as the word "price".
    text = text.lower().replace("₹", " price ")
    words = re.findall(r"[a-z0-9]+", text)
    words = [HINGLISH_TO_ENGLISH.get(w, w) for w in words]
    # Single letters (e.g. the "s" in "what's") carry no meaning.
    return [simple_stem(w) for w in words if w not in STOPWORDS and len(w) > 1]


# --- Safety rule 1: medical-looking questions -----------------------------------------------

# English and Hinglish terms. A false positive only adds kb-003 (harmless);
# a false negative could let the model give medical advice, so we lean broad.
MEDICAL_PATTERNS = [
    r"\bpregnan", r"\bbreast ?feed", r"\blactat", r"\bheart\b", r"\bcardiac\b",
    r"\bblood pressure\b", r"\bbp\b", r"\bhypertension\b", r"\bmedicine", r"\bmedication",
    r"\bmeds\b", r"\btablets?\b", r"\bpills?\b", r"\bdoctor", r"\bdiabet", r"\bhealth condition",
    # Hinglish
    r"\bdil\b", r"\bdawai\b", r"\bdawa\b", r"\bdavai\b", r"\bdava\b", r"\bgarbh",
    r"\bbimari\b", r"\bbeemari\b", r"\bsugar (?:ki bimari|patient|hai)\b",
]


def is_medical(question: str) -> bool:
    """True if the question looks health/medical related."""
    q = question.lower()
    return any(re.search(p, q) for p in MEDICAL_PATTERNS)


# --- Safety rule 4: complaints and damaged-item reports -----------------------------------

# Signs that the customer is upset. Angry messages are full of words that are in
# no KB entry ("worst", "angry"), so word coverage is unfairly low for them.
COMPLAINT_PATTERNS = [
    r"\bangry\b", r"\bfurious\b", r"\bworst\b", r"\bterrible\b", r"\bhorrible\b",
    r"\bpathetic\b", r"\bridiculous\b", r"\bunacceptable\b", r"\bdisappointed\b",
    r"\bfrustrat", r"\bcomplain", r"\bscam\b", r"!!",
    # Hinglish
    r"\bbekaar\b", r"\bbekar\b", r"\bghatiya\b", r"\bbakwas\b",
]
# Reports of a product problem that kb-018 (damaged / leaking / wrong item) covers.
DAMAGE_PATTERNS = [
    r"\bdamag", r"\bbroken\b", r"\bbroke\b", r"\bleak", r"\bcracked\b", r"\bspill",
    r"\bwrong (?:item|product|order|flavou?r)\b",
    # Hinglish
    r"\btoota\b", r"\btuta\b", r"\btooti\b", r"\btuti\b", r"\bkharab\b",
]


def is_damage_report(question: str) -> bool:
    """True if the customer reports a damaged, leaking or wrong item."""
    q = question.lower()
    return any(re.search(p, q) for p in DAMAGE_PATTERNS)


def is_complaint(question: str) -> bool:
    """True if the message sounds upset or reports a damaged/wrong item."""
    q = question.lower()
    return is_damage_report(q) or any(re.search(p, q) for p in COMPLAINT_PATTERNS)


# --- Safety rule 2: order-status questions -------------------------------------------------

ORDER_WORDS = r"\b(?:order|orders|package|parcel|delivery|shipment|courier)\b"
# Phrases that ask "where is it / why hasn't it come" (not general policy questions).
STATUS_CUES = [
    r"\bwhere\b", r"\bwhen will\b", r"\bstatus\b", r"\btrack", r"\blate\b", r"\bdelay",
    r"\bstill (?:waiting|not)\b", r"\bnot (?:yet )?(?:arrived|received|delivered|come|reached)\b",
    r"n't (?:arrived|received|come|reached|been delivered|got)\b",
    r"\bnever (?:got|received|arrived|came|reached)\b",
    # Hinglish: "order kab aayega", "order kahan hai", "abhi tak nahi aaya"
    r"\bkab\b", r"\bkahan?\b", r"\babhi tak\b",
    r"\b(?:nahi|nahin|nhi|nai) (?:aaya|aya|mila|pahuncha|pohcha)\b",
]


def is_order_status(question: str) -> bool:
    """True if the customer is asking about the status of their own order."""
    q = question.lower()
    if re.search(r"\btrack(?:ing)? (?:my|the) order\b|\border status\b|\bwhere(?:'s| is) my\b", q):
        return True
    return bool(re.search(ORDER_WORDS, q)) and any(re.search(c, q) for c in STATUS_CUES)


# --- KB loading and search ------------------------------------------------------------------------

def load_kb_entries(kb_dir: str = KB_DIR) -> list[KBEntry]:
    """Read every kb/*.txt file ('id:', 'topic:', 'text:' lines) into KBEntry objects."""
    entries = []
    for path in sorted(glob.glob(os.path.join(kb_dir, "*.txt"))):
        fields = {}
        with open(path, encoding="utf-8") as f:
            for line in f:
                if ": " in line:
                    key, value = line.split(": ", 1)
                    fields[key.strip()] = value.strip()
        entries.append(KBEntry(id=fields["id"], topic=fields["topic"], text=fields["text"]))
    return entries


class Retriever:
    """BM25 index over the KB. Build once, then call retrieve() per question."""

    def __init__(self, entries: list[KBEntry] | None = None):
        self.entries = entries if entries is not None else load_kb_entries()
        # Index topic + text so a word like "storage" or "offers" also matches.
        doc_tokens = [tokenize(e.topic + " " + e.text) for e in self.entries]
        self.bm25 = BM25Okapi(doc_tokens)
        self.by_id = {e.id: e for e in self.entries}
        self.words_by_id = {e.id: set(t) for e, t in zip(self.entries, doc_tokens)}

    def coverage(self, question: str, entry: KBEntry) -> float:
        """Share of the question's meaningful words that appear in this entry (0..1)."""
        tokens = tokenize(question)
        if not tokens:
            return 0.0
        return sum(t in self.words_by_id[entry.id] for t in tokens) / len(tokens)

    def search(self, question: str, k: int) -> list[tuple[KBEntry, float]]:
        """Top-k entries with a positive BM25 score, best first."""
        tokens = tokenize(question)
        if not tokens:
            return []
        scores = self.bm25.get_scores(tokens)
        ranked = sorted(zip(self.entries, scores), key=lambda pair: pair[1], reverse=True)
        return [(e, float(s)) for e, s in ranked[:k] if s > 0]

    def retrieve(self, question: str) -> RetrievalResult:
        """Apply the search and all three safety rules to one question."""
        medical = is_medical(question)
        hits = self.search(question, config.RETRIEVAL_TOP_K)
        top_score = hits[0][1] if hits else 0.0
        entries = [e for e, _ in hits]
        coverage = self.coverage(question, entries[0]) if entries else 0.0

        complaint = is_complaint(question)
        damage = is_damage_report(question)
        return RetrievalResult(
            entries=self.pin_safety_entries(entries, medical, damage),
            top_score=top_score,
            coverage=coverage,
            is_medical=medical,
            is_complaint=complaint,
            is_damage_report=damage,
            is_order_status=is_order_status(question),
            low_confidence=is_low_confidence(coverage, medical, complaint),
        )

    def pin_safety_entries(self, entries: list[KBEntry], medical: bool, damage: bool) -> list[KBEntry]:
        """Put kb-003 (rule 1) and kb-018 (rule 4) first when needed, then the best other hits."""
        pinned = []
        if medical:
            pinned.append(self.by_id[MEDICAL_KB_ID])   # safety rule 1
        if damage:
            pinned.append(self.by_id[DAMAGE_KB_ID])    # safety rule 4
        if not pinned:
            return entries
        others = [e for e in entries if e not in pinned]
        return (pinned + others)[: config.RETRIEVAL_TOP_K]

    def retrieve_with_history(self, question: str, history: list[dict] | None = None) -> RetrievalResult:
        """retrieve() for a message that may be a follow-up in a chat.

        history: earlier messages, oldest first ({"role", "content"}). With no earlier
        customer message this is exactly retrieve(question).
          - Follow-up search: if the message alone matches nothing ("how long does it
            last?"), search again together with the customer's previous message.
          - Safety rules 1 and 4 look at every customer message in the window, so
            "I'm pregnant" -> "can I drink your cold brew?" still gets kb-003.
          - Order status is judged on the current message only; otherwise every message
            after an order question would get the hand-over again.
        """
        result = self.retrieve(question)
        earlier = [m["content"] for m in (history or []) if m["role"] == "user"]
        if not earlier:
            return result

        notes = []
        if result.low_confidence:
            combined = self.retrieve(earlier[-1] + " " + question)
            if not combined.low_confidence:
                result = replace(combined, is_order_status=result.is_order_status)
                notes.append("follow-up search with previous message")

        medical = result.is_medical or any(is_medical(m) for m in earlier)
        damage = result.is_damage_report or any(is_damage_report(m) for m in earlier)
        complaint = result.is_complaint or any(is_complaint(m) for m in earlier)
        if medical and not result.is_medical:
            notes.append("medical earlier in chat")
        if complaint and not result.is_complaint:
            notes.append("complaint earlier in chat")

        return replace(
            result,
            entries=self.pin_safety_entries(result.entries, medical, damage),
            is_medical=medical,
            is_damage_report=damage,
            is_complaint=complaint,
            low_confidence=is_low_confidence(result.coverage, medical, complaint),
            context="; ".join(notes),
        )


def is_low_confidence(coverage: float, medical: bool, complaint: bool) -> bool:
    """True if no KB entry closely matches (a hint for the model, not a fixed reply).

    Medical questions and complaints are never "low confidence": kb-003 / kb-018 tell
    the model what to say, and an upset customer deserves a real reply (apology + next
    step), not the generic "not sure" message.
    """
    return (not medical) and (not complaint) and coverage < config.MIN_WORD_COVERAGE
