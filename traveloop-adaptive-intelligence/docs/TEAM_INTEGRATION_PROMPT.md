# Team Integration Prompt — Traveloop AI Engine

> **This file is specifically designed to be read by AI assistants (Claude, GPT-4, Gemini, Cursor, etc.) to help them integrate this module into the main Traveloop backend.**

---

## Context for AI Assistants

You have been given access to the **Traveloop Adaptive Intelligence Engine** — a standalone FastAPI AI microservice. Your job is to help a developer integrate it into either:

1. The main Traveloop backend (merge mode)
2. A separate microservice deployment (standalone mode)

---

## Module Overview

This codebase consists of:

```
app/
├── main.py                         ← FastAPI app (for standalone mode)
├── routes/
│   ├── intelligence_routes.py      ← POST /api/v1/intelligence/analyze-trip
│   ├── personality_routes.py       ← POST /api/v1/personality/analyze
│   └── summary_routes.py           ← POST /api/v1/summary/generate
├── services/
│   ├── intelligence_service.py     ← calls OrchestrationEngine
│   ├── personality_service.py      ← calls AI for personality
│   └── summary_service.py          ← calls AI for summary
├── engines/adaptive_engine/
│   ├── orchestration_engine.py     ← MASTER COORDINATOR (start here)
│   ├── recommendation_engine.py    ← activity recommendations
│   ├── budget_engine.py            ← budget risk scoring
│   ├── adaptation_engine.py        ← disruption adaptation
│   ├── optimization_engine.py      ← route optimization
│   └── reasoning_engine.py         ← AI explanation generation
├── prompts/
│   ├── recommendation_prompts.py   ← recommendation LLM prompts
│   ├── budget_prompts.py           ← budget LLM prompts
│   ├── adaptation_prompts.py       ← adaptation LLM prompts
│   ├── reasoning_prompts.py        ← reasoning LLM prompts
│   └── summary_prompts.py          ← summary + personality + optimization prompts
├── models/
│   ├── request_models.py           ← TripIntelligenceRequest, PersonalityAnalysisRequest
│   ├── response_models.py          ← TripIntelligenceResponse, PersonalityAnalysisResponse
│   └── enums.py                    ← all enum types
├── utils/
│   ├── ai_client.py                ← ONLY file that calls the AI provider
│   ├── logger.py                   ← structured logger factory
│   ├── validators.py               ← input validation helpers
│   ├── parsers.py                  ← JSON parsing helpers
│   └── helpers.py                  ← general utilities
├── config/settings.py              ← pydantic-settings (reads .env)
└── constants/constants.py          ← app-wide string constants
```

---

## Key Integration Rules

When integrating this codebase, follow these rules strictly:

### ✅ DO
- Register all three routers with prefix `/api/v1`
- Copy `app/utils/ai_client.py` as-is — it is the single AI abstraction layer
- Copy all files under `app/prompts/` — prompts must NOT be inlined in services
- Add required env vars from `.env.example` to the main `.env`
- Import `get_logger(__name__)` from `app.utils.logger` in all new files

### ❌ DO NOT
- Inline prompts into service or engine files
- Call the AI provider directly — always go through `ai_client`
- Modify `orchestration_engine.py` unless adding a new engine
- Hardcode API keys anywhere
- Import from `app.main` — only import from `app.routes.*`, `app.services.*`, etc.

---

## Route Registration Template

```python
# In your main FastAPI application:
from app.routes.intelligence_routes import router as intelligence_router
from app.routes.personality_routes import router as personality_router
from app.routes.summary_routes import router as summary_router

api_prefix = "/api/v1"
app.include_router(intelligence_router, prefix=api_prefix)
app.include_router(personality_router, prefix=api_prefix)
app.include_router(summary_router, prefix=api_prefix)
```

---

## Service Call Template

```python
# To call intelligence from within another part of the backend:
from app.services.intelligence_service import intelligence_service
from app.models.request_models import TripIntelligenceRequest

request = TripIntelligenceRequest(
    destination="Bali, Indonesia",
    trip_duration_days=7,
    total_budget_usd=3500.0,
    group_type="solo",
    itinerary=[...],
    activities=[...],
)
result = await intelligence_service.analyze_trip(request)
print(result.trip_health_score)
print(result.recommendations)
```

---

## Environment Variables Required

```env
AI_PROVIDER=openai
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o
AI_TEMPERATURE=0.3
AI_MAX_TOKENS=4096
AI_TIMEOUT_SECONDS=60
AI_MAX_RETRIES=3
```

---

## Adding a New Engine

To extend the orchestration pipeline with a new engine:

1. Create `app/engines/adaptive_engine/my_new_engine.py`
2. Create prompts in `app/prompts/my_new_prompts.py`
3. In `orchestration_engine.py`:
   - Import and instantiate the engine
   - Add it to the parallel or sequential pipeline in `analyze_trip()`
   - Add its output to `TripIntelligenceResponse`
4. Add the new output field to `response_models.py`

---

## Troubleshooting Quick Reference

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError: app.config` | Run from repo root, not from `app/` |
| `AI response not valid JSON` | Check `parsers.py` — `safe_parse_json` handles recovery |
| `AI timeout` | Increase `AI_TIMEOUT_SECONDS` in `.env` |
| `Wrong provider used` | Check `AI_PROVIDER` env var — must be exactly `openai` or `gemini` |
| `Pydantic validation error` | Check request body against `models/request_models.py` |

---

## Testing the Integration

```bash
# Health check
curl http://localhost:8000/health

# Personality analysis
curl -X POST http://localhost:8000/api/v1/personality/analyze \
  -H "Content-Type: application/json" \
  -d @examples/sample_requests.json

# Full trip intelligence (use sample_requests.json > trip_intelligence_request)
curl -X POST http://localhost:8000/api/v1/intelligence/analyze-trip \
  -H "Content-Type: application/json" \
  -d '{"destination":"Bali","trip_duration_days":5,"total_budget_usd":2000,"group_type":"solo","itinerary":[]}'
```
