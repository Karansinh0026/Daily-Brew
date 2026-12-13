# Running notes for AI_NOTES.md (raw, kept during the work)

## AI wrong / sub-optimal
- 2026-12-11: The AI copied the starter baseline.py and ran it on Windows without noticing that
  `open("results_baseline.json", "w")` has no encoding while `ensure_ascii=False` is set. The model
  answer contained U+202F, cp1252 could not encode it, and the run crashed AFTER all 15 API calls
  (calls wasted, ~$0.01). Fix: run with `python -X utf8 baseline.py` so baseline.py stays unchanged.
- 2026-12-11: The model names in CLAUDE.md (llama-3.3-70b-versatile / llama-3.1-8b-instant) were out of date:
  Groq's deprecations page lists them as shut down for free/dev tier on 2026-08-16. Caught by checking
  the docs before writing config.py; author chose openai/gpt-oss-120b (big) and openai/gpt-oss-20b (small).

## Observations worth reporting
- gpt-oss models are reasoning models: usage.completion_tokens INCLUDES hidden reasoning tokens
  (smoke test: completion_tokens=132, of which reasoning_tokens=121, visible answer "Blue.").
- Baseline hit many HTTP 429s (≈10 s waits); retry overhead logged in retry_waits_baseline.json.

## Author decisions against AI suggestion
- 2026-12-11: AI suggested the author write eval/expected.md themselves (so the answer key isn't set by
  the same AI that builds the system). Author chose to have the AI write it, backed by web research.
  Mitigation: written before anyone opened results_baseline.json; all facts restricted to the KB
  (rule 7), research used only to fact-check the KB and to define answer quality (tone, safety, handover).

## Research notes (2026-12-11)
- Web fact-check of KB: all claims plausible. kb-001 (given text) is generous vs FDA (fridge <=4°C) and NCA
  (opened beans 1–3 weeks). Kept unchanged because it is assignment-provided; noted in expected.md for README.
- Author asked for "perfect answers" via deep research; AI pointed out that outside facts in expected.md would
  conflict with the KB-only rule (and reward medical advice). Research was used for fact-checking the KB and for
  grading criteria only.

## Retrieval step (2026-12-11)
- AI first planned a BM25 *score* threshold for "low confidence". Checking on the dev set showed in-scope and
  off-topic scores overlap (in-scope min 2.23 vs off-topic max 2.81: one shared word like "India" or "sell"
  gives a decent score). Switched to word coverage (in-scope 0.60–1.00 vs off-topic 0.00–0.33, threshold 0.5).
- AI's first stemmer stripped "-es", so "bottles" -> "bottl" but "bottle" stayed "bottle" (no match). Caught by
  printing tokens on dev questions; removed the "-es" rule.
- KB prices are written "₹399" and never use the word "price", so "price of beans" scored low. Fix: tokenizer
  treats ₹ as the word "price".
- AI wrote a stemmer test with "... or True" (always passes) and a wrong expected token ("day" vs "days").
  Caught on self-review before running; fixed.
- Threshold chosen on tests/dev_questions.py, NOT the eval questions (rule 9).
- Plain `pytest` failed: on this machine it is Anaconda's pytest (different Python without rank_bm25).
  Run command changed to `python -m pytest`.

## Router / cache / improved.py (2026-12-11)
- Improved run v1 (saved in results_history/results_improved_v1.json): eval Q7 (angry, leaking bottle) got the
  generic "not sure" reply = FAIL. Causes: (1) another stemmer bug, "arrived"->"arriv" but "arrives"->"arrive";
  (2) design gap: angry messages are full of words in no KB entry, so word coverage is unfairly low; kb-018 was
  not even in the top 3. Q8 answered correctly but switched to Devanagari mid-sentence.
