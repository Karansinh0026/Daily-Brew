"""Offline tests for the 429 retry logic in brewbuddy.llm (no real API calls)."""

import io
import urllib.error

import pytest

from brewbuddy import config, llm

OK_RESPONSE = {
    "choices": [{"message": {"content": "hello"}}],
    "usage": {"prompt_tokens": 11, "completion_tokens": 3},
}


def _http_429(retry_after=None):
    headers = {"Retry-After": retry_after} if retry_after else {}
    return urllib.error.HTTPError(config.GROQ_API_URL, 429, "Too Many Requests", headers, io.BytesIO(b""))


@pytest.fixture(autouse=True)
def no_real_network(monkeypatch):
    monkeypatch.setattr(llm, "get_api_key", lambda: "test-key")
    monkeypatch.setattr(llm.time, "sleep", lambda s: None)  # don't actually wait


def test_tokens_come_from_usage_field(monkeypatch):
    monkeypatch.setattr(llm, "_post", lambda payload, key: OK_RESPONSE)
    result = llm.chat("some-model", "sys", "hi")
    assert (result.text, result.input_tokens, result.output_tokens) == ("hello", 11, 3)
    assert result.retry_overhead_s == 0


def test_retries_429_then_succeeds(monkeypatch):
    calls = []

    def fake_post(payload, key):
        calls.append(1)
        if len(calls) < 3:
            raise _http_429()
        return OK_RESPONSE

    monkeypatch.setattr(llm, "_post", fake_post)
    assert llm.chat("m", "s", "u").text == "hello"
    assert len(calls) == 3


def test_gives_up_after_max_retries(monkeypatch):
    calls = []

    def always_429(payload, key):
        calls.append(1)
        raise _http_429()

    monkeypatch.setattr(llm, "_post", always_429)
    with pytest.raises(llm.RateLimitError):
        llm.chat("m", "s", "u")
    assert len(calls) == config.MAX_RETRIES + 1  # bounded, never infinite


def test_other_http_errors_are_not_retried(monkeypatch):
    calls = []

    def bad_request(payload, key):
        calls.append(1)
        raise urllib.error.HTTPError(config.GROQ_API_URL, 400, "Bad Request", {}, io.BytesIO(b""))

    monkeypatch.setattr(llm, "_post", bad_request)
    with pytest.raises(urllib.error.HTTPError):
        llm.chat("m", "s", "u")
    assert len(calls) == 1


def test_backoff_uses_retry_after_and_is_capped():
    assert llm.backoff_seconds(0, "5") == 5
    assert llm.backoff_seconds(0, "9999") == config.BACKOFF_MAX_S
    assert llm.backoff_seconds(2, None) == config.BACKOFF_BASE_S * 4


def test_payload_uses_temperature_zero(monkeypatch):
    seen = {}

    def capture(payload, key):
        seen.update(payload)
        return OK_RESPONSE

    monkeypatch.setattr(llm, "_post", capture)
    llm.chat("m", "s", "u")
    assert seen["temperature"] == 0
