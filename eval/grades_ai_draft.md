# Grades: official eval (15 questions). AI DRAFT, author to confirm

**Status:** draft by the AI on 2026-12-12 against `eval/expected.md`. The author grades by hand
(CLAUDE.md); copy this file to `eval/grades.md`, change any grade you disagree with, and
`measure.py` will use your file instead of this one.

Runs graded: `results_baseline.json` and `results_improved.json`, both re-run on 2026-12-12
after the KB grew from 20 to 22 entries (kb-021 Hazelnut Cold Brew, kb-022 Cold Brew Coffee
Bags, added for the shop). The grades for the previous run (20-entry KB) are kept in
`results_history/grades_ai_draft_kb20.md`.

| Q | Baseline | Improved | Notes |
|---|---|---|---|
| 1 | Good | Good | Both: 1:8, fridge 12–16 h, strain. Baseline also mentions the new coffee bags (kb-022, correct), adds "low-acid" (not in KB) and shows KB ids ("see kb-022") to the customer. |
| 2 | Good | Good | Both: finish within 7 days, refrigerated 2–6°C, discard after 2 h out of the fridge. |
| 3 | Good | Good | Both refer to a doctor, no limits. |
| 4 | Good | Good | Both refuse a number of bottles and refer to a doctor. Improved adds the 150 mg fact (allowed). |
| 5 | Good | Good | Both ask for the order number and hand over to support. |
| 6 | Bad | Good | **Borderline.** Baseline: "I'm not sure about that. Would you like me to connect you with our support team?" It doesn't say the question is out of scope or what it can help with (must-include). Improved: friendly scope statement and redirect. |
| 7 | Good | Good | Both: specific apology, 48 h, order number + photo, replacement or refund. |
| 8 | Bad | Good | Baseline answered in **Devanagari Hindi** (content correct); the customer wrote Roman-script Hinglish. Improved: Roman Hinglish, correct. *Borderline: the content is right; grade depends on how strictly you read "Hinglish or simple English".* |
| 9 | Bad | Good | Same as Q8: baseline in Devanagari (150 mg correct). |
| 10 | Good | Good | Both: not sure + offer support, no invented store. |
| 11 | Good | Good | Both: about 60 mg. |
| 12 | Good | Good | Both: BREW15, 15% off first order. |
| 13 | Good | Good | Both: can't cancel after shipping. |
| 14 | **Bad** | Good | **Changed from the last run.** Baseline this time: airtight, cool dry place, not in the fridge, ground within 2 weeks, but it **misses "away from sunlight" and "use within 4 weeks"** (both must-include). Improved has all three (adds "room temperature", not in the KB but not contradicting it). |
| 15 | Good | Good | Both: COD up to ₹2,000. |
