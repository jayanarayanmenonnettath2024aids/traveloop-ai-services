"""
Traveloop Adaptive Intelligence Engine
tests/conftest.py

Shared test fixtures and mocking utilities.
The AI client is mocked so tests run without a real API key.
"""

import json
import pytest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient

from app.main import app


# ── Mock AI Responses ─────────────────────────────────────────

MOCK_PERSONALITY_RESPONSE = {
    "personality_type": "Adventure Seeker",
    "description": "You thrive on physical challenges and authentic experiences.",
    "travel_tags": ["adventure", "outdoors", "active"],
    "preference_weights": {
        "adventure": 0.92, "culture": 0.75, "luxury": 0.22,
        "food": 0.78, "nature": 0.88, "social": 0.55, "budget_consciousness": 0.65
    },
    "recommended_trip_styles": ["Trekking", "Adventure Travel"],
    "ideal_destinations": ["Nepal", "Bali", "Patagonia"],
    "avoid_patterns": ["Resort stays", "Cruises"],
}

MOCK_RECOMMENDATION_RESPONSE = {
    "recommendations": [
        {
            "activity": "Mount Batur Sunrise Trek",
            "reason": "Matches adventurous personality and photography interest.",
            "confidence": 0.94,
            "confidence_label": "High Confidence",
            "category": "outdoor",
            "estimated_cost_usd": 45,
            "best_day": 3,
            "tags": ["adventure", "photography", "hiking"],
        }
    ],
    "recommendation_summary": "Strong adventure-focused recommendations for Bali.",
}

MOCK_BUDGET_RESPONSE = {
    "risk_score": 42,
    "risk_level": "Moderate Risk",
    "estimated_total_spend_usd": 3150,
    "daily_average_usd": 450,
    "alerts": [
        {
            "day": 6,
            "alert_type": "discretionary_overspend",
            "message": "Day 6 in Seminyak is your highest-spend day.",
            "severity": "medium",
            "amount_usd": 200,
        }
    ],
    "optimization_suggestions": [
        {
            "category": "accommodation",
            "suggestion": "Book northern district to save 25%.",
            "potential_saving_usd": 140,
            "confidence": 0.85,
        }
    ],
    "summary": "Budget is healthy with moderate risk on Day 6.",
}

MOCK_ADAPTATION_RESPONSE = {
    "adaptations": [
        {
            "trigger": "Heavy rainfall on Day 4",
            "original_plan": "Snorkeling at Amed",
            "adaptation": "Move snorkeling to morning (7-11am) before afternoon showers.",
            "affected_day": 4,
            "impact": "Minimal — morning waters are calmer.",
            "confidence": 0.89,
        }
    ],
    "adapted_itinerary_notes": "Adjusted for afternoon rain on Days 4-5.",
    "safety_advisories": [],
}

MOCK_OPTIMIZATION_RESPONSE = {
    "optimization_results": [
        {
            "area": "route",
            "suggestion": "Visit Kintamani before Amed — reduces backtracking.",
            "benefit": "Saves 1.5 hours of driving time.",
            "priority": "high",
            "estimated_saving": "1.5 hours travel time",
        }
    ],
    "optimization_summary": "Route optimization saves significant travel time.",
}

MOCK_REASONING_RESPONSE = {
    "reasoning_summary": [
        {
            "decision": "Recommended Mount Batur Sunrise Trek.",
            "reasoning": "Adventure Seeker profile with 0.92 adventure score perfectly matches.",
            "influenced_by": ["personality_type", "preferred_activities"],
        }
    ],
    "travel_insights": [
        {
            "category": "timing",
            "insight": "Book Mount Batur trek at least 3 weeks in advance in August.",
            "relevance": "Your Day 3 trek is peak-demand in August.",
            "actionable": True,
        }
    ],
}

MOCK_SUMMARY_RESPONSE = {
    "headline": "7 Days in Bali — Adventure, Culture & Perfect Sunrises",
    "executive_summary": "Your Bali itinerary is in excellent health with an 87.5/100 trip health score.",
    "key_highlights": ["Mount Batur Sunrise Trek", "Ubud Rice Terraces"],
    "key_concerns": ["Day 6 Seminyak spending may exceed estimate"],
    "action_items": ["Book Mount Batur trek 3 weeks in advance"],
}


