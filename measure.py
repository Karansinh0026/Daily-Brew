"""measure.py: compare baseline vs improved from the results_*.json files.

Prints (and saves to results_summary.md) the README table:
  avg input tokens, avg output tokens, est. cost per 1,000 questions (Rs), avg latency, good answers.

Cost formula (CLAUDE.md rule 5), per question:
  cost_usd = input_tokens / 1e6 * input_price + output_tokens / 1e6 * output_price
  (price of the model that answered; calls skipped by the router = 0 tokens = Rs 0 and
  stay in the averages), then  avg cost_usd * 1000 questions * USD_TO_INR.
Latency: baseline's answer() times 429 retries too, so the retry overhead from the side
log is subtracted (CLAUDE.md rule 8). improved.py already excludes it.
"""

import json
import os
import re

from brewbuddy import config

SUMMARY_FILE = "results_summary.md"


def load(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def cost_usd(row: dict, model: str | None) -> float:
    """Cost of one answer in USD. No model (fixed reply or cache hit) = 0."""
    if not model:
        return 0.0
    price = config.PRICES_USD_PER_1M[model]
    return row["input_tokens"] / 1e6 * price["input"] + row["output_tokens"] / 1e6 * price["output"]


def summarize(rows: list[dict], models: list[str | None], latencies: list[float]) -> dict:
    """Averages over ALL questions (skipped calls included as zeros)."""
    n = len(rows)
    avg_cost = sum(cost_usd(r, m) for r, m in zip(rows, models)) / n
    return {
        "n": n,
        "avg_in": sum(r["input_tokens"] for r in rows) / n,
        "avg_out": sum(r["output_tokens"] for r in rows) / n,
        "cost_inr_per_1000": avg_cost * config.QUESTIONS_PER_COST_UNIT * config.USD_TO_INR,
        "avg_latency": sum(latencies) / n,
        "llm_calls": sum(1 for m in models if m),
    }


def baseline_latencies(rows: list[dict], waits: dict) -> list[float]:
    """Baseline latency minus time lost to 429 retries (never below 0)."""
    out = []
    for r in rows:
        overhead = r.get("retry_overhead_s", waits.get(r["question"], 0.0))
        out.append(max(0.0, r["latency_s"] - overhead))
    return out


def count_good(path: str, column: str) -> str:
    """Count 'Good' in one column of a markdown grades table, or explain why not."""
    if not os.path.exists(path):
        return "not graded"
    lines = [l for l in open(path, encoding="utf-8") if l.startswith("|")]
    header = [c.strip().lower() for c in lines[0].strip("|\n").split("|")]
    if column.lower() not in header:
        return "not graded"
    i = header.index(column.lower())
    # strip("* ") so a bolded grade like **Bad** still counts.
    cells = [l.strip("|\n").split("|")[i].strip().strip("* ") for l in lines[2:]]
    graded = [c for c in cells if re.fullmatch(r"(?i)good|bad|ok", c)]
    if not graded:
        return "not graded"
    return f"{sum(c.lower() == 'good' for c in graded)}/{len(graded)}"


def table(rows: list[tuple[str, dict, str]]) -> str:
    lines = [
        "| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 questions (Rs) | Avg latency (s) | LLM calls | Good answers |",
        "|---|---|---|---|---|---|---|",
    ]
    for name, s, good in rows:
        lines.append(f"| {name} | {s['avg_in']:.1f} | {s['avg_out']:.1f} | {s['cost_inr_per_1000']:.2f} | "
                     f"{s['avg_latency']:.2f} | {s['llm_calls']}/{s['n']} | {good} |")
    return "\n".join(lines)


def grades_file() -> tuple[str, str]:
    """Author's grades if present, else the AI draft (clearly labelled)."""
    if os.path.exists("eval/grades.md"):
        return "eval/grades.md", ""
    return "eval/grades_ai_draft.md", " (AI draft)"


def main() -> None:
    waits = load(config.BASELINE_RETRY_LOG) if os.path.exists(config.BASELINE_RETRY_LOG) else {}
    gfile, glabel = grades_file()
    out = []

    # --- Official eval: 15 questions -------------------------------------------------------
    base = load("results_baseline.json")
    imp = load("results_improved.json")
    s_base = summarize(base, [config.BIG_MODEL] * len(base), baseline_latencies(base, waits))
    s_imp = summarize(imp, [r["model"] for r in imp], [r["latency_s"] for r in imp])
    out.append(f"## Official eval ({len(base)} questions, eval/questions.txt)\n")
    out.append(table([
        ("Baseline", s_base, count_good(gfile, "Baseline") + glabel),
        ("Improved", s_imp, count_good(gfile, "Improved") + glabel),
    ]))
    saving = 1 - s_imp["cost_inr_per_1000"] / s_base["cost_inr_per_1000"]
    out.append(f"\nCost saving: **{saving:.0%}** per 1,000 questions.")

    routes = {}
    for r in imp:
        routes[r["reason"]] = routes.get(r["reason"], 0) + 1
    out.append("\nImproved routes: " + "; ".join(f"{k} x{v}" for k, v in sorted(routes.items())))

    # --- Extra chat cases (supplementary) ---------------------------------------------------
    if os.path.exists("results_extra_baseline.json") and os.path.exists("results_extra_improved.json"):
        eb = load("results_extra_baseline.json")
        ei = load("results_extra_improved.json")
        se_b = summarize(eb, [config.BIG_MODEL] * len(eb), baseline_latencies(eb, {}))
        se_i = summarize(ei, [r["model"] for r in ei], [r["latency_s"] for r in ei])
        out.append(f"\n## Extra chat cases ({len(eb)} messages, eval/extra_questions.txt; supplementary)\n")
        out.append(table([
            ("Baseline", se_b, count_good(gfile.replace("grades", "extra_grades"), "Baseline") + glabel),
            ("Improved", se_i, count_good(gfile.replace("grades", "extra_grades"), "Improved") + glabel),
        ]))

    # --- How the numbers were computed --------------------------------------------------------
    out.append("\n## Cost formula and prices\n")
    out.append("cost per question (USD) = input_tokens / 1e6 x input price + output_tokens / 1e6 x output price "
               "(price of the model that answered; fixed replies and cache hits = 0 tokens = Rs 0, kept in the averages)")
    out.append(f"cost per 1,000 questions (Rs) = average cost per question x {config.QUESTIONS_PER_COST_UNIT} "
               f"x {config.USD_TO_INR} Rs/USD")
    for model, p in config.PRICES_USD_PER_1M.items():
        out.append(f"- `{model}`: ${p['input']} input / ${p['output']} output per 1M tokens")
    out.append(f"- Prices from {config.PRICES_SOURCE}, checked {config.PRICES_CHECKED_ON}; "
               f"USD->INR {config.USD_TO_INR} (open.er-api.com, {config.USD_TO_INR_CHECKED_ON}).")
    out.append("- Tokens are the API `usage` numbers. gpt-oss output tokens include hidden reasoning tokens.")
    out.append("- Baseline latency excludes 429 retry waits (side log); improved latency excludes them too.")

    text = "\n".join(out)
    print(text)
    with open(SUMMARY_FILE, "w", encoding="utf-8") as f:
        f.write(text + "\n")


if __name__ == "__main__":
    main()
