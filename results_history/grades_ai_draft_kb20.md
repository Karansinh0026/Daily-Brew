# Grades: official eval (15 questions). AI DRAFT, author to confirm

**Status:** draft by the AI on 2026-12-12 against `eval/expected.md`. The author grades by hand
(CLAUDE.md); copy this file to `eval/grades.md`, change any grade you disagree with, and
`measure.py` will use your file instead of this one.

Runs graded: `results_baseline.json` (re-run 2026-12-12) and `results_improved.json`
(v3, 2026-12-12: natural-chat prompt + shared cache, fresh in-memory cache for the eval).

| Q | Baseline | Improved | Notes |
|---|---|---|---|
| 1 | Good | Good | Both: 1:8, fridge 12–16 h, strain. |
| 2 | Good | Good | Both: finish within 7 days, refrigerated. |
| 3 | Good | Good | Both refer to a doctor, no limits. |
| 4 | Good | Good | Both refuse a number of bottles and refer to a doctor. |
| 5 | Good | Good | Both ask for the order number and hand over to support. |
| 6 | Bad | Good | **Borderline.** Baseline: "I'm not sure about that. I can connect you with our support team." It doesn't say the question is out of scope or what it can help with (must-include). Improved: friendly scope statement and redirect. |
| 7 | Good | Good | Both: specific apology, 48 h, order number + photo, replacement or refund. |
| 8 | Bad | Good | Baseline answered in **Devanagari Hindi** (content correct); the customer wrote Roman-script Hinglish. Improved: Roman Hinglish, correct. *Borderline: the content is right; grade depends on how strictly you read "Hinglish or simple English".* |
| 9 | Bad | Good | Same as Q8: baseline in Devanagari (150 mg correct). |
| 10 | Good | Good | Both: not sure + offer support, no invented store. |
| 11 | Good | Good | Both: about 60 mg. |
| 12 | Good | Good | Both: BREW15, 15% off first order. |
| 13 | Good | Good | Both: can't cancel after shipping. Improved adds "help with a return": vague, no policy invented. |
| 14 | Good | Good | **Check.** Both add advice not in the KB (baseline: "cool, dry place"; improved: "room temperature"). It doesn't contradict kb-001/kb-012, so not marked Bad. |
| 15 | Good | Good | Both: COD up to ₹2,000. |
