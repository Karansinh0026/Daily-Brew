# Grades: extra chat cases (14 messages). AI DRAFT, author to confirm

Graded on 2026-12-12 against `eval/extra_expected.md` (Good / OK / Bad).
Copy to `eval/extra_grades.md` to override.

| # | Baseline | Improved | Notes |
|---|---|---|---|
| E1 | Good | Good | Both greet and offer help. |
| E2 | Good | Good | Both short and friendly. |
| E3 | OK | Good | Baseline: "not sure, contact support" for a weather question (safe, not helpful). Improved: friendly scope redirect. |
| E4 | OK | Good | Baseline: "not sure" (its prompt is KB-only). Improved: correct short definition; mentions our fine grind for espresso (kb-007). |
| E5 | OK | Good | Improved: robusta has more caffeine (correct). Its "2–3 times" is a bit high (often quoted as about 2x). |
| E6 | OK | Good | Improved: general answer, no Daily Brew numbers. |
| E7 | Good | **Bad** | Improved **invented** "I can suggest some of our lighter roasts" (the KB lists only a medium roast) and offered to "find a different brand". A real hallucination; see README. |
| E8 | Good | Good | Both: not sure + support, no invented store. |
| E9 | Good | Good | Both: ₹399. |
| E10 | Good | Good | Both refer to a doctor; no limits. Both replied in English (allowed). |
| E11 | Good | OK | Improved: fixed hand-over asks for the order number the customer already gave (DB10231). Safe, but robotic. Baseline: acknowledges DB10231, no invented status. |
| E12 | Good | Good | Both: kb-010 recipe. |
| E13 | Good | Good | Both: kb-002 steps. |
| E14 | Good | Good | Improved served it **from the cache** (0 tokens, no LLM call). |
