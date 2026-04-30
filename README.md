# ShipIt — Production AI Readiness Scanner

Paste your LLM integration code. Get a production-readiness scorecard.

**Live:** [shipit.vercel.app](https://shipit.vercel.app)

## What It Does

ShipIt analyzes your LLM code across four categories and gives you a score (0-100) with specific findings and fix suggestions:

| Category | What It Checks |
|----------|---------------|
| **Resilience** | Retry logic, exponential backoff, circuit breaker, graceful degradation, timeouts |
| **Safety** | Input sanitization, output validation, hallucination checks, content filtering, PII handling |
| **Observability** | Structured logging, token tracking, latency measurement, request logging, error categorization |
| **Cost Control** | Budget limits, response caching, model routing, loop detection, max_tokens config |

## How It Works

1. **Static Analysis** (40%): Regex-based pattern detection scans your code for known production patterns
2. **LLM Assessment** (60%): Claude Haiku evaluates your code against a rubric with RAG-retrieved best-practice context
3. **Hybrid Score**: Combines both to prevent gaming while catching nuanced implementations

## The Meta Angle

ShipIt practices what it preaches. The source code demonstrates every pattern it checks for:

- `lib/resilience.py` — Circuit breaker + retry with exponential backoff on Claude calls
- `lib/cache.py` — LRU response caching (same code = instant result)
- `lib/budget.py` — Token budget enforcement (per-request + daily caps)
- `lib/logging.py` — Structured JSON logging with request IDs
- `lib/metrics_store.py` — In-memory metrics aggregation
- `lib/rag/search.py` — BM25 search over production-pattern knowledge base

## Deploy Your Own

```bash
# Clone
git clone https://github.com/arindampaul1993/shipit.git
cd shipit

# Set your API key
cp .env.example .env
# Edit .env with your Anthropic API key

# Deploy to Vercel
npm i -g vercel
vercel --prod
```

Requires: Anthropic API key (`ANTHROPIC_API_KEY` environment variable)

## Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Set API key
export ANTHROPIC_API_KEY="your-key"

# Run locally with Vercel CLI
vercel dev
```

## Architecture

```
api/scan.py       → POST /api/scan (main analysis endpoint)
api/metrics.py    → GET /api/metrics (observability dashboard data)
api/health.py     → GET /api/health (health check)
lib/              → Core logic (analyzer, patterns, resilience, cache, RAG)
knowledge/        → Pattern documents (24 production best-practice docs)
public/           → Frontend (dark-themed terminal UI)
```

## Stack

- **Backend**: Python serverless functions on Vercel
- **Frontend**: Vanilla JS + Tailwind CSS (no build step)
- **AI**: Claude Haiku (claude-haiku-4-5-20251001) via Anthropic SDK
- **RAG**: In-process BM25 over 24 pattern documents (no vector DB needed)
