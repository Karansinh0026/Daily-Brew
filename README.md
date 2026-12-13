# Daily Brew: coffee shop website + Brew Buddy, cheaper and better

Take-home for the Tech Intern role. "Daily Brew" is a made-up D2C coffee brand.

| Part | Status |
|---|---|
| **Part B** (mandatory): make Brew Buddy cheaper without worse answers | Done: retrieval + model routing + skip-the-LLM + shared cache, measured on 15 eval questions and 14 extra chat cases |
| **Part A**: product page template + offer banner | Done, as a small shop website: 5 products from JSON files, product pages, date-driven offer banner, cart and demo checkout, mobile-first |
| Brew Buddy chat on the site | Done: floating chat widget on every page, runs the improved pipeline |
| Part C: "Where is my order?" tool | Not built (Part A was chosen instead) |

AI usage: instructions in [CLAUDE.md](CLAUDE.md) (and [AGENTS.md](AGENTS.md)), mistakes and
decisions in [AI_NOTES.md](AI_NOTES.md), transcripts and notes in [ai-logs/](ai-logs/).

---

## Run it in under 5 minutes

You need Python 3.11+, Node 18+ and a free [Groq](https://console.groq.com) API key.

```bash
pip install -r requirements.txt
cp .env.example .env              # then put your GROQ_API_KEY in .env (Windows: copy .env.example .env)

cd frontend && npm install && npm run build && cd ..
python -X utf8 chat_api.py        # the website + chat: open http://127.0.0.1:5000
```

Tests and the results table (no API calls):

```bash
python -m pytest                  # 122 Python tests (retrieval safety rules, router, cache, measure, chat API)
cd frontend && npm test && cd ..  # 21 shop tests (prices, shipping, COD limit, offer dates, checkout form, cart)
python -X utf8 measure.py         # rebuilds the results table from the committed results_*.json
```

Re-run the measurements yourself (about 60 requests to Groq, a few rupees):

```bash
python -X utf8 run_extra_cases.py # optional: 14 extra chat cases (run this BEFORE baseline.py)
python -X utf8 baseline.py        # -> results_baseline.json  (starter code, whole KB, big model)
python -X utf8 improved.py        # -> results_improved.json  (fresh in-memory cache)
python -X utf8 measure.py         # -> prints the table, writes results_summary.md
```

Why `-X utf8`: the starter `baseline.py` writes JSON without `encoding=`, which crashes on
Windows (cp1252). `-X utf8` fixes that without changing the starter code.
Why `python -m pytest`: a bare `pytest` may belong to another Python install.
**After changing the KB, restart `chat_api.py`**: it loads the KB once at start-up (see the
honest notes).

---

## What I changed (Part B)

**Baseline** (`baseline.py`): the starter code, unchanged. I only filled in `call_llm`, which
calls Groq through `brewbuddy/llm.py`. Every question gets the whole KB (22 entries) and the
big model.

**Improved** (`improved.py`). For each message:

1. **Skip the LLM for order status.** "Where is my order?" gets a fixed hand-over message (from
   kb-004): ask for the order number, hand over to support. There is no LLM call, because the
   bot has no order data and must not invent a status.
2. **Retrieval** (`brewbuddy/retrieval.py`): BM25 (`rank_bm25`) sends only the **top 3** KB
   entries, not all 22. The tokenizer lowercases, maps common Hinglish words to English ("din"
   becomes "days"), drops filler words, trims word endings, and reads "₹" as "price".
   Safety rules that can never be removed:
   - Medical-looking questions always include kb-003 ("see your doctor").
   - Damaged, leaking or wrong items always include kb-018.
3. **Model routing** (`brewbuddy/router.py`): the big model only where a mistake is costly
   (medical, complaints), where the question is harder (Hinglish, more than 30 words). The
   small model handles everything else.
4. **Shared answer cache** (`brewbuddy/cache.py`, chat only): if another customer already asked
   the same question (same meaningful words), the stored answer is reused with no LLM call.
   It runs on SQLite with a 7-day expiry. Any KB, prompt or model change clears it. It never
   stores medical questions, complaints, personal data or order hand-overs.
5. **`reasoning_effort="low"`**: gpt-oss models bill hidden reasoning as output tokens. The
   baseline uses the provider default.
6. **Chat context (follow-up questions)**, added 2026-12-13. Before this, every message was
   treated as a new chat. After the order hand-over asked for an order number, replying "1234"
   got a greeting. Now:
   - **The browser sends the last 6 messages** with each question:
     `POST /api/chat {"message": "...", "history": [{"role": "user"|"assistant", "content": "..."}]}`.
     `history` is optional. The server keeps no chat state. It trims the history to 6 messages
     of up to 600 characters each, so the extra input tokens per call are capped.
   - **Order number after the hand-over:** a fixed reply ("I've noted order number 1234 for our
     support team...", from kb-004 and kb-020), with no LLM call. This is a demo: nothing is
     actually sent to a support team.
   - **Follow-up search:** if the message alone matches nothing ("how much is it?"), retrieval
     runs again together with the customer's previous message.
   - **Safety rules cover the whole window:** a medical or damaged-item message earlier in the
     chat keeps kb-003 / kb-018 and the big model on later turns. Order status is judged on the
     current message only.
   - **The shared cache is used only for a chat's first message.** A follow-up's answer depends
     on the earlier turns, so it must never be served to another customer.
   - **With no history, the prompt and routing are exactly as before,** so the official
     15-question results still apply. A test checks this.
   - The widget has a "Start a new chat" button that clears the context.

Why these: the baseline prompt is ~1,700 input tokens and most of that is the KB, so retrieval
is the biggest saving. Most questions are simple, so routing them to a model that costs about
half is the next one. The order-status skip is as much about safety as cost.

---

## Results

The KB has 22 entries: kb-001..005 given, kb-006..020 mine, and kb-021 (Hazelnut Cold Brew)
and kb-022 (Cold Brew Coffee Bags) added for the shop. Both versions were re-run after
kb-021 and kb-022 were added, so the shop and Brew Buddy describe the same products.

### Official eval: 15 questions (`eval/questions.txt`, expected answers in `eval/expected.md`)

| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 questions (₹) | Avg latency (s) | LLM calls | Good answers (out of 15) |
|---|---|---|---|---|---|---|
| Baseline | 1680.7 | 183.1 | 63.56 | 0.82 | 15/15 | 11/15 * |
| Improved | 629.7 | 72.6 | 16.81 | 0.44 | 14/15 | 15/15 * |

**Cost saving: 74% per 1,000 questions.**

\* Grades are the AI's draft (`eval/grades_ai_draft.md`), which I am checking answer by answer.
Once `eval/grades.md` (my hand grades) exists, `measure.py` uses it instead.
The 4 baseline "Bad" grades:
- **Q8 and Q9:** correct, but written in Devanagari script for a Roman-script Hinglish question.
- **Q6:** "not sure" to the IPL question, without saying what Brew Buddy can help with.
- **Q14:** misses "away from sunlight" and "within 4 weeks" for bean storage.

Read the notes in the grades file.

Improved routes on these 15: 7 small model (simple), 2 small model (no close KB match), 2 big
(medical), 2 big (Hinglish), 1 big (complaint), 1 fixed hand-over (order status).

### Extra chat cases: 14 messages (`eval/extra_questions.txt`, supplementary)

Greetings, off-topic, general coffee questions, a decaf question, a Hinglish pregnancy
question, an order with an ID, and a repeated question (to show a cache hit). The expected
behaviour (`eval/extra_expected.md`) was written before running them.

| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 (₹) | Avg latency (s) | LLM calls | Good answers |
|---|---|---|---|---|---|---|
| Baseline | 1575.4 | 161.1 | 58.89 | 0.84 | 14/14 | 10/14 * (4 OK) |
| Improved | 547.9 | 60.3 | 11.52 | 0.43 | 12/14 | 12/14 * (2 OK) |

### How it changed over time (all runs kept in `results_history/`)

| Version | What changed | KB | Avg in | Avg out | ₹ / 1,000 | LLM calls | Known failures |
|---|---|---|---|---|---|---|---|
| Baseline run 1 | starter code | 20 | 1356.3 | 169.2 | 52.71 | 15/15 | Hinglish answered in Devanagari |
| Improved v1 | retrieval + routing + order skip + word-coverage gate | 20 | 288.4 | 38.1 | 7.85 | 11/15 | **Q7 angry customer got "not sure"**; Q8 switched to Devanagari |
| Improved v2 | stemmer fix, complaint rule, "Roman letters" prompt line | 20 | 328.2 | 42.7 | 9.29 | 12/15 | none on the eval, but "hello" got "contact support" in the chat |
| Baseline run 2 | same code, re-run | 20 | 1356.3 | 166.5 | 52.53 | 15/15 | Devanagari (Q8, Q9), IPL (Q6) |
| Improved v3 | gate removed, natural-chat prompt, general coffee answers, shared cache | 20 | 614.7 | 71.1 | 16.24 | 14/15 | E7 invented "our lighter roasts" |
| Baseline run 3 (current) | same code, KB grew for the shop | 22 | 1680.7 | 183.1 | 63.56 | 15/15 | as run 2, plus Q14 |
| Improved v3 (current) | same code, KB grew for the shop | 22 | 629.7 | 72.6 | 16.81 | 14/15 | none Bad (E7, E11 only OK) |

Two things this shows:
- v3 costs more than v2 on purpose: v2 was cheaper because it refused to chat. See
  [AI_NOTES.md](AI_NOTES.md) #1.
- Adding 2 KB entries gave **every** baseline question 24% more input tokens (it sends the whole
  KB), so it costs 21% more. The improved version barely moved (+15 input tokens), because it
  still sends only 3 entries. The saving grows as the KB grows.

### Cost formula

```
cost per question (USD) = input_tokens / 1e6 × input price + output_tokens / 1e6 × output price
cost per 1,000 questions (₹) = average cost per question × 1,000 × 92.839915 ₹/USD
```

- `openai/gpt-oss-120b` (big): $0.33 input / $0.71 output per 1M tokens
- `openai/gpt-oss-20b` (small): $0.17 input / $0.36 output per 1M tokens
- Prices from https://console.groq.com/docs/models, checked 2026-12-11. USD to INR 92.839915
  (open.er-api.com, 2026-12-11). All values live in `brewbuddy/config.py`.
- Each answer is priced with the model that actually answered it.
- Tokens are the API's `usage` numbers, never estimates.
- Fixed replies and cache hits count as 0 tokens = ₹0, and **stay in the averages**.
- All input is priced at the full rate. Groq's cheaper cached-input price is ignored, so the
  saving is not overstated.
- Latency excludes HTTP 429 retry waits (the free tier rate-limits often). The baseline's
  waits are logged in `retry_waits_baseline.json` and subtracted, because `baseline.py`'s timer
  can't be changed.

---

## Part A: the shop website

Open http://127.0.0.1:5000 after the run steps above. The page is a small coffee shop with
Brew Buddy in the corner of every page.

**Content comes from JSON, not HTML** (`frontend/public/content/`):
- `catalog.json` lists the products to show. Each product is one file in `products/<slug>.json`
  with name, size, price, MRP, 3 benefits, ingredients, how to serve, storage, 4 FAQs, reviews,
  and the questions offered to Brew Buddy.
- One template (`ProductPage.jsx`) renders all 5 products, including Part A's "Classic Cold
  Brew, 200 ml × 6" (₹540, MRP ₹600) and the "Hazelnut Cold Brew" second product.
- **To add a product:** add a JSON file and its slug in `catalog.json`. No code change, no
  rebuild: the files are fetched at run time. Also add a KB entry, so Brew Buddy knows it.
- Every product fact comes from the KB (each file lists its `kbSources`), so the shop and the
  bot never disagree. The reviews are labelled as sample reviews written for the demo.

**Offer banner** (`content/offer.json`): text, code (BREW15, from kb-014), `startsAt`, `endsAt`.
- It shows only between the 2 dates (both inclusive) and hides itself otherwise.
- A missing or unreadable date hides it too ("fail closed"), and `"enabled": false` hides it at
  once.
- To check without changing your clock, add `?preview_date=`: try
  http://127.0.0.1:5000/?preview_date=2027-03-01 (hidden) and
  http://127.0.0.1:5000/?preview_date=2026-12-20 (shown).

**Cart and checkout (demo).** The backend wasn't the priority, so the cart lives in the browser
(`localStorage`). Checkout validates the form and shows a demo confirmation. **No payment is
taken, there are no card fields, and nothing is sent to a server.** The page says so. The rules
come from the KB, in `frontend/src/lib/storeRules.js`:
- BREW15 = 15% off (kb-014).
- Shipping is ₹49 up to ₹499 and free above ₹499, judged after the discount (kb-014).
- Cash on delivery only up to ₹2,000 (kb-016).
- Subscribe and Save on the Classic: 10% off, every 2 or 4 weeks (kb-015).
- India pin codes only (kb-019).

**Mobile-first.** Base styles target a 375 px phone; wider screens add columns. I checked it at
375 px and 1280 px with headless Microsoft Edge, clicking through: add to cart (with a
subscription and a grind option), checkout errors, confirmation, offer dates, unknown product.

**Photos** are from Wikimedia Commons under CC0, public-domain, CC BY or CC BY-SA licences.
- They are credited on the site's **Photo credits** page (`#/credits`, from
  `content/credits.json`).
- I skipped any photo that showed a real brand.

**Bonus: releasing this safely on a live store.**
- **Preview:** ship it behind a preview URL first and check it on real phones.
- **Test:** run the unit tests in CI, then a quick click-through (the same flow I scripted).
- **Roll out:** use a feature flag or a small share of traffic first.
- **Undo:** because content is JSON, a bad offer or price is fixed by editing or reverting one
  file, and the banner can be killed with `"enabled": false`. A bad code release is undone by
  redeploying the previous build, which stays ready.

---

## Honest notes: what's weak or unproven

- **A stale server gave a wrong answer during my own testing.** An old `chat_api.py` started
  before kb-021 was added was still running on port 5000, which Windows allows. It told me it
  was "not sure" of the Hazelnut Cold Brew price.
  - The pipeline itself is fine: 5 out of 5 fresh runs answered ₹600.
  - The cache's version check worked: the wrong answer was stored under the old KB's
    fingerprint, so the new server never serves it.
  - Lesson: restart the server after any KB change.
- **Decaf question (E7).** In v3 with the 20-entry KB, improved invented "our lighter roasts"
  (Bad). In the current run it says "you might try a lighter roast", which is not a Daily Brew
  claim but still points to a roast we don't sell (graded OK, borderline). The general-answers
  freedom causes this.
- **The order hand-over is robotic (E11).** It asks for the order number even when the customer
  already gave it ("DB10231"). Safe, but not great.
- **Part of the output-token saving comes from `reasoning_effort="low"`,** not from
  retrieval. gpt-oss counts hidden reasoning as output tokens. The baseline uses the provider
  default.
- **The chat prompt is long.** Input tokens doubled from v2 to v3 (328 to 615). The
  instructions alone are about 2,000 characters.
- **Retrieval ranking is imperfect.** The right entry still makes the top 3 each time below,
  so the answer is right, but it ranks second:
  - For "How long does the cold brew last after opening?", kb-015 (subscriptions: "as long
    as...") ranks above kb-001 (storage), because "long" counts as a keyword.
  - For "price of the classic cold brew 6-pack", the new kb-021 (Hazelnut, which mentions "our
    Classic Cold Brew") ranks above kb-006 (Classic).
- **The baseline shows internal KB ids to customers** ("see kb-022", "per KB-002"), because its
  prompt doesn't forbid it. The improved version doesn't do this.
- **The cache saves nothing on this eval.** All 15 questions are different, and the eval uses a
  fresh cache. Only the repeated extra case (E14) shows a hit. The real saving depends on how
  often customers repeat questions, which I haven't measured.
- **Small, noisy eval.** 15 questions, one run each.
  - `temperature=0` is not fully deterministic on Groq: the baseline's Q14 answer was Good in
    run 2 and Bad in run 3.
  - Some changes in wording between runs also come from prompt changes.
- The fix for Q7 came after seeing the eval result. I made it a general rule, tested it on new
  dev questions and show v1 next to v2, but it is still a fix made after seeing the test.
- **Chat context limits (2026-12-13):**
  - "I ordered last week" → "when will it arrive?" is not caught as an order-status question,
    because the second message has no order word. It goes to the LLM, which has the history
    and the "never invent tracking details" rule, but it doesn't get the fixed hand-over.
  - Follow-up search only runs when the message alone matches nothing. "how long does it
    last?" matches kb-015 on the word "long", so kb-001 (storage) is missed even with
    context. This is the same ranking weakness as above.
  - Follow-ups pay for the history: up to 6 extra messages of input tokens on every call, and
    no cache. Not yet measured (Phase 2: `run_multiturn.py`, still to do).
  - The history comes from the browser, so a user could edit their own chat's history. The
    safety rules still run on every request, and the server accepts only `user`/`assistant`
    roles, so nobody can inject a system message.
- **Shop content:** product copy beyond the KB facts (taglines, review text) is made-up demo
  content, as Part A asks.

---

## Bonus: launching in Dubai (design only, not built)

I wouldn't copy the bot. I'd add a country layer:
- **One config file per country** (`config/in.yaml`, `config/ae.yaml`): currency (INR/AED),
  delivery times, COD limits, support hours, languages (`en, hi-Latn` vs `en, ar`). The shop's
  `storeRules.js` values would come from the same file.
- **A split KB.** Shared entries stay shared (brewing, caffeine, kb-003 health). Country entries
  go in `kb/in/` and `kb/ae/` (prices, delivery, offers, payments). Retrieval loads shared +
  the customer's country.
- **Per-country product prices.** The product JSONs keep one shared description, with prices
  per country (`"price": {"IN": 540, "AE": 25}`).
- **One prompt template.** Country name, currency and reply languages are filled in from the
  config.
- **Arabic support.** The router sends Arabic to the big model, the way it does Hinglish. The
  tokenizer gets Arabic stopwords, or a small Arabic-to-English keyword map like the Hinglish
  one.
- **Country-aware cache.** The country is part of the cache key, so an AED answer is never
  served to an Indian customer.
- **Its own eval set** per country (`eval/ae/questions.txt`), with Arabic and English questions,
  measured the same way.

---

## What I'd do next with another week

1. **Shrink the chat prompt** back toward v2's ~330 input tokens while keeping the natural
   replies, and measure both.
2. **Fix the decaf answer (E7)** with a stricter "only suggest products in the KB" line and a
   test case. **Fix E11**: detect an order ID in the first message too and acknowledge it in
   the hand-over (an order number sent *after* the hand-over is already handled).
3. **Improve retrieval ranking.** Treat question words like "long" in "how long" as filler, and
   weight product names. Measure on the dev set, not the eval.
4. **A bigger, sturdier eval.** 50+ questions, 3 runs each to measure noise, and an LLM judge
   (bonus) checked against my hand grades.
5. **Measure the cache hit rate** on a realistic sample of customer messages.
6. **Real orders.** Send checkout to the Flask API and store orders in SQLite, which is also the
   start of Part C's "Where is my order?" tool.
7. **Measure conversation memory** (built 2026-12-13): cost and latency of follow-up
   questions vs the baseline, on scripted multi-turn conversations.

---

## Repo layout

```
kb/                 22 KB entries (kb-001..005 given, 006..022 mine; 021-022 added for the shop)
eval/               questions, expected answers (written before any run), grades, extra chat cases
baseline.py         starter code, only call_llm filled in
improved.py         optimised pipeline (BrewBuddy class)
brewbuddy/          config.py (models, prices, FX, thresholds), llm.py (Groq + 429 retries),
                    retrieval.py (BM25 + safety rules), router.py, cache.py (shared SQLite cache)
measure.py          builds the results table from results_*.json
run_extra_cases.py  runs the 14 extra chat cases on both versions
chat_api.py         Flask API (POST /api/chat), serves the built website
frontend/           Vite + React website
  public/content/   catalog.json, products/*.json, offer.json, credits.json (Part A content)
  public/images/    product and site photos (Wikimedia Commons, see credits.json)
  src/lib/          plain-JS shop rules: prices, offer dates, checkout validation, cart, router
  src/components/   shop/ (product grid and page, cart, checkout), site/ (hero, help, guides), chat/
  tests/            node --test unit tests for src/lib
results_history/    earlier runs and their grades (20-entry KB)
tests/              pytest: retrieval safety rules, router, cache, measure, chat API
ai-logs/            AI session transcripts and running notes
```
