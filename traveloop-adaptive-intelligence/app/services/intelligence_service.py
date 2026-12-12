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

# Simple in-memory cache to avoid redundant AI calls during demo
_analysis_cache = {}

class IntelligenceService:
    """
    Service layer for trip intelligence analysis.
    """

    async def analyze_trip(
        self, request: TripIntelligenceRequest
    ) -> TripIntelligenceResponse:
        """
        Run full adaptive intelligence analysis on a trip.
        """
        # Create a simple cache key based on destination, duration, and budget
        cache_key = f"{request.destination}_{request.trip_duration_days}_{request.total_budget_usd}_{request.personality_type}"
        
        if cache_key in _analysis_cache:
            logger.info("IntelligenceService: Cache hit", extra={"cache_key": cache_key})
            # Return a copy with a new request_id and current timestamp
            cached_res = _analysis_cache[cache_key]
            import copy
            from app.utils.helpers import utcnow_iso, generate_request_id
            new_res = copy.deepcopy(cached_res)
            new_res.request_id = generate_request_id()
            new_res.generated_at = utcnow_iso()
            return new_res

        logger.info(
            "IntelligenceService: starting analysis",
            extra={
                "destination": request.destination,
                "duration_days": request.trip_duration_days,
                "budget_usd": request.total_budget_usd,
            },
        )

        response = await _orchestration_engine.analyze_trip(request)

        # Cache the result if it was successful
        if len(response.recommendations) > 0 or response.trip_health_score > 0:
            _analysis_cache[cache_key] = response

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