- Author decided (AI recommendation): general fix + full disclosure. Fixes: stemmer drops final "e"; more
  stopwords; new safety rule 4 (complaints never get "not sure"; damaged/leaking/wrong item always pins kb-018);
  prompt line "Hinglish -> Roman letters". Validated on NEW dev complaint questions, not Q7. Dev calibration
  unchanged (in 0.60–1.00, off-topic 0–0.33). v2: Q7 and Q8 fixed. README must show v1 and v2.
- Observation: 5 other answers changed wording between v1 and v2 (prompt changed, and temperature=0 is not
  fully deterministic on Groq), so single runs carry some noise.
- AI left a "re-export for tests" import hack in router.py; removed on self-review.

## Chat UI (2026-12-12)
- Author asked for the UI before measure.py (CLAUDE.md said UI after Part B core); built UI first as asked.
- AI self-review catches before running: (1) MessageList used scrollIntoView(), which can also scroll the page
  behind a fixed widget; switched to scrolling the list container. (2) Scroll-reveal used CSS transitions on
  transform, which would have overridden the cards' hover lift (same specificity, later file wins) and added the
  stagger delay to hover; switched reveal to a one-shot animation with fill-mode "backwards".
- End-to-end check through Flask (real API): order -> fixed hand-over, IPL -> not sure, decaf -> "we don't sell
  decaf" (kb-013), Hinglish leaking complaint -> kb-018 apology + steps, blank -> 400.

## Natural chat + shared SQLite cache (2026-12-12)
- Author found the improved bot too tightly coupled to question words: "hello" got the fixed "not sure,
  contact support" reply. AUTHOR DECISIONS (against the AI's original word-coverage gate design):
  - Remove the gate: low retrieval confidence is now only a hint in the prompt; those messages go to the small
    model. Greetings -> warm reply; off-topic -> friendly redirect (no support push); brand facts not in KB ->
    "not sure" + support.
  - Allow brief GENERAL coffee answers outside the KB (e.g. "what is espresso?"). Brand facts still KB-only.
    CLAUDE.md rules 6 and 7 reworded accordingly.
  - No conversation memory (one question at a time).
  - Shared SQLite cache matched on same meaningful words; never cache medical, complaints (author chose to skip
    these too, AI had proposed caching them), personal data, order hand-overs. 7-day TTL; KB/prompt/model change
    invalidates via a version hash.
  - No country named in the prompt (author: brand is Dubai-based; KB still says India delivery and ₹ prices;
    left unchanged for now, flagged to author).
- results_improved.json is now STALE (v2 code). Author will re-run the eval when happy with the chat.
- Manual check via API: hello/thanks/PM-of-India/espresso/Mumbai-store all natural; repeat cold brew question
  0.01 s from cache (hits=1), still a hit after a server restart with reworded question; diabetes question asked
  twice -> 2 LLM calls, not stored.

## Comparison run (2026-12-12)
- Re-ran baseline and improved v3 on the 15 eval questions (old files saved in results_history/), plus 14 extra
  chat cases (eval/extra_questions.txt, expected behaviour written BEFORE running). measure.py builds the table.
- AI draft grades (author to confirm): official baseline 12/15, improved 15/15; extra baseline 10/14 Good
  (4 OK), improved 12/14 Good (1 OK, 1 Bad).
- Found: improved E7 invented "our lighter roasts" (decaf question): a hallucination enabled by the
  general-knowledge freedom. Fixed hand-over asks for the order number even when given (E11).
- Improved input tokens rose from 328 (v2) to 615 (v3) because the new persona prompt is much longer:
  cost Rs 9.29 -> Rs 16.24 per 1,000 (saving vs baseline 82% -> 69%). Trade-off for chat quality.
- AI bug: measure.py did not count a bolded "**Bad**" grade (12/13 instead of 12/14). Caught on the printed
  totals; fixed and tested.
- AI's run order mattered: the baseline retry side log is keyed by question text, and extra E13 = eval Q1, so the
  extra runner copies retry waits into its own rows and runs before baseline.py.

