"""
Traveloop Adaptive Intelligence Engine
services/intelligence_service.py

Business logic layer between the intelligence route and orchestration engine.
Services handle validation, data prep, and call the appropriate engines.
"""

from app.engines.adaptive_engine.orchestration_engine import OrchestrationEngine
from app.models.request_models import TripIntelligenceRequest
from app.models.response_models import TripIntelligenceResponse
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Singleton engine instance (no DB, no state — safe to share)
_orchestration_engine = OrchestrationEngine()


class IntelligenceService:
    """
    Service layer for trip intelligence analysis.

    Responsibilities:
        - Accepts validated request models from routes
        - Delegates to OrchestrationEngine
        - Handles any service-level concerns (logging, monitoring)

    Integration Note:
        To integrate into the main Traveloop backend, instantiate this
        service and call analyze_trip() from your route handler.
    """

    async def analyze_trip(
        self, request: TripIntelligenceRequest
    ) -> TripIntelligenceResponse:
        """
        Run full adaptive intelligence analysis on a trip.

        Args:
            request: Validated TripIntelligenceRequest.

        Returns:
            TripIntelligenceResponse with all AI engine outputs.
        """
        logger.info(
            "IntelligenceService: starting analysis",
            extra={
                "destination": request.destination,
                "duration_days": request.trip_duration_days,
                "budget_usd": request.total_budget_usd,
            },
        )

        response = await _orchestration_engine.analyze_trip(request)

        logger.info(
            "IntelligenceService: analysis complete",
            extra={
                "trip_health_score": response.trip_health_score,
                "recommendations_count": len(response.recommendations),
                "request_id": response.request_id,
            },
        )

        return response


# ── Module-level singleton ─────────────────────────────────────
intelligence_service = IntelligenceService()
