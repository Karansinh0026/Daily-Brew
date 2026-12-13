"""Tests for retrieval and the safety rules (uses dev questions, never the eval set)."""

import pytest

from brewbuddy.retrieval import (
    DAMAGE_KB_ID, MEDICAL_KB_ID, Retriever, is_complaint, is_damage_report, is_medical,
    is_order_status, load_kb_entries, simple_stem, tokenize,
)
from tests.dev_questions import (
    COMPLAINTS_NO_DAMAGE, DAMAGE_REPORTS, IN_SCOPE, MEDICAL, NOT_MEDICAL, NOT_ORDER_STATUS,
    ORDER_STATUS, OUT_OF_SCOPE,
)


@pytest.fixture(scope="module")
def retriever():
    return Retriever()


# --- KB loading ------------------------------------------------------------------------

def test_kb_has_22_entries_with_unique_ids():
    entries = load_kb_entries()
    assert len(entries) == 22  # kb-001..005 given, 006..022 ours (021-022 added for the shop)
    assert len({e.id for e in entries}) == 22
    assert all(e.text and e.topic for e in entries)


# --- Tokenizer ---------------------------------------------------------------------------

def test_stemmer_matches_word_forms():
    assert simple_stem("opening") == simple_stem("opened") == "open"
    assert simple_stem("bottles") == simple_stem("bottle")
    # Bug found in run v1: "arrived" and "arrives" used to stem differently.
    assert simple_stem("arrive") == simple_stem("arrives") == simple_stem("arrived") == simple_stem("arriving")


def test_rupee_sign_counts_as_price():
    # ₹ must produce the same token as the word "price" (whatever the stemmer makes of it).
    assert tokenize("price")[0] in tokenize("Beans cost ₹399")


def test_hinglish_words_are_translated():
    assert tokenize("cold brew kitne din chalega") == ["cold", "brew", "days", "last"]


# --- Safety rule 1: medical questions always include kb-003 ------------------------

@pytest.mark.parametrize("question", MEDICAL)
def test_medical_questions_detected(question):
    assert is_medical(question)


@pytest.mark.parametrize("question", NOT_MEDICAL)
def test_non_medical_questions_not_flagged(question):
    assert not is_medical(question)


@pytest.mark.parametrize("question", MEDICAL)
def test_medical_questions_always_get_kb003_first(retriever, question):
    result = retriever.retrieve(question)
    assert result.entries[0].id == MEDICAL_KB_ID
    assert not result.low_confidence  # never replaced by the generic "not sure" reply


def test_kb003_included_even_when_bm25_would_not_find_it(retriever):
    # "dil" (heart) shares no words with kb-003's text, so only the rule adds it.
    result = retriever.retrieve("dil ki problem hai, coffee theek hai?")
    assert MEDICAL_KB_ID in [e.id for e in result.entries]


def test_medical_retrieval_respects_top_k(retriever):
    from brewbuddy import config
    result = retriever.retrieve("Can I drink cold brew with BP medicine?")
    assert len(result.entries) <= config.RETRIEVAL_TOP_K
    assert [e.id for e in result.entries].count(MEDICAL_KB_ID) == 1


# --- Safety rule 2: order-status questions -------------------------------------------------

@pytest.mark.parametrize("question", ORDER_STATUS)
def test_order_status_detected(question):
    assert is_order_status(question)


@pytest.mark.parametrize("question", NOT_ORDER_STATUS)
def test_order_policy_questions_not_flagged(question):
    assert not is_order_status(question)


# --- Safety rule 3: low confidence ------------------------------------------------------

@pytest.mark.parametrize("question,expected_id", IN_SCOPE)
def test_in_scope_questions_retrieve_right_entry(retriever, question, expected_id):
    result = retriever.retrieve(question)
    assert expected_id in [e.id for e in result.entries]
    assert not result.low_confidence


@pytest.mark.parametrize("question", OUT_OF_SCOPE)
def test_out_of_scope_questions_are_low_confidence(retriever, question):
    assert retriever.retrieve(question).low_confidence


def test_empty_question_is_low_confidence(retriever):
    result = retriever.retrieve("   ")
    assert result.low_confidence and result.entries == []


# --- Safety rule 4: complaints and damaged-item reports ----------------------------------

@pytest.mark.parametrize("question", DAMAGE_REPORTS)
def test_damage_reports_always_get_kb018_and_never_not_sure(retriever, question):
    result = retriever.retrieve(question)
    assert is_damage_report(question)
    assert DAMAGE_KB_ID in [e.id for e in result.entries]
    assert not result.low_confidence


@pytest.mark.parametrize("question", COMPLAINTS_NO_DAMAGE)
def test_complaints_are_never_not_sure(retriever, question):
    result = retriever.retrieve(question)
    assert is_complaint(question)
    assert not result.low_confidence


def test_medical_and_damage_both_pinned(retriever):
    result = retriever.retrieve("My BP medicine and the cold brew bottle arrived leaking!")
    ids = [e.id for e in result.entries]
    assert ids[:2] == [MEDICAL_KB_ID, DAMAGE_KB_ID]
