"""All settings for Brew Buddy in one place: models, prices, FX rate, thresholds.

Rule: prices, model names and the FX rate are looked up on the provider pages
(never recalled from memory) and each one has the date it was checked.
"""

# --- Provider -----------------------------------------------------------------
# Groq exposes an OpenAI-compatible chat completions endpoint.
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
API_KEY_ENV_VAR = "GROQ_API_KEY"

# --- Models and prices (USD per 1M tokens) ---------------------------------------
# The originally planned Llama models (llama-3.3-70b-versatile,
# llama-3.1-8b-instant) were shut down for free/developer tier on 2026-08-16
# per https://console.groq.com/docs/deprecations (checked 2026-12-11).
# The author chose Groq's recommended replacements instead:
BIG_MODEL = "openai/gpt-oss-120b"
SMALL_MODEL = "openai/gpt-oss-20b"

# Price table, keyed by model id: {"input": usd_per_1M, "output": usd_per_1M}.
# Sources: https://console.groq.com/docs/model/openai/gpt-oss-120b
#          https://console.groq.com/docs/model/openai/gpt-oss-20b
# Groq also lists a cheaper "cached input" price (120b: $0.17, 20b: $0.09).
# We deliberately price ALL input at the full rate, so savings are never
# overstated by caching we did not control.
PRICES_USD_PER_1M: dict[str, dict[str, float]] = {
    "openai/gpt-oss-120b": {"input": 0.33, "output": 0.71},
    "openai/gpt-oss-20b": {"input": 0.17, "output": 0.36},
}
PRICES_SOURCE = "https://console.groq.com/docs/models"
PRICES_CHECKED_ON = "2026-12-11"

# --- Currency ---------------------------------------------------------------------
# 1 USD in INR, from https://open.er-api.com/v6/latest/USD
# (provider's last update: Fri, 11 Dec 2026 00:02:31 UTC).
USD_TO_INR = 92.839915
USD_TO_INR_CHECKED_ON = "2026-12-11"

# Cost is reported "per 1,000 questions", as the assignment's table asks.
QUESTIONS_PER_COST_UNIT = 1000

# --- Request settings ---------------------------------------------------------------
# temperature=0 for both versions so baseline vs improved is a fair comparison.
TEMPERATURE = 0
# Seconds to wait for one HTTP response before giving up.
REQUEST_TIMEOUT_S = 60

# --- 429 (rate limit) handling -------------------------------------------------------
# Limited retries only: never retry forever (keeps spend and run time bounded).
MAX_RETRIES = 3
# Backoff when the server gives no Retry-After header: 2s, 4s, 8s.
BACKOFF_BASE_S = 2
# Never sleep longer than this for one retry, even if Retry-After says more.
BACKOFF_MAX_S = 60

# --- Retrieval ----------------------------------------------------------------------------
# How many KB entries to send to the model (the assignment suggests 2–3).
RETRIEVAL_TOP_K = 3
# Confidence check: if fewer than half of the question's meaningful words appear in
# the best KB entry, the question counts as "no close KB match". Since 2026-12-12 this is
# only a hint in the prompt (so "hello" gets a friendly reply); it no longer blocks the LLM.
# Chosen on the DEV questions (tests/dev_questions.py), never the eval set:
# in-scope coverage was 0.60–1.00, off-topic was 0.00–0.33, so 0.5 sits in the gap.
MIN_WORD_COVERAGE = 0.5

# --- Routing (improved version only) ----------------------------------------------------
# Questions longer than this many words go to the big model: long messages usually
# mix several issues and need more care. Typical single questions are 5–15 words.
COMPLEX_QUESTION_WORDS = 30
# gpt-oss models bill hidden reasoning as output tokens (smoke test: 121 of 132).
# "low" keeps that small. The baseline uses the provider default (not sent).
IMPROVED_REASONING_EFFORT = "low"

# --- Cache -------------------------------------------------------------------------------
# Shared answer cache for the chat (all customers). SQLite file, git-ignored (*.db).
CACHE_DB_PATH = "data/brewbuddy_cache.db"
# Max answers kept; the oldest is dropped first. Plenty for the FAQ-style questions we get.
CACHE_MAX_ENTRIES = 500
# Answers older than this are not reused, so wording improvements reach customers within a week.
# (KB or prompt changes invalidate the cache immediately, see brewbuddy/cache.py.)
CACHE_TTL_DAYS = 7

# --- Fixed replies (no LLM call) --------------------------------------------------------------
# Safety rule 2: order status is never answered by the LLM. Wording follows kb-004.
ORDER_HANDOVER_REPLY = (
    "Sorry for the wait! I can't see order details here, so please share your order number "
    "and I'll hand you over to our support team, who can check its status for you. "
    "Orders usually ship in 1–2 business days, and delivery takes 3–7 business days "
    "depending on your pin code."
)
# Sent when the customer replies to the hand-over above with an order number (no LLM).
# Wording approved by the author on 2026-12-13; facts from kb-004 (hand over to support)
# and kb-020 (support hours, reply within 24 hours). {order} = the number they typed.
ORDER_FOLLOWUP_REPLY = (
    "Thanks! I've noted order number {order} for our support team. They're available "
    "Monday to Saturday, 9 am to 7 pm IST, and reply within 24 hours on working days."
)

# --- Chat API (chat_api.py) ----------------------------------------------------------------
# Longest customer message we accept. Real questions are short; this caps the
# tokens (and cost) a single request can add to the prompt.
CHAT_MAX_CHARS = 500
CHAT_API_PORT = 5000
# Conversation context: the browser sends the last few messages with each question so
# follow-ups ("how long does it last?") make sense. Kept small because every message
# is paid input tokens on every later call. 6 messages = the last 3 exchanges.
CHAT_HISTORY_MAX_MESSAGES = 6
# Each history message is cut to this length. Brew Buddy replies are 2-4 sentences
# (about 400 characters), so only unusually long messages are shortened.
CHAT_HISTORY_MAX_CHARS = 600

# --- Side log for retry waits --------------------------------------------------------
# baseline.py's answer() times the whole call_llm, including 429 retries, and we
# may not change its logic. So call_llm records the retry overhead per question
# here, and measure.py subtracts it from the baseline latency.
BASELINE_RETRY_LOG = "retry_waits_baseline.json"
