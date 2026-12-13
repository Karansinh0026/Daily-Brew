"""run_extra_cases.py: run baseline and improved on the extra chat test cases.

Supplementary to the official eval (eval/questions.txt). Messages: eval/extra_questions.txt,
expected behaviour: eval/extra_expected.md (written before any run).
Writes results_extra_baseline.json and results_extra_improved.json.
"""

import json

import baseline
from brewbuddy import config
from improved import BrewBuddy


def main() -> None:
    questions = [q.strip() for q in open("eval/extra_questions.txt", encoding="utf-8") if q.strip()]

    # Baseline: the starter answer() function, unchanged (whole KB, big model).
    base = [baseline.answer(q) for q in questions]
    # The retry side log is keyed by question text and E13 repeats eval Q1, so copy each
    # retry wait into these rows now (a later baseline.py run overwrites the log).
    with open(config.BASELINE_RETRY_LOG, encoding="utf-8") as f:
        waits = json.load(f)
    for row in base:
        row["retry_overhead_s"] = waits.get(row["question"], 0.0)
    with open("results_extra_baseline.json", "w", encoding="utf-8") as f:
        json.dump(base, f, indent=2, ensure_ascii=False)

    # Improved: one fresh in-memory cache for the whole run, so the repeat question
    # at the end shows a real cache hit but nothing comes from earlier chats.
    bot = BrewBuddy(cache_path=":memory:")
    imp = [bot.answer(q) for q in questions]
    with open("results_extra_improved.json", "w", encoding="utf-8") as f:
        json.dump(imp, f, indent=2, ensure_ascii=False)

    print("done:", len(questions), "extra questions")


if __name__ == "__main__":
    main()
