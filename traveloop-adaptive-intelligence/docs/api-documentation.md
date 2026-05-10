# API Documentation — Traveloop Adaptive Intelligence Engine

Base URL: `http://localhost:8000`
Interactive Docs: `http://localhost:8000/docs`

---

## GET /health

Health check endpoint.

**Response 200:**
```json
{
  "status": "ok",
  "version": "1.0.0",
  "ai_provider": "openai",
  "timestamp": "2025-08-01T06:00:00Z"
}
```

---

## POST /api/v1/personality/analyze

Classify traveler personality.

**Request Body:**
```json
{
  "budget_range_usd": 3000,
  "preferred_activities": ["hiking", "local food"],
  "pace_preference": "moderate",
  "luxury_preference": "mid_range",
  "group_type": "solo",
  "food_interest": "high",
  "travel_duration_days": 7,
  "additional_notes": "First time in Asia"
}
```

**Enum Values:**
- `pace_preference`: `relaxed | moderate | fast | intense`
- `luxury_preference`: `budget | mid_range | luxury | ultra_luxury`
- `group_type`: `solo | couple | family | friends | corporate`

**Response 200:**
```json
{
  "personality_type": "Adventure Seeker",
  "description": "...",
  "travel_tags": ["adventure", "outdoors", "active"],
  "preference_weights": {"adventure": 0.92, "culture": 0.75},
  "recommended_trip_styles": ["Trekking", "Adventure Travel"],
  "ideal_destinations": ["Nepal", "Bali"],
  "avoid_patterns": ["Resort stays"],
  "request_id": "uuid",
  "generated_at": "2025-08-01T06:00:00Z"
}
```

---

## POST /api/v1/intelligence/analyze-trip

Full AI intelligence analysis. Primary endpoint.

**Request Body (key fields):**
```json
{
  "destination": "Bali, Indonesia",
  "trip_duration_days": 7,
  "total_budget_usd": 3500,
  "group_type": "solo",
  "group_size": 1,
  "personality_type": "Adventure Seeker",
  "pace_preference": "moderate",
  "luxury_preference": "mid_range",
  "preferred_activities": ["hiking", "snorkeling"],
  "travel_constraints": ["vegetarian only"],
  "itinerary": [
    {"day": 1, "location": "Denpasar", "activities": ["Hotel check-in"], "estimated_spend": 150}
  ],
  "activities": [
    {"name": "Mount Batur Trek", "day": 3, "duration_hours": 5, "estimated_cost": 45}
  ],
  "weather_conditions": [
    {"condition": "rainy", "affected_days": [4]}
  ],
  "disruptions": [],
  "additional_context": "Optional context"
}
```

**Response 200:**
```json
{
  "trip_health_score": 87.5,
  "trip_health_status": "Excellent",
  "recommendations": [
    {"activity": "Sunrise Trek", "reason": "...", "confidence": 0.91, "confidence_label": "High Confidence"}
  ],
  "budget_analysis": {
    "risk_score": 42,
    "risk_level": "Moderate Risk",
    "alerts": [],
    "optimization_suggestions": []
  },
  "adaptations": [],
  "optimization_results": [],
  "travel_insights": [],
  "reasoning_summary": [],
  "ai_provider_used": "openai",
  "request_id": "uuid",
  "generated_at": "...",
  "processing_time_ms": 4820
}
```

---

## POST /api/v1/summary/generate

Generate concise trip summary.

**Request Body:**
```json
{
  "destination": "Bali, Indonesia",
  "trip_duration_days": 7,
  "total_budget_usd": 3500,
  "highlights": ["Mount Batur Sunrise"],
  "personality_type": "Adventure Seeker",
  "group_type": "solo",
  "trip_health_score": 87.5,
  "budget_risk_score": 42
}
```

**Response 200:**
```json
{
  "headline": "7 Days in Bali — Adventure & Culture",
  "executive_summary": "...",
  "key_highlights": ["Mount Batur Sunrise Trek"],
  "key_concerns": ["Day 6 spending may exceed estimate"],
  "action_items": ["Book trek 3 weeks in advance"],
  "trip_health_score": 87.5,
  "budget_risk_score": 42,
  "request_id": "uuid",
  "generated_at": "..."
}
```

---

## Error Responses

All errors follow this format:
```json
{
  "error": "ERROR_CODE",
  "message": "Human-readable description",
  "details": null,
  "request_id": "uuid",
  "timestamp": "2025-08-01T06:00:00Z"
}
```

| HTTP Code | Error | Cause |
|-----------|-------|-------|
| 422 | `VALIDATION_ERROR` | Invalid request body fields |
| 500 | `INTELLIGENCE_ENGINE_ERROR` | AI call or internal failure |
| 503 | `SERVICE_UNAVAILABLE` | AI provider unreachable |
