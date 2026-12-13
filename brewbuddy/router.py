"""Decide how to answer a question: fixed reply (no LLM), small model or big model.

Order of checks matters: the order-status safety rule comes first, so those
questions never reach a model. Low retrieval confidence is NOT a gate any more
(it used to send "hello" to a fixed "not sure" reply); it goes to the small model,
and the prompt tells it how to handle greetings, off-topic and unknown questions.
"""

import re
from dataclasses import dataclass

from brewbuddy import config
from brewbuddy.retrieval import RetrievalResult

ORDER_HANDOVER = "order_handover"
ORDER_FOLLOWUP = "order_followup"
LLM = "llm"


@dataclass
class Route:
    kind: str           # ORDER_HANDOVER, ORDER_FOLLOWUP or LLM
    model: str | None   # None when no LLM is called
    reason: str         # short explanation, saved in the results for review
    order_number: str | None = None  # only for ORDER_FOLLOWUP: the number the customer sent


# Something that looks like an order number: optional "#", up to 4 letters, optional
# "-", then 4+ digits. Matches "1234", "#1234", "DB10231", "DB-10231". 4 digits, not 3,
# so pack sizes in a sentence ("the 250 g beans", "200 ml") are not mistaken for one.
ORDER_NUMBER_PATTERN = r"#?\b[A-Za-z]{0,4}-?\d{4,}\b"


def find_order_number(message: str) -> str | None:
    """The first order-number-like token in the message, or None."""
    match = re.search(ORDER_NUMBER_PATTERN, message)
    return match.group(0).lstrip("#") if match else None


def last_bot_message(history: list[dict] | None) -> str | None:
    """Text of Brew Buddy's most recent reply in the chat, or None."""
    for m in reversed(history or []):
        if m["role"] == "assistant":
            return m["content"]
    return None


# Common Hindi words written in Roman script. If any appear, treat the question as
# Hinglish: the big model is more reliable at understanding and replying in it.
HINGLISH_MARKERS = {
    "hai", "hain", "kya", "kitna", "kitni", "kitne", "kaise", "kab", "kahan", "mein",
    "nahi", "nahin", "chalega", "chahiye", "kyun", "kaun", "aur", "bhi", "mera", "meri",
    "mujhe", "aap", "sakte", "sakta", "karna", "karu", "din",
}


def is_hinglish(question: str) -> bool:
    """True if the question contains common Hindi words in Roman script."""
    words = set(re.findall(r"[a-z]+", question.lower()))
    return bool(words & HINGLISH_MARKERS)


def choose_route(question: str, retrieval: RetrievalResult,
                 history: list[dict] | None = None) -> Route:
    """Pick the cheapest way to answer that is still safe and good enough.

    retrieval should come from Retriever.retrieve_with_history, so its medical and
    complaint flags already cover the earlier messages of the chat.
    """
    # Safety rule 2: order status -> fixed hand-over, never the LLM.
    if retrieval.is_order_status:
        return Route(ORDER_HANDOVER, None, "order status: fixed hand-over (kb-004)")
    # The customer answers the hand-over with their order number: fixed thank-you
    # (still no LLM). The comparison is exact because the hand-over is a fixed text.
    order_number = find_order_number(question)
    if order_number and last_bot_message(history) == config.ORDER_HANDOVER_REPLY:
        return Route(ORDER_FOLLOWUP, None, "order number after hand-over: fixed reply (kb-004, kb-020)",
                     order_number=order_number)
    # Big model only where a mistake is costly or the question is hard.
    if retrieval.is_medical:
        return Route(LLM, config.BIG_MODEL, "medical: big model")
    if retrieval.is_complaint:
        return Route(LLM, config.BIG_MODEL, "complaint: big model")
    if is_hinglish(question):
        return Route(LLM, config.BIG_MODEL, "hinglish: big model")
    if len(question.split()) > config.COMPLEX_QUESTION_WORDS:
        return Route(LLM, config.BIG_MODEL, "long question: big model")
    if retrieval.low_confidence:
        # Greetings, small talk, off-topic or general coffee questions: the small model
        # handles these well with the prompt's instructions (and the "no close match" hint).
        return Route(LLM, config.SMALL_MODEL, "no close KB match: small model")
    return Route(LLM, config.SMALL_MODEL, "simple question: small model")
