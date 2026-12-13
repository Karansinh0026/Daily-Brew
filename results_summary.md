## Official eval (15 questions, eval/questions.txt)

| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 questions (Rs) | Avg latency (s) | LLM calls | Good answers |
|---|---|---|---|---|---|---|
| Baseline | 1680.7 | 183.1 | 63.56 | 0.82 | 15/15 | 11/15 (AI draft) |
| Improved | 629.7 | 72.6 | 16.81 | 0.44 | 14/15 | 15/15 (AI draft) |

Cost saving: **74%** per 1,000 questions.

Improved routes: complaint: big model x1; hinglish: big model x2; medical: big model x2; no close KB match: small model x2; order status: fixed hand-over (kb-004) x1; simple question: small model x7

## Extra chat cases (14 messages, eval/extra_questions.txt; supplementary)

| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 questions (Rs) | Avg latency (s) | LLM calls | Good answers |
|---|---|---|---|---|---|---|
| Baseline | 1575.4 | 161.1 | 58.89 | 0.84 | 14/14 | 10/14 (AI draft) |
| Improved | 547.9 | 60.3 | 11.52 | 0.43 | 12/14 | 12/14 (AI draft) |

## Cost formula and prices

cost per question (USD) = input_tokens / 1e6 x input price + output_tokens / 1e6 x output price (price of the model that answered; fixed replies and cache hits = 0 tokens = Rs 0, kept in the averages)
cost per 1,000 questions (Rs) = average cost per question x 1000 x 92.839915 Rs/USD
- `openai/gpt-oss-120b`: $0.33 input / $0.71 output per 1M tokens
- `openai/gpt-oss-20b`: $0.17 input / $0.36 output per 1M tokens
- Prices from https://console.groq.com/docs/models, checked 2026-12-11; USD->INR 92.839915 (open.er-api.com, 2026-12-11).
- Tokens are the API `usage` numbers. gpt-oss output tokens include hidden reasoning tokens.
- Baseline latency excludes 429 retry waits (side log); improved latency excludes them too.
