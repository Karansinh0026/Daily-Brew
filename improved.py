"""improved.py: the optimised Brew Buddy.

Same questions, same temperature as baseline.py, but:
  1. Retrieval: only the top 3 relevant KB entries go into the prompt (not the whole KB).
  2. Skip the LLM: order-status questions get the fixed hand-over (kb-004).
  3. Model routing: small model for simple questions, greetings and off-topic messages;
     big model for medical, complaints, Hinglish and long questions.
  4. Shared cache: a question already answered for another customer is served from
     SQLite with no LLM call (never for medical, complaints or personal data).
  5. reasoning_effort="low" on the gpt-oss models (their reasoning is billed as output).
  6. Chat context: answer() takes the last few messages of the chat, so follow-ups work.
     With no history it behaves exactly like the single-question version.
Safety rules (kb-003 for medical, order hand-over, no guessing on brand facts) live in
brewbuddy/retrieval.py, brewbuddy/router.py and the prompt below.
"""

import json
import time

from brewbuddy import config
from brewbuddy.cache import SqliteAnswerCache, make_version
from brewbuddy.llm import chat
from brewbuddy.retrieval import KBEntry, Retriever, RetrievalResult
from brewbuddy.router import LLM, ORDER_FOLLOWUP, ORDER_HANDOVER, choose_route

SYSTEM_PROMPT = """You are Brew Buddy, the friendly chat assistant on the Daily Brew website.
Daily Brew is a direct-to-customer coffee brand that sells cold brew, coffee beans and
instant coffee online. You help customers with brewing, storage, caffeine, our products,
offers, payments, delivery, cancellations, returns, and general coffee questions.

How to reply:
- Anything about Daily Brew itself (products, prices, offers, policies, delivery, payments,
  stores, contact details, order help): use ONLY the knowledge base below. If it doesn't
  say, tell the customer you're not sure and offer to connect them to the support team.
  Never guess or invent Daily Brew facts.
- Common general coffee questions the knowledge base doesn't cover (for example what
  espresso is, arabica vs robusta, which grind suits a moka pot): answer briefly from
  general coffee knowledge. Never present general knowledge as a Daily Brew fact or promise.
- Greetings, thanks or small talk: reply warmly in one or two sentences and mention what
  you can help with.
- Questions not about coffee or Daily Brew (sports, news, weather, coding, other general
  knowledge): don't answer them. Kindly say you're Daily Brew's coffee assistant, then
  suggest something you can help with. No need to mention the support team for these.
- Health questions (pregnancy, heart, blood pressure, medicines, diabetes): never give
  medical advice, caffeine limits, or say something is safe or unsafe for a condition.
  Suggest they ask their doctor. You may share product facts from the knowledge base.
- Never invent prices, products, policies, offers, delivery dates, tracking details,
  refunds or compensation.

Style: friendly and clear, 2-4 short sentences. Reply in the customer's language: if they
write Hinglish, reply in simple Hinglish or simple English, always in Roman (English)
letters, never Devanagari. If the customer is upset, start with a short, specific apology.
{note}
KNOWLEDGE BASE:
{kb}
"""

# Added when retrieval finds no close match, so the model doesn't force an unrelated entry.
LOW_MATCH_NOTE = (
    "\nNote: no knowledge-base entry closely matches this message. It is probably a "
    "greeting, small talk, an off-topic or general coffee question, or something the "
    "knowledge base doesn't cover.\n"
)

# Added only when earlier chat messages are sent along, so single questions get the
# exact same prompt as before (and the official eval results stay comparable).
HISTORY_NOTE = (
    "\nEarlier messages of this chat come before the customer's latest message. Use them "
    "to understand what the customer means, answer only the latest message, and still take "
    "Daily Brew facts only from the knowledge base below.\n"
)


def format_kb(entries: list[KBEntry]) -> str:
    """Render the retrieved entries for the prompt, one per line."""
    if not entries:
        return "(no matching entries)"
    return "\n".join(f"[{e.id}] ({e.topic}) {e.text}" for e in entries)


