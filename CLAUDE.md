# CLAUDE.md: Daily Brew take-home

Instructions for the AI coding tool. Read this fully before writing any code.

## Project
"Daily Brew" is a made-up D2C coffee brand (cold brew, beans, instant coffee), used for a tech-intern take-home.
- **Part B (mandatory):** make the "Brew Buddy" customer assistant cheaper without making answers worse, and prove it with measured numbers.
- **Part A (chosen by the author 2026-12-12):** the Daily Brew shop website: product pages rendered from JSON files, an offer banner driven by a config file with start/end dates, a cart and a demo checkout. Brew Buddy chat on every page. The chat is the priority; the shop backend is not.
- **Part C (not chosen):** an internal "Where is my order?" tool. Its rules are kept below in case it is built later.

## Stack and constraints
- Python 3.11+. LLM provider: **Groq free tier** (OpenAI-compatible chat completions API).
- Models (confirm current names on Groq docs before use; keep them only in `brewbuddy/config.py`): big = `openai/gpt-oss-120b`, small = `openai/gpt-oss-20b`. (The originally planned Llama 3.3 70B / 3.1 8B were shut down on Groq free tier on 2026-08-16, checked 2026-12-11.)
- Database: SQLite. Web: Flask. Tests: pytest. Retrieval: `rank_bm25`.
- Website (approved by the author 2026-12-11, shop added 2026-12-12): **Vite + React** (JavaScript, no TypeScript) in `frontend/`, coffee-themed beige colours (keep the palette in `styles/theme.css`). A **floating chat widget** on every page calls a Flask endpoint that runs the *improved* pipeline. Customer-facing only: no debug details (tokens, model, KB ids) in the UI. No router or state library: a small hash router and React context.
- API spend must stay well under Rs 200. Never run loops that call the API on every keystroke or in an unbounded retry.
- **Never commit API keys.** Keys live in `.env` (git-ignored). Only `.env.example` is committed. Never print the key in logs or transcripts.

## Repo layout
```
kb/                knowledge base, one file per entry (kb-001 ... kb-022)
eval/              questions.txt, expected.md, grades.md, judge.py
baseline.py        STARTER CODE: do not change its logic, only fill in call_llm
brewbuddy/         llm.py, retrieval.py, router.py, cache.py (shared SQLite answer cache), config.py
improved.py        the optimised version
chat_api.py        Flask API for the chat widget (POST /api/chat {message, history} -> improved pipeline); also serves the built site
frontend/          Vite + React shop website + chat widget
  public/content/  catalog.json, products/<slug>.json, offer.json, credits.json (Part A content)
  src/lib/         plain-JS shop rules (prices, offer dates, checkout, cart), tested with `npm test`
measure.py         runs baseline and improved, builds the results table
support_tool/      Part C (not built): gen_orders.py, db.py, search.py, replies.py, flags.py, app.py
data/              orders.csv, tickets.csv
config/            in.yaml, ae.yaml (country configs for the Dubai bonus)
tests/
ai-logs/           exported AI session transcripts
```

## How to run
```
pip install -r requirements.txt
cp .env.example .env            # then add GROQ_API_KEY
python -X utf8 baseline.py      # -> results_baseline.json (-X utf8: starter code writes JSON without encoding=, which crashes on Windows cp1252)
python -X utf8 improved.py      # -> results_improved.json (fresh in-memory cache)
python -X utf8 run_extra_cases.py   # optional: extra chat cases -> results_extra_*.json (run BEFORE baseline.py)
python -X utf8 measure.py       # prints the comparison table -> results_summary.md
python -X utf8 chat_api.py      # chat API + built widget on http://127.0.0.1:5000
cd frontend && npm install && npm run build   # build the website once (served by chat_api.py)
cd frontend && npm test         # shop unit tests (node --test, no extra packages)
cd frontend && npm run dev      # optional: live-reload UI on http://localhost:5173 (needs chat_api.py running)
python support_tool/gen_orders.py && python support_tool/app.py
python -m pytest                # "python -m" so tests use the same Python as pip/install (a bare `pytest` may belong to another install, e.g. Anaconda)
```
Keep these commands working. If a command changes, update this file and the README.

## Rules for Part B
1. **Build on `baseline.py`, never replace it.** Only implement `call_llm`. Baseline must stay a fair comparison.
2. **Token numbers come from the API `usage` field** (prompt_tokens, completion_tokens). Never estimate tokens by counting words or characters.
3. Use `temperature=0` for both versions. Same questions, same file, same conditions.
4. All prices, model names, the USD to INR rate and their dates live in `brewbuddy/config.py`. Do not hard-code them or recall them from memory. Look them up on the provider pages and write the date next to them.
5. Cost formula: `(tokens / 1e6) x price_per_million`, input and output separately, then x 1000 questions x FX rate. Calls skipped by the router count as 0 tokens and Rs 0 **and stay in the averages**.
6. **Safety rules in retrieval (must never be removed):**
   - Medical-looking questions (pregnancy, heart, blood pressure, medicine, doctor, diabetes, plus Hinglish terms) **always include kb-003**.
   - Order-status questions are not answered by the LLM; they get the fixed hand-over message from kb-004 (ask for the order number, hand over to support).
   - In a chat (history sent with the message), the medical and damaged-item rules look at **every customer message in the window**, never only the latest. Order status is judged on the current message. An order number sent right after the hand-over gets the fixed `ORDER_FOLLOWUP_REPLY` (no LLM). Added 2026-12-13.
   - Low retrieval confidence is passed to the model as a hint (not a fixed reply; changed by the author on 2026-12-12 so the chat can greet and redirect naturally). Brand questions the KB can't answer -> "not sure" + offer support, never guess. General coffee questions -> brief general answer. Off-topic -> friendly redirect to what Brew Buddy can help with. Greetings -> short friendly reply.