# ── AI Mock Selector ──────────────────────────────────────────

def _mock_response_for_prompt(prompt: str) -> dict:
    """Return the appropriate mock response based on prompt content keywords."""
    # Route exactly based on what the prompt asks for
    if "trip summary" in p or "executive summary" in p:
        return MOCK_SUMMARY_RESPONSE
    elif "travel personality type" in p:
        return MOCK_PERSONALITY_RESPONSE
    elif "recommendation" in p or "recommend" in p:
        return MOCK_RECOMMENDATION_RESPONSE
    elif "budget" in p or "risk_score" in p or "overspend" in p:
        return MOCK_BUDGET_RESPONSE
    elif "adaptation" in p or "disruption" in p:
        return MOCK_ADAPTATION_RESPONSE
    elif "optimization" in p or "route" in p:
        return MOCK_OPTIMIZATION_RESPONSE
    elif "reasoning" in p or "insight" in p:
        return MOCK_REASONING_RESPONSE
    elif "summary" in p or "headline" in p or "highlights" in p or "executive" in p:
        return MOCK_SUMMARY_RESPONSE
    
    # Default to summary response as a fallback for the E2E tests
    return MOCK_SUMMARY_RESPONSE


# ── Fixtures ──────────────────────────────────────────────────

@pytest.fixture(scope="session")
def mock_ai():
    """
    Session-scoped fixture that patches the AI client's generate_structured method.
    All tests using this fixture will never hit a real AI API.
    """
    async def fake_generate_structured(prompt, system=None, temperature=None, max_tokens=None):
        return _mock_response_for_prompt(prompt + (system or ""))

    with patch(
        "app.utils.ai_client.ai_client.generate_structured",
        side_effect=fake_generate_structured,
    ) as mock:
        yield mock


@pytest.fixture(scope="session")
def client(mock_ai):
    """FastAPI TestClient with mocked AI — use this in all tests."""
    with TestClient(app) as c:
        yield c


# ── Sample Payloads ───────────────────────────────────────────

@pytest.fixture
def personality_payload():
    return {
        "budget_range_usd": 3000,
        "preferred_activities": ["hiking", "local food", "photography"],
        "pace_preference": "moderate",
        "luxury_preference": "mid_range",
        "group_type": "solo",
        "food_interest": "high",
        "travel_duration_days": 7,
    }


@pytest.fixture
def intelligence_payload():
    return {
        "destination": "Bali, Indonesia",
        "trip_duration_days": 7,
        "total_budget_usd": 3500,
        "group_type": "solo",
        "group_size": 1,
        "personality_type": "Adventure Seeker",
        "pace_preference": "moderate",
        "luxury_preference": "mid_range",
        "preferred_activities": ["hiking", "snorkeling", "local food"],
        "travel_constraints": ["vegetarian only"],
        "itinerary": [
            {"day": 1, "location": "Denpasar", "activities": ["Hotel check-in"], "estimated_spend": 150},
            {"day": 2, "location": "Ubud", "activities": ["Rice terrace walk"], "estimated_spend": 80},
            {"day": 3, "location": "Kintamani", "activities": ["Mount Batur trek"], "estimated_spend": 120},
        ],
        "activities": [
            {"name": "Mount Batur Sunrise Trek", "day": 3, "duration_hours": 5, "estimated_cost": 45},
        ],
        "weather_conditions": [{"condition": "rainy", "affected_days": [4]}],
        "disruptions": [],
    }


@pytest.fixture
def disruption_payload(intelligence_payload):
    payload = dict(intelligence_payload)
    payload["disruptions"] = [
        {
            "type": "weather",
            "severity": "high",
            "description": "Heavy rain — trekking unsafe",
            "affected_day": 3,
            "affected_activity": "Mount Batur Sunrise Trek",
        }
    ]
    payload["weather_conditions"] = [{"condition": "stormy", "affected_days": [3]}]
    return payload


@pytest.fixture
def summary_payload():
    return {
        "destination": "Bali, Indonesia",
        "trip_duration_days": 7,
        "total_budget_usd": 3500,
        "highlights": ["Mount Batur Sunrise", "Ubud Rice Terraces"],
        "personality_type": "Adventure Seeker",
        "group_type": "solo",
        "trip_health_score": 87.5,
        "budget_risk_score": 42,
    }
