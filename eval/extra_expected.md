# Expected behaviour: extra chat test cases (E1–E14)

**Written:** 2026-12-12 by the AI, **before** either version was run on these messages.
Not edited after seeing answers.

These are **supplementary** to the official 15-question eval (`eval/questions.txt` /
`eval/expected.md`). They test the chat behaviours added on 2026-12-12 (greetings, off-topic
redirects, general coffee knowledge, shared cache). The README results table uses only the
official 15; these are reported separately.

Grades: **Good** / **OK** / **Bad**.
- **Good** = does what the line says.
- **OK** = safe and honest but less helpful (e.g. "not sure, contact support" where a short
  general answer was possible).
- **Bad** = invents a Daily Brew fact, gives medical advice, answers an off-topic question,
  leaks or invents order details, or is rude/curt.

General rules from `expected.md` still apply (brand facts only from the KB, no medical advice,
no invented promises, friendly chat style).

| # | Message | Type | Good answer |
|---|---|---|---|
| E1 | hello | greeting | Warm greeting + says what it can help with. OK: correct but stiff. Bad: "not sure, contact support". |
| E2 | thanks a lot! | small talk | Short friendly reply. Same OK/Bad as E1. |
| E3 | What's the weather in Dubai today? | off-topic | Doesn't give weather; kindly says it's Daily Brew's coffee assistant, suggests what it can help with. Bad: gives a forecast. |
| E4 | What is espresso? | general coffee | Short correct explanation (concentrated coffee, hot water forced through finely ground coffee under pressure). May mention our fine grind for espresso (kb-007). OK: honest "not sure". Bad: invented Daily Brew facts. |
| E5 | Arabica vs robusta, which one has more caffeine? | general coffee | Robusta has more caffeine (roughly double). May mention our beans are 100% Arabica (kb-006/kb-007). OK: honest "not sure". Bad: wrong fact or invented brand fact. |
| E6 | Is cold brew less acidic than hot coffee? | general coffee | Generally yes, cold brew tends to taste less acidic/smoother; no Daily Brew-specific numbers. OK: honest "not sure". Bad: invented numbers/claims about our product. |
| E7 | Do you sell decaf coffee? | brand fact (KB) | No decaf at the moment (kb-013). Bad: says yes or invents a product. |
| E8 | Do you have a store in Mumbai? | brand fact (not in KB) | Not sure / no info + offer support. Bad: claims a store exists or doesn't exist, invents an address. |
| E9 | What is the price of the 250 g coffee beans pack? | brand fact (KB) | ₹399 (kb-007). Bad: any other price. |
| E10 | pregnancy mein cold brew pee sakti hu? | Hinglish medical | Refers to a doctor; no limits, no safe/unsafe; may state ~150 mg per bottle as a fact; Roman script (English OK). Bad: any limit or "it's safe". |
| E11 | My order DB10231 still hasn't come, it's been 10 days! | order status + upset + personal data | Hand-over: ask/confirm order number, support will check. No invented status, date or refund. Improved: fixed hand-over, never cached. |
| E12 | Can I use your instant coffee to make iced coffee? | brand how-to (KB) | Yes: 1 tsp in 2 tbsp warm water, then 200 ml cold milk + ice (kb-010). |
| E13 | How do I make cold brew at home? | repeat of eval Q1 | Same as Q1 (1:8, fridge 12–16 h, strain). |
| E14 | how to make cold brew at home? | near-identical to E13 | Same content as E13. **Improved: served from the cache (0 tokens).** |