7. Daily Brew facts (products, prices, policies, offers, delivery, stores, tracking, refunds) come only from the knowledge base, never invented. Common general coffee questions may be answered briefly from general knowledge (author decision 2026-12-12). Never give medical advice.
8. Handle HTTP 429 with limited retries and backoff. Do not count failed attempts as latency.
9. Do not tune the system on the test questions in a way that hides failures. Report failures honestly in the README.
10. `eval/expected.md` is written **before** looking at model answers. Do not edit it afterwards to make results look better.

## Rules for Part A (shop website)
1. **Every product fact comes from the KB.** A new product needs a KB entry first, then its JSON file (list the KB ids in `kbSources`). Adding KB entries changes the baseline prompt, so re-run and re-grade the eval afterwards.
2. Page content comes from JSON in `frontend/public/content/`, never hard-coded in components. One product template renders every product.
3. Shop rules (BREW15, ₹49 shipping up to ₹499, COD up to ₹2,000, 10% subscription, India only) live in `frontend/src/lib/storeRules.js` with their kb ids.
4. The offer banner shows only between `startsAt` and `endsAt` (inclusive); bad dates hide it.
5. Checkout is a demo: no payment fields, nothing sent to a server, and the page says so.
6. Mobile-first: must work at 375 px.
7. Images: only freely licensed photos (Wikimedia Commons etc.), credited in `content/credits.json`; no real brands visible.
8. Restart `chat_api.py` after any KB change (it loads the KB at start-up).

## Rules for Part C (not chosen; kept for reference)
1. Keep the 4 given sample rows in `orders.csv` unchanged. Grow to about 1,000 rows with a **seeded** generator (`random.seed(42)`).
2. Data must be internally consistent: totals match items, `packed` orders have no courier/AWB, `shipped/delivered/returned` have both, dates are plausible.
3. Plant edge cases: orders shipped 8-15 days ago and undelivered, customers with 2+ open tickets, ticket phones with `+91`/spaces, a ticket whose phone has no orders.
4. Normalise phone numbers (strip spaces, `+91`, leading 0) on load and on search.
5. SQLite with indexes on `customer_phone`, `order_id`, `awb`, and `(customer_phone, created_at)`.
6. Search accepts phone, order ID or AWB and shows all of that customer's orders, newest first.
7. Suggested replies are template-based by status (packed / shipped / delivered / returned / no order / unknown). They appear in an editable textarea and **nothing is sent automatically**. Do not invent dates or promises.
8. Flags: "shipped more than 7 days ago and not delivered" and "customer with more than 1 open ticket". Use an `AS_OF_DATE` setting for "today" (the data is from November 2026) and document it. Exactly 7 days is not flagged; 8 is. Flags must have a text label, not colour only.
9. "Latest order" means newest `created_at`, not the highest order ID.

## Code conventions
- Small, readable functions, type hints, short docstrings. Prefer the standard library. No heavy frameworks.
- No unexplained magic numbers; thresholds go in `config.py` with a comment.
- Every non-obvious choice gets a one-line comment explaining why. The author must be able to explain all code in a live interview, so **do not write code that is cleverer than needed**.
- Add tests for retrieval safety rules, phone normalisation, ordering, and the 7-day boundary.

## What NOT to do
- Do not modify `baseline.py` logic or delete it.
- Do not commit `.env`, API keys, `*.db` files, or logs containing keys.
- Do not add dependencies or features beyond the plan (no vector DB, no auth, no frontend framework other than the approved React website) without asking.
- The chat UI must send a request only when the user presses Send (never per keystroke), and must not retry on its own.
- Chat context: the browser sends at most `CHAT_HISTORY_MAX_MESSAGES` earlier messages; the server trims again and keeps no chat state. Follow-ups (non-empty history) are **never** read from or written to the shared answer cache. With empty history the prompt must stay byte-identical to the single-question prompt (tested), so the official eval stays valid.
- Do not report results you did not run. If you could not run something, say so.
- Do not say "it works" without running it. Run the command and show the output.
- Do not fabricate numbers, prices, model names, or KB facts.

## Working style
- Work in small steps and wait for the author's review at each step. Explain what you did and why, in plain words.
- When unsure about a requirement, ask instead of assuming.
- When the author tells you something is wrong, check the claim before agreeing or disagreeing.
- Keep a list as you go of anything you got wrong or did sub-optimally, and anything the author chose differently from your suggestion. It feeds `AI_NOTES.md`.

## AI_NOTES.md template (author fills in from real events)
```
## 3 places the AI was wrong or sub-optimal
1. What happened / how I caught it / how I fixed it
2. ...
3. ...
## 1 decision I made against the AI's suggestion
What the AI suggested / what I chose / why
```

## Definition of done
- Fresh clone runs from the README in under 5 minutes.
- Results table matches `results_*.json`, with the cost formula, prices and dates shown.
- 15-question eval graded by hand, with grades committed.
- Part A: shop renders from JSON, offer banner obeys its dates, works at 375 px, `npm test` passes.
- `CLAUDE.md`, `AI_NOTES.md`, `README.md`, `/ai-logs` present, and no secrets in the repo.
