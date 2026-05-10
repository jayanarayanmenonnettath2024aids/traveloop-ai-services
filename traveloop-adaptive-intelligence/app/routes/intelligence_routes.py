"""
Traveloop Adaptive Intelligence Engine
routes/intelligence_routes.py

Primary intelligence endpoint: POST /api/v1/intelligence/analyze-trip
This is the main entry point for the Adaptive Travel Intelligence Engine.
"""

from fastapi import APIRouter, HTTPException, status
from app.models.request_models import TripIntelligenceRequest
from app.models.response_models import TripIntelligenceResponse, ErrorResponse
from app.services.intelligence_service import intelligence_service
from app.utils.logger import get_logger
from app.constants.constants import TAG_INTELLIGENCE

logger = get_logger(__name__)

router = APIRouter(prefix="/intelligence", tags=[TAG_INTELLIGENCE])


@router.post(
    "/analyze-trip",
    response_model=TripIntelligenceResponse,
    status_code=status.HTTP_200_OK,
    summary="Analyze Trip with Full AI Intelligence",
    description="""
The **primary endpoint** of the Traveloop Adaptive Intelligence Engine.

Accepts comprehensive trip data and returns a unified AI analysis including:
- 🎯 Personalized recommendations with confidence scores
- 💰 Budget risk analysis and optimization suggestions
- 🔄 Dynamic itinerary adaptations for disruptions/weather
- 🗺️ Route and schedule optimization results
- 💡 Contextual travel insights
- 🧠 Human-readable AI reasoning summaries
- ❤️ Overall trip health score (0–100)

**Processing Pipeline**: All analysis engines run in parallel for minimum latency.
    """,
    responses={
        200: {"description": "Successful trip intelligence analysis"},
        422: {"description": "Validation error in request body"},
        500: {"description": "AI engine internal error", "model": ErrorResponse},
        503: {"description": "AI provider unavailable"},
    },
)
async def analyze_trip(request: TripIntelligenceRequest) -> TripIntelligenceResponse:
    """
    Run full adaptive intelligence analysis on a trip.

    This endpoint orchestrates all internal AI engines and returns
    a single, unified structured response.
    """
    logger.info(
        "POST /intelligence/analyze-trip",
        extra={"destination": request.destination, "duration": request.trip_duration_days},
    )
    try:
        return await intelligence_service.analyze_trip(request)
    except ValueError as exc:
        logger.error(f"Validation error in analyze-trip: {exc}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )
    except Exception as exc:
        logger.error(f"Unexpected error in analyze-trip: {exc}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "INTELLIGENCE_ENGINE_ERROR",
                "message": "An unexpected error occurred during trip analysis. Please try again.",
            },
        )
