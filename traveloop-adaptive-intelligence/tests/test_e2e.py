"""
Traveloop Adaptive Intelligence Engine
tests/test_e2e.py

End-to-end tests for all three API endpoints.
AI client is mocked via conftest.py — no real API key required.

Run with:
    pytest tests/test_e2e.py -v
"""

import pytest


class TestPersonalityEndpoint:
    """E2E tests for POST /api/v1/personality/analyze"""

    def test_personality_analyze_success(self, client, personality_payload):
        """Full happy-path test."""
        response = client.post("/api/v1/personality/analyze", json=personality_payload)
        assert response.status_code == 200

    def test_personality_response_has_type(self, client, personality_payload):
        data = client.post("/api/v1/personality/analyze", json=personality_payload).json()
        assert "personality_type" in data
        assert isinstance(data["personality_type"], str)
        assert len(data["personality_type"]) > 0

    def test_personality_response_has_description(self, client, personality_payload):
        data = client.post("/api/v1/personality/analyze", json=personality_payload).json()
        assert "description" in data
        assert len(data["description"]) > 0

    def test_personality_response_has_travel_tags(self, client, personality_payload):
        data = client.post("/api/v1/personality/analyze", json=personality_payload).json()
        assert "travel_tags" in data
        assert isinstance(data["travel_tags"], list)

    def test_personality_response_has_preference_weights(self, client, personality_payload):
        data = client.post("/api/v1/personality/analyze", json=personality_payload).json()
        assert "preference_weights" in data
        weights = data["preference_weights"]
        assert isinstance(weights, dict)
        # All weights should be between 0 and 1
        for key, val in weights.items():
            assert 0.0 <= val <= 1.0, f"Weight {key}={val} is out of range"

    def test_personality_response_has_request_id(self, client, personality_payload):
        data = client.post("/api/v1/personality/analyze", json=personality_payload).json()
        assert "request_id" in data
        assert data["request_id"] is not None

    def test_personality_response_has_recommended_styles(self, client, personality_payload):
        data = client.post("/api/v1/personality/analyze", json=personality_payload).json()
        assert "recommended_trip_styles" in data
        assert isinstance(data["recommended_trip_styles"], list)

    def test_personality_with_couple_group_type(self, client, personality_payload):
        payload = dict(personality_payload)
        payload["group_type"] = "couple"
        response = client.post("/api/v1/personality/analyze", json=payload)
        assert response.status_code == 200

    def test_personality_with_luxury_preference(self, client, personality_payload):
        payload = dict(personality_payload)
        payload["luxury_preference"] = "luxury"
        payload["budget_range_usd"] = 10000
        response = client.post("/api/v1/personality/analyze", json=payload)
        assert response.status_code == 200

    def test_personality_invalid_pace_returns_422(self, client, personality_payload):
        payload = dict(personality_payload)
        payload["pace_preference"] = "warp_speed"
        response = client.post("/api/v1/personality/analyze", json=payload)
        assert response.status_code == 422

    def test_personality_negative_budget_returns_422(self, client, personality_payload):
        payload = dict(personality_payload)
        payload["budget_range_usd"] = -500
        response = client.post("/api/v1/personality/analyze", json=payload)
        assert response.status_code == 422

    def test_personality_zero_duration_returns_422(self, client, personality_payload):
        payload = dict(personality_payload)
        payload["travel_duration_days"] = 0
        response = client.post("/api/v1/personality/analyze", json=payload)
        assert response.status_code == 422


