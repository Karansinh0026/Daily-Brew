"""Tests for routing, the shared answer cache and the improved pipeline (LLM mocked)."""

import pytest

import improved
from brewbuddy import config
from brewbuddy.cache import SqliteAnswerCache, cache_key, contains_personal_data
from brewbuddy.llm import LLMResult
from brewbuddy.retrieval import MEDICAL_KB_ID, Retriever, is_complaint
from brewbuddy.router import LLM, ORDER_HANDOVER, choose_route, is_hinglish


@pytest.fixture(scope="module")
def retriever():
    return Retriever()


def route_for(retriever, question):
    return choose_route(question, retriever.retrieve(question))


# --- Router -------------------------------------------------------------------------

def test_order_status_gets_fixed_handover(retriever):
    route = route_for(retriever, "Where is my order?")
    assert route.kind == ORDER_HANDOVER and route.model is None


@pytest.mark.parametrize("message", ["hello", "thanks!", "What is the capital of France?", "what is espresso?"])
def test_no_kb_match_goes_to_small_model_not_a_fixed_reply(retriever, message):
    # The old word-coverage gate sent these to a fixed "not sure" reply.
    route = route_for(retriever, message)
    assert (route.kind, route.model) == (LLM, config.SMALL_MODEL)


def test_medical_goes_to_big_model(retriever):
    route = route_for(retriever, "Can I drink coffee if I have diabetes?")
    assert (route.kind, route.model) == (LLM, config.BIG_MODEL)


def test_complaint_goes_to_big_model(retriever):
    route = route_for(retriever, "The cold brew bottle was damaged, this is terrible")
    assert (route.kind, route.model) == (LLM, config.BIG_MODEL)


def test_hinglish_goes_to_big_model(retriever):
    route = route_for(retriever, "instant coffee jar kitne din chalega?")
    assert (route.kind, route.model) == (LLM, config.BIG_MODEL)


def test_simple_question_goes_to_small_model(retriever):
    route = route_for(retriever, "Can I pause my subscription?")
    assert (route.kind, route.model) == (LLM, config.SMALL_MODEL)


def test_order_status_wins_over_complaint(retriever):
    route = route_for(retriever, "This is ridiculous, where is my order??")
    assert route.kind == ORDER_HANDOVER


def test_detectors():
    assert is_complaint("worst service ever!!")
    assert not is_complaint("How do I make cold brew?")
    assert is_hinglish("refund kab milega?")
    assert not is_hinglish("How long does delivery take?")


# --- Prompt -----------------------------------------------------------------------------

def test_low_match_note_only_when_no_close_kb_match(retriever):
    assert improved.LOW_MATCH_NOTE in improved.build_system_prompt(retriever.retrieve("hello"))
    assert improved.LOW_MATCH_NOTE not in improved.build_system_prompt(
        retriever.retrieve("Can I pause my subscription?"))


# --- Cache unit tests -----------------------------------------------------------------------

class FakeClock:
    def __init__(self):
        self.now = 1_000_000.0

    def __call__(self):
        return self.now


@pytest.fixture
def db_path(tmp_path):
    return str(tmp_path / "cache.db")


def test_near_identical_questions_share_a_key():
    assert cache_key("How do I make cold brew at home?") == cache_key("how to make cold brew at home")


def test_negation_changes_the_key():
    assert cache_key("Is shipping free?") != cache_key("Is shipping not free?")


def test_answer_is_shared_across_instances_customer_a_then_b(db_path):
    SqliteAnswerCache(db_path, version="v1").put("How do I make cold brew at home?", "answer A")
    # A new instance on the same file = another request / a server restart.
    assert SqliteAnswerCache(db_path, version="v1").get("how to make cold brew at home") == "answer A"


def test_version_change_invalidates_old_answers(db_path):
    SqliteAnswerCache(db_path, version="v1").put("cold brew recipe", "old")
    new = SqliteAnswerCache(db_path, version="v2")  # e.g. the KB was edited
    assert new.get("cold brew recipe") is None
    assert new.count() == 0


def test_expired_answers_are_not_served(db_path):
    clock = FakeClock()
    cache = SqliteAnswerCache(db_path, version="v1", clock=clock)
    cache.put("cold brew recipe", "a")
    clock.now += config.CACHE_TTL_DAYS * 86_400 + 1
    assert cache.get("cold brew recipe") is None