## Shop website = Part A (2026-12-12)
- AUTHOR DECISIONS (against the AI's recommendation for the first one):
  - AI recommended showing only the 3 products already in the KB (so results stay valid, no re-run).
    Author chose to add products AND matching KB entries: kb-021 Hazelnut Cold Brew, kb-022 Cold Brew
    Coffee Bags. Consequence handled: baseline/improved/extra cases re-run and re-graded (old runs and
    grades kept in results_history/ as *_kb20 / v2 / v3).
  - Author chose to make the shop count as Part A (CLAUDE.md said "do not build Part A"; Part C not built).
- Re-run with 22 KB entries: baseline input 1356 -> 1681 tokens (+24%, sends whole KB), improved 615 -> 630.
  Saving 69% -> 74%. AI draft grades: baseline 11/15 (Q14 now Bad: missed sunlight + 4 weeks), improved 15/15.
- AI near-miss: after the re-run, measure.py still showed the OLD draft grades (graded on the previous
  answers). Caught before reporting; every new answer was re-read and re-graded.
- Images: "scrape from the web" done with Wikimedia Commons only (licence + author from its API), photos
  showing real brands rejected (Stok, Starbucks, café menus, a "Bootstrap Cold Brew" label). Credits page added.
- AI wrote two product claims not in the KB ("the sweetness is just the aroma", "same Arabica as our beans").
  Caught on self-review, removed.
- AI's first screenshot method (one 2,400 px tall headless window) was misleading: the 100vh hero filled the
  page. Switched to a DevTools-protocol script (normal viewport, scroll to trigger reveals, full-page shots,
  scripted clicks through cart/checkout/offer dates).
- Bug found by the scripted run: the cart drawer stayed open over the checkout/confirmation after a URL change.
  Fix: close the drawer on every hashchange. Also fixed the closed drawer's shadow leaking at the screen edge.
- Chat check on the hazelnut product page answered "not sure about the price". Investigation, not guessing:
  fresh pipeline 5/5 correct (₹600); cached row's version fingerprint e6c0b6c760d5 != current 7ac8df04d6bd;
  an OLD chat_api.py (PID 25784, started 14:59, 20-entry KB) was still listening on port 5000 next to the new
  one (Windows allows double-binding). Cache versioning worked (new server never serves that row). Old process
  left for the author to stop (not started by this session). Lesson in README: restart after KB changes.

## Chat context / follow-up questions (2026-12-13)
- GAP FOUND BY THE AUTHOR (screenshot): after the order hand-over asked for an order number, replying "1234"
  got "Hi there! I'm Brew Buddy..." The pipeline treated every message as a new chat (API took only
  {message}). The AI had built the chat widget and hand-over without noticing that the hand-over asks a
  question the bot could never understand the answer to.
- AUTHOR DECISIONS: (1) update only the improved version now; compare cost/latency with the baseline only
  after it works (AI had offered a 3-way comparison incl. a "naive baseline + history"). (2) Order-number
  follow-up wording: "I've noted order number X for our support team..." (AI's recommendation, accepted).
- Design: stateless server, browser sends last 6 messages (600 chars each); safety rules 1/4 over the window;
  order status on current message only; cache only for first messages; HISTORY_NOTE only when history exists
  so single-question prompts are byte-identical (regression test).
- AI first draft of the order-number pattern used 3+ digits; changed to 4+ before testing so pack sizes
  ("250 g", "200 ml") are not taken as order numbers.
- Offline check (no API) showed the follow-up search does NOT fix "how long does it last?" (kb-015 wins on
  "long", even with context). Interleaving results was tried offline and didn't help either; kept the simple
  rule and documented the limit instead of adding cleverer code.
- Live check: "Where is my order?" -> "1234" -> fixed follow-up (no LLM). "Do you have hazelnut cold brew?"
  -> "how much is it?" -> "₹600 (MRP ₹660)"; same message without history -> generic redirect.
  Side note: the bot said "Let me know if you'd like to add it to your cart!" though it cannot add to cart.
- Phase 2 (multi-turn cost/latency vs baseline) not run yet.
