"""
Traveloop Adaptive Intelligence Engine
tests/test_smoke.py

Smoke tests — verifies the app starts, all routes are registered,
and the health endpoint responds correctly.
These tests do NOT hit the AI provider.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app


# Use a plain client (no AI mock needed for smoke tests — health doesn't call AI)
smoke_client = TestClient(app)


class TestAppStartup:
    """Verify the FastAPI app starts cleanly."""

    def test_app_exists(self):
        """App object is importable and is a FastAPI instance."""
        from fastapi import FastAPI
        assert isinstance(app, FastAPI)

    def test_app_title(self):
        assert "Traveloop" in app.title

    def test_routes_registered(self):
        """All expected routes are registered."""
        routes = [r.path for r in app.routes]
        assert "/api/v1/personality/analyze" in routes
        assert "/api/v1/intelligence/analyze-trip" in routes
        assert "/api/v1/summary/generate" in routes
        assert "/health" in routes


class TestHealthEndpoint:
    """Smoke test the /health endpoint."""

    def test_health_returns_200(self):
        response = smoke_client.get("/health")
        assert response.status_code == 200

    def test_health_response_structure(self):
        response = smoke_client.get("/health")
        data = response.json()
        assert "status" in data
        assert "version" in data
        assert "ai_provider" in data
        assert "timestamp" in data

    def test_health_status_ok(self):
        response = smoke_client.get("/health")
        assert response.json()["status"] == "ok"

    def test_health_has_version(self):
        response = smoke_client.get("/health")
        assert response.json()["version"] != ""


class TestRootEndpoint:
    """Smoke test the root endpoint."""

    def test_root_returns_200(self):
        response = smoke_client.get("/")
        assert response.status_code == 200

    def test_root_has_docs_link(self):
        response = smoke_client.get("/")
        assert "docs" in response.json()


class TestOpenAPISchema:
    """Verify OpenAPI schema is generated correctly."""

    def test_openapi_schema_accessible(self):
        response = smoke_client.get("/openapi.json")
        assert response.status_code == 200

    def test_openapi_has_all_paths(self):
        response = smoke_client.get("/openapi.json")
        paths = response.json()["paths"]
        assert "/api/v1/personality/analyze" in paths
        assert "/api/v1/intelligence/analyze-trip" in paths
        assert "/api/v1/summary/generate" in paths

    def test_swagger_ui_accessible(self):
        response = smoke_client.get("/docs")
        assert response.status_code == 200


class TestValidationErrors:
    """Verify validation errors return structured 422 responses."""

    def test_empty_personality_body_returns_422(self):
        response = smoke_client.post("/api/v1/personality/analyze", json={})
        assert response.status_code == 422

    def test_empty_intelligence_body_returns_422(self):
        response = smoke_client.post("/api/v1/intelligence/analyze-trip", json={})
        assert response.status_code == 422

    def test_empty_summary_body_returns_422(self):
        response = smoke_client.post("/api/v1/summary/generate", json={})
        assert response.status_code == 422

    def test_validation_error_has_detail_field(self):
        response = smoke_client.post("/api/v1/personality/analyze", json={})
        data = response.json()
        # Our custom handler returns 'error' field, FastAPI default returns 'detail'
        assert "error" in data or "detail" in data


class TestImports:
    """Verify all modules import cleanly."""

    def test_settings_import(self):
        from app.config.settings import settings
        assert settings is not None

    def test_ai_client_import(self):
        from app.utils.ai_client import ai_client
        assert ai_client is not None

    def test_engines_import(self):
        from app.engines.adaptive_engine.orchestration_engine import OrchestrationEngine
        assert OrchestrationEngine is not None

    def test_models_import(self):
        from app.models.request_models import TripIntelligenceRequest
        from app.models.response_models import TripIntelligenceResponse
        assert TripIntelligenceRequest is not None
        assert TripIntelligenceResponse is not None

    def test_prompts_import(self):
        from app.prompts.recommendation_prompts import RECOMMENDATION_SYSTEM_PROMPT
        from app.prompts.budget_prompts import BUDGET_SYSTEM_PROMPT
        assert RECOMMENDATION_SYSTEM_PROMPT != ""
        assert BUDGET_SYSTEM_PROMPT != ""