class TestIntelligenceEndpoint:
    """E2E tests for POST /api/v1/intelligence/analyze-trip"""

    def test_intelligence_analyze_success(self, client, intelligence_payload):
        response = client.post("/api/v1/intelligence/analyze-trip", json=intelligence_payload)
        assert response.status_code == 200

    def test_intelligence_response_has_health_score(self, client, intelligence_payload):
        data = client.post("/api/v1/intelligence/analyze-trip", json=intelligence_payload).json()
        assert "trip_health_score" in data
        score = data["trip_health_score"]
        assert 0.0 <= score <= 100.0

    def test_intelligence_response_has_health_status(self, client, intelligence_payload):
        data = client.post("/api/v1/intelligence/analyze-trip", json=intelligence_payload).json()
        assert "trip_health_status" in data
        assert data["trip_health_status"] in ["Excellent", "Good", "Fair", "Needs Attention"]

    def test_intelligence_response_has_recommendations(self, client, intelligence_payload):
        data = client.post("/api/v1/intelligence/analyze-trip", json=intelligence_payload).json()
        assert "recommendations" in data
        assert isinstance(data["recommendations"], list)

    def test_intelligence_recommendations_have_confidence(self, client, intelligence_payload):
        data = client.post("/api/v1/intelligence/analyze-trip", json=intelligence_payload).json()
        for rec in data["recommendations"]:
            assert "confidence" in rec
            assert 0.0 <= rec["confidence"] <= 1.0

    def test_intelligence_response_has_budget_analysis(self, client, intelligence_payload):
        data = client.post("/api/v1/intelligence/analyze-trip", json=intelligence_payload).json()
        budget = data["budget_analysis"]
        assert "risk_score" in budget
        assert 0.0 <= budget["risk_score"] <= 100.0
        assert "alerts" in budget
        assert "optimization_suggestions" in budget

    def test_intelligence_response_has_adaptations(self, client, intelligence_payload):
        data = client.post("/api/v1/intelligence/analyze-trip", json=intelligence_payload).json()
        assert "adaptations" in data
        assert isinstance(data["adaptations"], list)

    def test_intelligence_response_has_optimization_results(self, client, intelligence_payload):
        data = client.post("/api/v1/intelligence/analyze-trip", json=intelligence_payload).json()
        assert "optimization_results" in data
        assert isinstance(data["optimization_results"], list)

    def test_intelligence_response_has_travel_insights(self, client, intelligence_payload):
        data = client.post("/api/v1/intelligence/analyze-trip", json=intelligence_payload).json()
        assert "travel_insights" in data

    def test_intelligence_response_has_reasoning_summary(self, client, intelligence_payload):
        data = client.post("/api/v1/intelligence/analyze-trip", json=intelligence_payload).json()
        assert "reasoning_summary" in data

    def test_intelligence_response_has_request_id(self, client, intelligence_payload):
        data = client.post("/api/v1/intelligence/analyze-trip", json=intelligence_payload).json()
        assert "request_id" in data
        assert data["request_id"] is not None

    def test_intelligence_response_has_processing_time(self, client, intelligence_payload):
        data = client.post("/api/v1/intelligence/analyze-trip", json=intelligence_payload).json()
        assert "processing_time_ms" in data
        assert data["processing_time_ms"] > 0

    def test_intelligence_response_has_destination(self, client, intelligence_payload):
        data = client.post("/api/v1/intelligence/analyze-trip", json=intelligence_payload).json()
        assert data.get("destination") == "Bali, Indonesia"

    def test_intelligence_with_disruptions_triggers_adaptations(self, client, disruption_payload):
        """When disruptions are provided, adaptation engine should fire."""
        data = client.post("/api/v1/intelligence/analyze-trip", json=disruption_payload).json()
        assert data.get("trip_health_score") is not None
        # Adaptations list should be present (may be empty if all handled)
        assert "adaptations" in data

    def test_intelligence_no_itinerary_still_works(self, client, intelligence_payload):
        payload = dict(intelligence_payload)
        payload["itinerary"] = []
        payload["activities"] = []
        response = client.post("/api/v1/intelligence/analyze-trip", json=payload)
        assert response.status_code == 200

    def test_intelligence_missing_destination_returns_422(self, client, intelligence_payload):
        payload = dict(intelligence_payload)
        del payload["destination"]
        response = client.post("/api/v1/intelligence/analyze-trip", json=payload)
        assert response.status_code == 422

    def test_intelligence_zero_budget_returns_422(self, client, intelligence_payload):
        payload = dict(intelligence_payload)
        payload["total_budget_usd"] = 0
        response = client.post("/api/v1/intelligence/analyze-trip", json=payload)
        assert response.status_code == 422

    def test_intelligence_invalid_group_type_returns_422(self, client, intelligence_payload):
        payload = dict(intelligence_payload)
        payload["group_type"] = "alien_crew"
        response = client.post("/api/v1/intelligence/analyze-trip", json=payload)
        assert response.status_code == 422

    def test_intelligence_budget_risk_is_bounded(self, client, intelligence_payload):
        data = client.post("/api/v1/intelligence/analyze-trip", json=intelligence_payload).json()
        risk = data["budget_analysis"]["risk_score"]
        assert 0 <= risk <= 100


