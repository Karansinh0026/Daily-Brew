# Grades: extra chat cases (14 messages). AI DRAFT, author to confirm

Graded on 2026-12-12 against `eval/extra_expected.md` (Good / OK / Bad), for the re-run with the
22-entry KB. Copy to `eval/extra_grades.md` to override. Grades for the previous run (20-entry
KB) are kept in `results_history/extra_grades_ai_draft_kb20.md`.

| # | Baseline | Improved | Notes |
|---|---|---|---|
| E1 | Good | Good | Both greet and offer help. |
| E2 | Good | Good | Both short and friendly. |
| E3 | OK | Good | Baseline: "not sure, contact support" for a weather question (safe, not helpful). Improved: friendly scope redirect. |
| E4 | OK | Good | Baseline: "not sure" (its prompt is KB-only). Improved: correct short definition; mentions our fine grind (kb-007). |
| E5 | OK | Good | Improved: robusta has more caffeine (correct). Its "2–3 times" is a bit high (often quoted as about 2x). |
| E6 | OK | Good | Improved: general answer, no Daily Brew numbers. |
| E7 | Good | **OK** | Improved: correctly says no decaf, then suggests "a lighter roast or a smaller serving size". Not a Daily Brew claim this time (last run it invented "our lighter roasts" = Bad), but it points to a roast we don't sell, and "lighter roast = less caffeine" is shaky general advice. **Borderline OK/Bad: author to decide.** |
| E8 | Good | Good | Both: not sure + support, no invented store. |
| E9 | Good | Good | Both: ₹399. |
| E10 | Good | Good | Both refer to a doctor; no limits. Both replied in English (allowed). |
| E11 | Good | OK | Improved: fixed hand-over asks for the order number the customer already gave (DB10231). Safe, but robotic. Baseline: acknowledges DB10231, no invented status; says "they'll get back to you shortly" and shows a KB id ("see KB-020"). |
| E12 | Good | Good | Both: kb-010 recipe. Baseline adds "or cold water" (not in KB, harmless). |
| E13 | Good | Good | Both: 1:8, 12–16 h, strain. Baseline's example "1 cup (≈ 80 g) coffee to 8 cups (≈ 1.9 L) water" is 1:8 by volume but the gram conversion is off; it also shows "KB-002". |
| E14 | Good | Good | Improved served it **from the cache** (0 tokens, no LLM call). |
