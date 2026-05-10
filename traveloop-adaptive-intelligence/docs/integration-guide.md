# Integration Guide — Traveloop AI Engine

## Overview

This guide covers integration patterns for connecting the Traveloop AI Engine to the main Traveloop backend.

---

## Pattern A: Run as Microservice (Recommended for Hackathon)

Run the AI engine as a separate service and call it via HTTP from the main backend.

```
Main Backend (Node/Python/etc.)
    └─► HTTP POST → AI Engine (port 8000)
                       └─► Returns JSON intelligence
```

### Main Backend Call Example (Node.js)

```javascript
const aiEngineUrl = process.env.AI_ENGINE_URL || 'http://localhost:8000';

async function analyzeTripWithAI(tripData) {
  const response = await fetch(`${aiEngineUrl}/api/v1/intelligence/analyze-trip`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(tripData),
  });
  return response.json();
}
```

### Main Backend Call Example (Python)

```python
import httpx

AI_ENGINE_URL = os.getenv("AI_ENGINE_URL", "http://localhost:8000")

async def analyze_trip_with_ai(trip_data: dict) -> dict:
    async with httpx.AsyncClient(timeout=90) as client:
        response = await client.post(
            f"{AI_ENGINE_URL}/api/v1/intelligence/analyze-trip",
            json=trip_data,
        )
        response.raise_for_status()
        return response.json()
```

---

## Pattern B: Merge Directly into Main Backend

Copy the `app/` module directly into the main backend.
See `docs/merge-instructions.md` for step-by-step instructions.

---

## Recommended Integration Flow

```
User submits trip form
        │
        ▼
Main backend validates trip data
        │
        ├─► POST /api/v1/personality/analyze  ─► Store personality_type
        │
        ├─► POST /api/v1/intelligence/analyze-trip  ─► Store full intelligence
        │
        ├─► POST /api/v1/summary/generate  ─► Use for dashboard card
        │
        └─► Display unified results to user
```

---

## CORS Configuration

The AI engine allows all origins by default in development.
For production, set:

```env
CORS_ORIGINS=https://yourdomain.com,https://app.traveloop.ai
```

---

## Authentication

The AI engine has **no built-in authentication**.

If you need to secure the AI endpoints:
1. Add an API Gateway (Nginx, AWS API Gateway) in front
2. Or add FastAPI `Depends` authentication in `routes/`
3. Or use network-level isolation (private subnet)

---

## Performance Tips

- The intelligence endpoint runs 3 engines in parallel — typical response time: 3-8 seconds
- Use the summary endpoint for lightweight dashboard use cases (faster)
- Pass `personality_type` from a prior personality call to skip re-classification
- Cache personality results per user (personality changes slowly)
