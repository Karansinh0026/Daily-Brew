"""Thin client for Groq's OpenAI-compatible chat API (standard library only).

Token counts always come from the API's `usage` field, never from counting words.
"""

import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass

from brewbuddy import config


@dataclass
class LLMResult:
    """One successful chat call."""
    text: str
    input_tokens: int       # usage.prompt_tokens from the API
    output_tokens: int      # usage.completion_tokens from the API
    retry_overhead_s: float  # time lost to failed 429 attempts + backoff sleeps
    usage: dict              # the raw usage object, kept so numbers can be audited


class RateLimitError(RuntimeError):
    """Raised when we still get HTTP 429 after MAX_RETRIES retries."""


def load_env(path: str = ".env") -> None:
    """Load KEY=VALUE lines from .env into os.environ (existing vars win).

    A few lines of our own instead of adding python-dotenv as a dependency.
    """
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def get_api_key() -> str:
    """Return the API key from the environment. Never print or log it."""
    load_env()
    key = os.environ.get(config.API_KEY_ENV_VAR, "")
    if not key or key == "your_groq_api_key_here":
        raise RuntimeError(f"{config.API_KEY_ENV_VAR} is not set. Copy .env.example to .env and add your key.")
    return key


def backoff_seconds(attempt: int, retry_after: str | None) -> float:
    """How long to wait before retry number `attempt` (0-based).

    Use the server's Retry-After header if it gives one, else exponential backoff.
    Either way, capped at BACKOFF_MAX_S.
    """
    if retry_after:
        try:
            return min(float(retry_after), config.BACKOFF_MAX_S)
        except ValueError:
            pass  # header was not a number of seconds; fall back below
    return min(config.BACKOFF_BASE_S * (2 ** attempt), config.BACKOFF_MAX_S)


def _post(payload: dict, api_key: str) -> dict:
    """Send one HTTP POST to the chat endpoint and return the parsed JSON."""
    request = urllib.request.Request(
        config.GROQ_API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            # Some CDNs block urllib's default user agent; use a generic one.
            "User-Agent": "brew-buddy-eval/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=config.REQUEST_TIMEOUT_S) as response:
        return json.loads(response.read().decode("utf-8"))


def build_messages(system: str, user: str, history: list[dict] | None = None) -> list[dict]:
    """System message, then earlier chat turns (oldest first), then the new user message."""
    earlier = [{"role": m["role"], "content": m["content"]} for m in (history or [])]
    return [{"role": "system", "content": system}, *earlier, {"role": "user", "content": user}]


def chat(model: str, system: str, user: str, reasoning_effort: str | None = None,
         history: list[dict] | None = None) -> LLMResult:
    """Call the model once (with limited 429 retries) and return text + usage.

    reasoning_effort: None = provider default (used by the baseline); "low" etc.
    for gpt-oss models, whose hidden reasoning is billed as output tokens.
    history: earlier turns of the chat, [{"role": "user"|"assistant", "content": ...}].
    None (the baseline) sends exactly system + user, as before.

    Only HTTP 429 is retried. Any other error is raised straight away, so a bad
    request never turns into a loop of paid calls.
    """
    api_key = get_api_key()
    payload = {
        "model": model,
        "temperature": config.TEMPERATURE,
        "messages": build_messages(system, user, history),
    }
    if reasoning_effort is not None:
        payload["reasoning_effort"] = reasoning_effort
    start = time.perf_counter()
    for attempt in range(config.MAX_RETRIES + 1):
        attempt_start = time.perf_counter()
        try:
            data = _post(payload, api_key)
        except urllib.error.HTTPError as err:
            if err.code != 429 or attempt == config.MAX_RETRIES:
                if err.code == 429:
                    raise RateLimitError(f"Still rate-limited after {config.MAX_RETRIES} retries") from err
                raise
            time.sleep(backoff_seconds(attempt, err.headers.get("Retry-After")))
            continue
        usage = data["usage"]
        return LLMResult(
            text=data["choices"][0]["message"]["content"],
            input_tokens=usage["prompt_tokens"],
            output_tokens=usage["completion_tokens"],
            # Everything before this successful attempt started was failed
            # attempts and sleeps, which must not count as latency.
            retry_overhead_s=round(attempt_start - start, 3),
            usage=usage,
        )
    raise AssertionError("unreachable: loop always returns or raises")