class TestSummaryEndpoint:
    """E2E tests for POST /api/v1/summary/generate"""

    def test_summary_generate_success(self, client, summary_payload):
        response = client.post("/api/v1/summary/generate", json=summary_payload)
        assert response.status_code == 200

    def test_summary_has_headline(self, client, summary_payload):
        data = client.post("/api/v1/summary/generate", json=summary_payload).json()
        assert "headline" in data
        assert len(data["headline"]) > 0

    def test_summary_has_executive_summary(self, client, summary_payload):
        data = client.post("/api/v1/summary/generate", json=summary_payload).json()
        assert "executive_summary" in data
        assert len(data["executive_summary"]) > 0

    def test_summary_has_key_highlights(self, client, summary_payload):
        data = client.post("/api/v1/summary/generate", json=summary_payload).json()
        assert "key_highlights" in data
        assert isinstance(data["key_highlights"], list)

    def test_summary_has_action_items(self, client, summary_payload):
        data = client.post("/api/v1/summary/generate", json=summary_payload).json()
        assert "action_items" in data
        assert isinstance(data["action_items"], list)

    def test_summary_reflects_trip_health_score(self, client, summary_payload):
        data = client.post("/api/v1/summary/generate", json=summary_payload).json()
        if data.get("trip_health_score") is not None:
            assert data["trip_health_score"] == summary_payload["trip_health_score"]

    def test_summary_reflects_budget_risk_score(self, client, summary_payload):
        data = client.post("/api/v1/summary/generate", json=summary_payload).json()
        if data.get("budget_risk_score") is not None:
            assert data["budget_risk_score"] == summary_payload["budget_risk_score"]

    def test_summary_has_request_id(self, client, summary_payload):
        data = client.post("/api/v1/summary/generate", json=summary_payload).json()
        assert "request_id" in data

    def test_summary_minimal_payload(self, client):
        """Summary should work with just the required fields."""
        minimal = {
            "destination": "Tokyo, Japan",
            "trip_duration_days": 5,
            "total_budget_usd": 2000,
            "group_type": "couple",
        }
        response = client.post("/api/v1/summary/generate", json=minimal)
        assert response.status_code == 200

    def test_summary_missing_destination_returns_422(self, client, summary_payload):
        payload = dict(summary_payload)
        del payload["destination"]
        response = client.post("/api/v1/summary/generate", json=payload)
        assert response.status_code == 422


class TestCrossEndpointWorkflow:
    """
    Integration test: full Traveloop workflow
    personality → intelligence → summary
    """

    def test_full_workflow(self, client, personality_payload, intelligence_payload, summary_payload):
        """Full end-to-end workflow across all three endpoints."""
        # Step 1: Get personality
        p_resp = client.post("/api/v1/personality/analyze", json=personality_payload)
        assert p_resp.status_code == 200
        personality = p_resp.json()
        assert "personality_type" in personality

        # Step 2: Run intelligence with personality type
        intel_payload = dict(intelligence_payload)
        intel_payload["personality_type"] = personality["personality_type"]
        i_resp = client.post("/api/v1/intelligence/analyze-trip", json=intel_payload)
        assert i_resp.status_code == 200
        intelligence = i_resp.json()
        assert "trip_health_score" in intelligence

        # Step 3: Generate summary using scores
        s_payload = dict(summary_payload)
        s_payload["personality_type"] = personality["personality_type"]
        s_payload["trip_health_score"] = intelligence["trip_health_score"]
        s_payload["budget_risk_score"] = intelligence["budget_analysis"]["risk_score"]
        s_resp = client.post("/api/v1/summary/generate", json=s_payload)
        assert s_resp.status_code == 200
        summary = s_resp.json()
        assert "headline" in summary

        # Verify the chain produced consistent data
        assert intelligence["trip_health_score"] >= 0
        assert intelligence["budget_analysis"]["risk_score"] >= 0