def test_eviction_keeps_newest(db_path):
    clock = FakeClock()
    cache = SqliteAnswerCache(db_path, version="v1", max_entries=2, clock=clock)
    for q in ["cold brew price", "beans price", "instant coffee price"]:
        cache.put(q, q)
        clock.now += 1
    assert cache.count() == 2
    assert cache.get("cold brew price") is None
    assert cache.get("instant coffee price") == "instant coffee price"


@pytest.mark.parametrize("message", [
    "my email is asha@example.com, cold brew recipe?",
    "call me on 98765 00011 about cold brew",
    "order DB10231 cold brew question",
])
def test_personal_data_is_never_stored(db_path, message):
    assert contains_personal_data(message)
    cache = SqliteAnswerCache(db_path, version="v1")
    cache.put(message, "x")
    assert cache.count() == 0 and cache.get(message) is None


def test_plain_questions_are_not_personal_data():
    assert not contains_personal_data("How long does cold brew last after opening?")
    assert not contains_personal_data("Is shipping free above 499?")


def test_empty_question_never_cached(db_path):
    cache = SqliteAnswerCache(db_path, version="v1")
    cache.put("???", "x")
    assert cache.get("!!!") is None and cache.count() == 0


def test_memory_cache_starts_empty_and_works():
    cache = SqliteAnswerCache(":memory:", version="v1")
    assert cache.count() == 0
    cache.put("cold brew recipe", "a")
    assert cache.get("cold brew recipe") == "a"


# --- Improved pipeline (chat mocked) ----------------------------------------------------

@pytest.fixture
def bot(monkeypatch, db_path):
    calls = []

    def fake_chat(model, system, user, reasoning_effort=None, history=None):
        calls.append({"model": model, "system": system, "user": user, "effort": reasoning_effort,
                      "history": history})
        return LLMResult("mock answer", 100, 20, 0.0,
                         {"prompt_tokens": 100, "completion_tokens": 20,
                          "completion_tokens_details": {"reasoning_tokens": 5}})

    monkeypatch.setattr(improved, "chat", fake_chat)
    b = improved.BrewBuddy(cache_path=db_path)
    b.calls = calls
    return b


def test_order_status_makes_no_llm_call_and_is_not_cached(bot):
    r = bot.answer("My order hasn't arrived yet")
    assert bot.calls == [] and bot.cache.count() == 0
    assert r["answer"] == config.ORDER_HANDOVER_REPLY
    assert (r["input_tokens"], r["output_tokens"]) == (0, 0)


def test_greeting_gets_an_llm_reply_with_low_match_note(bot):
    r = bot.answer("hello")
    assert len(bot.calls) == 1 and bot.calls[0]["model"] == config.SMALL_MODEL
    assert improved.LOW_MATCH_NOTE in bot.calls[0]["system"]
    assert r["answer"] == "mock answer"


def test_medical_prompt_contains_kb003(bot):
    bot.answer("Is coffee okay with my BP medicine?")
    assert f"[{MEDICAL_KB_ID}]" in bot.calls[0]["system"]
    assert bot.calls[0]["model"] == config.BIG_MODEL


def test_prompt_has_only_top_k_entries(bot):
    bot.answer("Can I pause my subscription?")
    assert bot.calls[0]["system"].count("[kb-") <= config.RETRIEVAL_TOP_K


def test_uses_configured_reasoning_effort_and_records_usage(bot):
    r = bot.answer("Can I pause my subscription?")
    assert bot.calls[0]["effort"] == config.IMPROVED_REASONING_EFFORT
    assert (r["input_tokens"], r["output_tokens"], r["reasoning_tokens"]) == (100, 20, 5)


def test_repeat_question_is_served_from_cache(bot):
    bot.answer("How do I make cold brew at home?")
    r = bot.answer("how to make cold brew at home")
    assert len(bot.calls) == 1
    assert r["route"] == "cache" and r["input_tokens"] == 0 and r["answer"] == "mock answer"


@pytest.mark.parametrize("question", [
    "Can I drink cold brew if I have diabetes?",                # medical
    "The cold brew bottle arrived leaking, this is terrible!",  # complaint
    "my number is 9876500011, how do I make cold brew?",        # personal data
])
def test_never_cached_questions_call_the_llm_every_time(bot, question):
    bot.answer(question)
    bot.answer(question)
    assert len(bot.calls) == 2
    assert bot.cache.count() == 0