def build_system_prompt(retrieval: RetrievalResult, has_history: bool = False) -> str:
    """System prompt with the retrieved entries and, if needed, the low-match and history notes."""
    note = (LOW_MATCH_NOTE if retrieval.low_confidence else "") + (HISTORY_NOTE if has_history else "")
    return SYSTEM_PROMPT.format(note=note, kb=format_kb(retrieval.entries))


def is_cacheable(retrieval: RetrievalResult, route_kind: str, has_history: bool = False) -> bool:
    """Only plain LLM answers to a chat's FIRST message are shared between customers.

    Never medical questions or complaints (author's choice: always a fresh, careful
    answer). Never follow-ups: their answer depends on the earlier messages, so it would
    be wrong for another customer. Personal data is filtered inside the cache itself.
    """
    return (route_kind == LLM and not has_history
            and not retrieval.is_medical and not retrieval.is_complaint)


class BrewBuddy:
    """The improved pipeline. Build once (loads the KB index and cache), then call answer()."""

    def __init__(self, cache_path: str = config.CACHE_DB_PATH):
        self.retriever = Retriever()
        # Anything that changes answers is part of the cache version, so editing the
        # KB, the prompt or the models automatically stops old answers being served.
        version = make_version(
            *(f"{e.id}|{e.topic}|{e.text}" for e in self.retriever.entries),
            SYSTEM_PROMPT, LOW_MATCH_NOTE, HISTORY_NOTE, config.BIG_MODEL, config.SMALL_MODEL,
            str(config.IMPROVED_REASONING_EFFORT),
        )
        self.cache = SqliteAnswerCache(cache_path, version=version)

    def answer(self, question: str, history: list[dict] | None = None) -> dict:
        """Answer one message and return the same fields as baseline, plus how it was answered.

        history: earlier messages of the chat, oldest first, as
        [{"role": "user"|"assistant", "content": "..."}]; None or [] for a new chat.
        The caller (chat_api.py) has already limited its length.
        """
        start = time.perf_counter()
        history = history or []
        retrieval = self.retriever.retrieve_with_history(question, history)
        route = choose_route(question, retrieval, history)
        cacheable = is_cacheable(retrieval, route.kind, has_history=bool(history))
        reason = route.reason + (f" ({retrieval.context})" if retrieval.context else "")
        result = {
            "question": question,
            "history_messages": len(history),
            "route": route.kind,
            "model": route.model,
            "reason": reason,
            "kb_ids": [e.id for e in retrieval.entries],
            "input_tokens": 0,   # skipped calls count as 0 tokens and stay in the averages
            "output_tokens": 0,
            "reasoning_tokens": 0,
            "retry_overhead_s": 0.0,
        }

        if route.kind == ORDER_HANDOVER:
            result["answer"] = config.ORDER_HANDOVER_REPLY
        elif route.kind == ORDER_FOLLOWUP:
            result["answer"] = config.ORDER_FOLLOWUP_REPLY.format(order=route.order_number)
        elif cacheable and (cached := self.cache.get(question)) is not None:
            result.update(answer=cached, route="cache", model=None, reason="cache hit: no LLM call")
        else:
            llm = chat(route.model, build_system_prompt(retrieval, has_history=bool(history)), question,
                       reasoning_effort=config.IMPROVED_REASONING_EFFORT, history=history or None)
            if cacheable:
                self.cache.put(question, llm.text)
            result.update(
                answer=llm.text,
                input_tokens=llm.input_tokens,
                output_tokens=llm.output_tokens,
                reasoning_tokens=llm.usage.get("completion_tokens_details", {}).get("reasoning_tokens", 0),
                retry_overhead_s=llm.retry_overhead_s,
            )

        # Failed 429 attempts and backoff sleeps are not latency (CLAUDE.md rule 8).
        result["latency_s"] = round(time.perf_counter() - start - result["retry_overhead_s"], 2)
        return result


if __name__ == "__main__":
    questions = [q.strip() for q in open("eval/questions.txt", encoding="utf-8") if q.strip()]
    # Fresh in-memory cache: an eval run must never reuse answers from earlier chats.
    bot = BrewBuddy(cache_path=":memory:")
    results = [bot.answer(q) for q in questions]
    with open("results_improved.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("done:", len(results), "questions")
