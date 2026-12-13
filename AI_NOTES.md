# AI_NOTES.md

How I used the AI tool (Claude Code) on this project, and where I had to correct it.
The instructions I gave it are in [CLAUDE.md](CLAUDE.md). The raw notes kept during the work
are in [ai-logs/running-notes.md](ai-logs/running-notes.md), and the session transcripts are in
[ai-logs/](ai-logs/).

## 3 places the AI was wrong or sub-optimal

### 1. The "improved" bot saved tokens by refusing to chat

**What happened.** The AI's first improved pipeline used a word-coverage check: if fewer than
half of the meaningful words in a message appeared in the best-matching KB entry, the bot
skipped the LLM and sent a fixed reply: "I'm not sure, please contact support". This looked
good on paper: it was cheap (improved v2: Rs 9.29 per 1,000 questions vs Rs 52.71 for the
baseline) and it passed the 15 eval questions.

**How I caught it.** I tested it as a customer would, in the chat widget. When I typed "hello",
the bot told me to contact the support team. "thanks" and any general coffee question
("what is espresso?") got the same reply. The eval set had no greetings or small talk, so it
never showed this. The design was tuned to the test, not to a real chat. When the AI
re-planned, its new plan still answered "not sure" to any coffee question outside the KB.
I rejected that plan too: common coffee questions deserve a short, helpful answer.

**How I fixed it.** I had the AI remove the gate. Low coverage is now only a hint in the prompt,
and those messages go to the small model. The prompt tells the model what to do in each case:
greetings get a warm reply, off-topic messages get a friendly redirect, and general coffee
questions get a brief answer from general knowledge. Daily Brew facts (prices, policies,
offers, delivery) still come only from the KB. If the KB doesn't have the answer, the bot says
"not sure" and offers support. I updated rules 6 and 7 in CLAUDE.md to match. I also added
14 extra chat cases (`eval/extra_questions.txt`) with the expected behaviour written before
running them, so this kind of gap gets measured.

**What it cost (reported, not hidden).** The longer prompt raised average input tokens from
328 (v2) to 615 (v3). The cost saving fell from 82% to 69%. The new freedom also caused one
real hallucination: the bot offered "our lighter roasts", but the KB lists only a medium
roast (extra case E7). Both are in the README.

### 2. The AI wasted a full baseline run on a Windows encoding crash

**What happened.** The starter `baseline.py` writes its results with `open(..., "w")` and no
encoding, but with `ensure_ascii=False`. On Windows the default encoding is cp1252. One model
answer contained a narrow no-break space (U+202F), which cp1252 can't write. The AI ran the
script without checking this, so it crashed at the very end, after all 15 API calls were
already paid for. The answers were lost.

**How I caught it.** The traceback at the end of the run: `UnicodeEncodeError: 'charmap' codec`.

**How I fixed it.** The obvious fix is `encoding="utf-8"` in `baseline.py`, but the baseline must
stay the unchanged starter code to be a fair comparison. So instead every script runs with
`python -X utf8 ...`, which makes UTF-8 the default without touching the file. This is
documented in CLAUDE.md and the README. Lesson: check that the output can be written
**before** spending money on API calls.

### 3. Improved v1 failed the angry-customer question

**What happened.** In the first improved run (`results_history/results_improved_v1.json`), eval
Q7 got the generic "not sure, contact support" reply. Q7 is an angry customer whose cold brew
arrived leaking: the worst possible answer for an upset customer. There were two causes in the
AI's retrieval code:
- A stemmer bug: "arrived" became `arriv` but "arrives" became `arrive`, so they didn't match.
- A design gap: angry messages are full of words no KB entry contains ("worst", "service",
  "angry"), so word coverage is low even when the right entry exists. The damaged-item entry
  (kb-018) wasn't even in the top 3.

Q8 (Hinglish) had the right content but switched to Devanagari script mid-sentence, although
the customer wrote in Roman letters.

**How I caught it.** By reading the v1 answers against `eval/expected.md`.

**How I fixed it.** Fixing a failure after seeing the test result is exactly what rule 9 in
CLAUDE.md warns about, so I chose a **general** fix plus full disclosure, not a patch for Q7:
- The stemmer now drops a final "e".
- A new safety rule: complaints never get "not sure", and damaged, leaking or wrong items
  always include kb-018.
- One prompt line: "reply to Hinglish in Roman letters".

I checked the fix on **new** dev complaint questions (`tests/dev_questions.py`), not on Q7. The
README shows v1 and v2 side by side.

## 1 decision I made against the AI's suggestion

**What the AI suggested.** For the shared answer cache (customer B gets customer A's answer to
the same question, with no LLM call), the AI proposed caching medical and complaint answers too.
Its reasoning was that they are "the same safe policy answer for everyone".

**What I chose.** Never cache medical questions or complaints. They always get a fresh answer
from the big model. (Also never cached: messages with personal data, order hand-overs and
errors.)

**Why.**
- The cache matches on "same meaningful words", not on exact meaning. Two health questions
  can share most of their words and still differ in the one detail that matters (pregnant vs
  breastfeeding, one medicine vs another).
- An angry customer should get an apology for *their* problem, not a reply written for someone
  else.
- These are the two places where a wrong answer costs the most trust. They are also rare, so
  caching them would save almost nothing.

## Other things I caught along the way (short)

- **"You're not sending the entire KB, are you?"** I asked this when the improved input tokens
  went up. The AI checked: the improved version does send only the top 3 KB entries. But the
  check showed that the new chat instructions alone are 1,953 characters, almost half the size
  of the whole KB (4,515). It also showed a retrieval weakness. For "How long does the cold brew
  last after opening?", kb-015 (subscriptions, which contains "as long as") ranks above kb-001
  (storage), because "long" counts as a keyword. kb-001 is still in the top 3, so the answer is
  right. **Not fixed yet.** It is in the README's next steps.
- **Out-of-date model names.** The Llama models first planned in CLAUDE.md had been shut down
  on Groq's free tier (2026-08-16). This was caught by checking Groq's deprecations page before
  writing `config.py`. I chose `openai/gpt-oss-120b` and `openai/gpt-oss-20b` instead.
- **A test that could never fail.** The AI wrote a stemmer test ending in `... or True`. It was
  caught on review before running, and fixed.
- **A grading count bug.** `measure.py` didn't count a bolded `**Bad**` grade (it showed 12/13
  instead of 12/14). It was caught because the totals didn't add up, then fixed and tested.
- **The wrong confidence signal.** The AI first planned a BM25 score threshold for "low
  confidence". On the dev questions, in-scope and off-topic scores overlapped (2.23 vs 2.81).
  We switched to word coverage, which separated them cleanly (0.60–1.00 vs 0.00–0.33).
