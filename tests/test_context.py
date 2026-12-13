"""Tests for chat context (follow-up questions): retrieval, routing, cache and prompt.

The LLM is mocked: no API calls.
"""

import pytest

import improved
from brewbuddy import config, llm
from brewbuddy.llm import LLMResult
from brewbuddy.retrieval import DAMAGE_KB_ID, MEDICAL_KB_ID, Retriever
from brewbuddy.router import LLM, ORDER_FOLLOWUP, choose_route, find_order_number

HANDOVER_CHAT = [
    {"role": "user", "content": "Where is my order?"},
    {"role": "assistant", "content": config.ORDER_HANDOVER_REPLY},
]


def chat_about(user_message: str) -> list[dict]:
    """A one-exchange history: the customer said this, Brew Buddy replied."""
    return [{"role": "user", "content": user_message}, {"role": "assistant", "content": "(reply)"}]


@pytest.fixture(scope="module")
def retriever():
    return Retriever()


@pytest.fixture
def bot(monkeypatch, tmp_path):
    calls = []

    def fake_chat(model, system, user, reasoning_effort=None, history=None):
        calls.append({"model": model, "system": system, "user": user, "history": history})
        return LLMResult("mock answer", 100, 20, 0.0, {"prompt_tokens": 100, "completion_tokens": 20})

    monkeypatch.setattr(improved, "chat", fake_chat)
    b = improved.BrewBuddy(cache_path=str(tmp_path / "cache.db"))
    b.calls = calls
    return b


# --- Order number after the hand-over (the screenshot case) ----------------------------

@pytest.mark.parametrize("message,number", [
    ("1234", "1234"), ("#1234", "1234"), ("DB10231", "DB10231"),
    ("my order number is DB-10231", "DB-10231"),
])
def test_find_order_number(message, number):
    assert find_order_number(message) == number


@pytest.mark.parametrize("message", ["the 250 g beans", "200 ml bottle", "hello"])
def test_pack_sizes_are_not_order_numbers(message):
    assert find_order_number(message) is None


def test_order_number_after_handover_gets_fixed_reply_without_llm(bot):
    r = bot.answer("1234", HANDOVER_CHAT)
    assert r["route"] == ORDER_FOLLOWUP and r["model"] is None
    assert r["answer"] == config.ORDER_FOLLOWUP_REPLY.format(order="1234")
    assert (r["input_tokens"], r["output_tokens"]) == (0, 0)
    assert bot.calls == [] and bot.cache.count() == 0


def test_order_number_without_handover_goes_to_the_llm(bot):
    r = bot.answer("1234")  # no history: we never asked for an order number
    assert r["route"] == LLM and len(bot.calls) == 1


def test_other_reply_after_handover_goes_to_the_llm_with_history(bot):
    r = bot.answer("I don't have it", HANDOVER_CHAT)
    assert r["route"] == LLM
    assert bot.calls[0]["history"] == HANDOVER_CHAT


def test_order_status_still_gets_the_handover_mid_chat(bot):
    r = bot.answer("Where is my order?", chat_about("How do I make cold brew?"))
    assert r["answer"] == config.ORDER_HANDOVER_REPLY and bot.calls == []


# --- Safety rules over the whole window -------------------------------------------------

def test_medical_earlier_in_chat_keeps_kb003_and_big_model(retriever):
    history = chat_about("I'm pregnant")
    result = retriever.retrieve_with_history("can I drink your cold brew?", history)
    assert result.entries[0].id == MEDICAL_KB_ID and result.is_medical
    assert choose_route("can I drink your cold brew?", result, history).model == config.BIG_MODEL


def test_damage_earlier_in_chat_keeps_kb018(retriever):
    result = retriever.retrieve_with_history("what should I do?", chat_about("My cold brew bottle arrived leaking"))
    assert result.entries[0].id == DAMAGE_KB_ID and result.is_complaint


def test_assistant_messages_do_not_trigger_safety_flags(retriever):
    # Only the customer's own words count; Brew Buddy mentioning a doctor is not a medical question.
    history = [{"role": "user", "content": "hi"}, {"role": "assistant", "content": "ask your doctor"}]
    assert not retriever.retrieve_with_history("What is espresso?", history).is_medical


def test_order_status_is_judged_on_the_current_message_only(retriever):
    result = retriever.retrieve_with_history("Do you sell instant coffee?", chat_about("Where is my order?"))
    assert not result.is_order_status


# --- Follow-up search ---------------------------------------------------------------------

def test_vague_follow_up_searches_with_the_previous_message(retriever):
    result = retriever.retrieve_with_history("how much is it?", chat_about("Do you have hazelnut cold brew?"))
    assert result.entries[0].id == "kb-021" and not result.low_confidence
    assert "follow-up" in result.context


def test_clear_question_mid_chat_keeps_its_own_search(retriever):
    question = "What are your delivery charges?"
    alone = retriever.retrieve(question)
    in_chat = retriever.retrieve_with_history(question, chat_about("How do I make cold brew at home?"))
    assert [e.id for e in in_chat.entries] == [e.id for e in alone.entries]
    assert in_chat.context == ""


# --- Prompt, LLM call and cache -----------------------------------------------------------

def test_no_history_gives_exactly_the_single_question_prompt(bot, retriever):
    """Regression guard: the official eval (single questions) must see the old prompt."""
    question = "Can I pause my subscription?"
    bot.answer(question)
    assert bot.calls[0]["system"] == improved.build_system_prompt(retriever.retrieve(question))
    assert improved.HISTORY_NOTE not in bot.calls[0]["system"]
    assert bot.calls[0]["history"] is None


def test_follow_up_sends_history_and_history_note(bot):
    history = chat_about("Do you have hazelnut cold brew?")
    r = bot.answer("how much is it?", history)
    assert bot.calls[0]["history"] == history
    assert improved.HISTORY_NOTE in bot.calls[0]["system"]
    assert r["history_messages"] == 2


def test_follow_ups_never_use_the_shared_cache(bot):
    bot.answer("How do I make cold brew at home?")                      # first message: cached
    assert bot.cache.count() == 1
    r = bot.answer("How do I make cold brew at home?", chat_about("hi"))  # same text mid-chat
    assert r["route"] == LLM and len(bot.calls) == 2                    # not served from cache
    bot.answer("Can I pause my subscription?", chat_about("hi"))
    assert bot.cache.count() == 1                                       # and nothing new stored


def test_llm_messages_put_history_between_system_and_new_message():
    msgs = llm.build_messages("SYS", "new", chat_about("old"))
    assert [m["role"] for m in msgs] == ["system", "user", "assistant", "user"]
    assert msgs[1]["content"] == "old" and msgs[-1]["content"] == "new"
    assert llm.build_messages("SYS", "q") == [{"role": "system", "content": "SYS"},
                                              {"role": "user", "content": "q"}]
