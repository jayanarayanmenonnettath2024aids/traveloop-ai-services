# Merge Instructions — Traveloop AI Engine

> This guide tells your teammates exactly how to merge selected modules from this AI engine repository into the main Traveloop backend.

---

## What Is Safe to Copy

All modules are independently mergeable. You can copy any or all of the following:

| Module | Directory | Required? | Notes |
|--------|-----------|-----------|-------|
| Full AI engine | `app/` | ✅ Required | Core application |
| Config | `app/config/` | ✅ Required | Settings loader |
| Utils | `app/utils/` | ✅ Required | AI client, logger, parsers |
| Models | `app/models/` | ✅ Required | Pydantic types |
| Prompts | `app/prompts/` | ✅ Required | All LLM prompts |
| Engines | `app/engines/` | ✅ Required | AI engine modules |
| Services | `app/services/` | ✅ Required | Business logic |
| Routes | `app/routes/` | ✅ Required | API endpoints |
| Middleware | `app/middleware/` | ✅ Recommended | Error handling |
| Constants | `app/constants/` | ✅ Recommended | App constants |
| Examples | `examples/` | Optional | Frontend integration |
| Docker | `dockerfile`, `docker-compose.yml` | Optional | If running separately |

---

## Step-by-Step Merge Guide

### Step 1 — Copy Files

```bash
# From within the main Traveloop backend repo:
cp -r path/to/traveloop-adaptive-intelligence/app/engines ./app/
cp -r path/to/traveloop-adaptive-intelligence/app/services ./app/
cp -r path/to/traveloop-adaptive-intelligence/app/routes ./app/
cp -r path/to/traveloop-adaptive-intelligence/app/prompts ./app/
cp -r path/to/traveloop-adaptive-intelligence/app/models ./app/
cp -r path/to/traveloop-adaptive-intelligence/app/utils ./app/
cp -r path/to/traveloop-adaptive-intelligence/app/config ./app/
cp -r path/to/traveloop-adaptive-intelligence/app/middleware ./app/
cp -r path/to/traveloop-adaptive-intelligence/app/constants ./app/
```

### Step 2 — Install Dependencies

```bash
pip install -r path/to/traveloop-adaptive-intelligence/requirements.txt
```

Or add these to your existing `requirements.txt`:
```
fastapi
uvicorn[standard]
pydantic>=2.7.0
pydantic-settings>=2.2.0
openai>=1.30.0
google-generativeai>=0.7.0
httpx
tenacity
python-dotenv
python-json-logger
```

### Step 3 — Register Routes in Your Main App

In your main `app.py` or `main.py`:

```python
from app.routes.intelligence_routes import router as intelligence_router
from app.routes.personality_routes import router as personality_router
from app.routes.summary_routes import router as summary_router

app.include_router(intelligence_router, prefix="/api/v1")
app.include_router(personality_router, prefix="/api/v1")
app.include_router(summary_router, prefix="/api/v1")
```

### Step 4 — Add Environment Variables

Add these to your main `.env` file:

```env
# AI Provider
AI_PROVIDER=openai          # or "gemini"
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o

# Gemini (if using)
GEMINI_API_KEY=AIza...
GEMINI_MODEL=gemini-1.5-pro

# Engine Config
AI_TEMPERATURE=0.3
AI_MAX_TOKENS=4096
AI_TIMEOUT_SECONDS=60
AI_MAX_RETRIES=3
```

### Step 5 — Register Error Middleware (Optional)

```python
from app.middleware.error_handler import ErrorHandlerMiddleware, validation_exception_handler
from fastapi.exceptions import RequestValidationError

app.add_middleware(ErrorHandlerMiddleware)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
```

---

## Optional Modules

If you only need specific capabilities:

### Personality-Only Integration
Copy only:
- `app/services/personality_service.py`
- `app/routes/personality_routes.py`
- `app/prompts/summary_prompts.py` (contains PERSONALITY_ANALYSIS_PROMPT)
- `app/utils/`
- `app/models/`

### Budget Analysis Only
Copy only:
- `app/engines/adaptive_engine/budget_engine.py`
- `app/prompts/budget_prompts.py`
- `app/models/response_models.py` (BudgetAnalysis)

---

## Conflict-Free Areas

These files are completely standalone and will NOT conflict with any existing code:

- All files under `app/engines/` — new module namespace
- All files under `app/prompts/` — new module namespace
- `app/utils/ai_client.py` — self-contained AI abstraction
- `app/utils/logger.py` — uses its own logger namespace

---

## Safe Deletion (After Integration)

After merging, you can delete from this repo:
- `dockerfile` and `docker-compose.yml` (if running inside main backend)
- `app/main.py` (replace with main backend's entry point)
- `docs/` (documentation is for standalone use)

---

## Integration Test

After merging, verify integration:

```bash
# Start the merged server and test:
curl http://localhost:8000/health

curl -X POST http://localhost:8000/api/v1/personality/analyze \
  -H "Content-Type: application/json" \
  -d '{"budget_range_usd": 2000, "preferred_activities": ["hiking"], "pace_preference": "moderate", "luxury_preference": "mid_range", "group_type": "solo", "travel_duration_days": 7}'
```

Expected response: `200 OK` with `personality_type` field.
