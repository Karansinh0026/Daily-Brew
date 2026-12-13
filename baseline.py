# baseline.py: the naive version. Sends the WHOLE knowledge base every time.
import glob, time, json

def load_kb():
    text = ""
    for path in sorted(glob.glob("kb/*")):
        text += open(path, encoding="utf-8").read() + "\n"
    return text

SYSTEM_PROMPT = """You are Brew Buddy, the friendly assistant for Daily Brew coffee.
Answer ONLY using the knowledge base below. If the answer is not in it, say you
are not sure and offer to connect the customer to the support team.
Never give medical advice.

KNOWLEDGE BASE:
{kb}
"""

# --- Added by us: only the provider plug-in below. Starter logic above/below is unchanged. ---
from brewbuddy import config
from brewbuddy.llm import chat


def _record_retry_overhead(question, seconds):
    """Side log: seconds lost to 429 retries for this question.

    answer() times the whole call_llm, so measure.py subtracts this from the
    baseline latency (failed attempts must not count as latency). Keyed by
    question, so a re-run overwrites old values instead of piling them up.
    """
    try:
        with open(config.BASELINE_RETRY_LOG, encoding="utf-8") as f:
            log = json.load(f)
    except FileNotFoundError:
        log = {}
    log[question] = seconds
    with open(config.BASELINE_RETRY_LOG, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=2, ensure_ascii=False)


def call_llm(system, user):
    """Plug in your provider here (Claude, OpenAI, Gemini, Groq...).
    Must return: (answer_text, input_tokens, output_tokens).
    Most provider responses include token usage; use those numbers."""
    # Baseline always uses the big model, as described in the assignment.
    result = chat(config.BIG_MODEL, system, user)
    _record_retry_overhead(user, result.retry_overhead_s)
    return result.text, result.input_tokens, result.output_tokens
# --- End of our plug-in. ---

def answer(question):
    kb = load_kb()
    start = time.time()
    text, tok_in, tok_out = call_llm(SYSTEM_PROMPT.format(kb=kb), question)
    return {"question": question, "answer": text,
            "input_tokens": tok_in, "output_tokens": tok_out,
            "latency_s": round(time.time() - start, 2)}

if __name__ == "__main__":
    questions = [q.strip() for q in open("eval/questions.txt", encoding="utf-8") if q.strip()]
    results = [answer(q) for q in questions]
    json.dump(results, open("results_baseline.json", "w"), indent=2, ensure_ascii=False)
    print("done:", len(results), "questions")
