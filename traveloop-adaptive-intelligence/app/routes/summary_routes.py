"""
Traveloop Adaptive Intelligence Engine
routes/summary_routes.py

Trip summary endpoint: POST /api/v1/summary/generate
"""

from fastapi import APIRouter, HTTPException, status
from app.models.request_models import TripSummaryRequest
from app.models.response_models import TripSummaryResponse, ErrorResponse
from app.services.summary_service import summary_service
from app.utils.logger import get_logger
from app.constants.constants import TAG_SUMMARY

logger = get_logger(__name__)

router = APIRouter(prefix="/summary", tags=[TAG_SUMMARY])


@router.post(
    "/generate",
    response_model=TripSummaryResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate Trip Summary",
    description="""
Generates a concise, executive-level **trip summary** suitable for:

- 📋 Dashboard overview cards
- 📧 Email confirmation summaries
- 🖥️ Pre-trip briefing panels
- 📱 Mobile notification content

The summary includes a punchy headline, executive summary, key highlights,
concerns, and actionable next steps.

**Tip**: Pass `trip_health_score` and `budget_risk_score` from a previous
`/intelligence/analyze-trip` response to enrich the summary.
    """,
    responses={
        200: {"description": "Summary generated successfully"},
        422: {"description": "Validation error in request body"},
        500: {"description": "AI engine error", "model": ErrorResponse},
    },
)
async def generate_summary(request: TripSummaryRequest) -> TripSummaryResponse:
    """Generate a concise trip summary with highlights and action items."""
    logger.info(
        "POST /summary/generate",
        extra={"destination": request.destination},
    )
    try:
        return await summary_service.generate_summary(request)
    except Exception as exc:
        logger.error(f"Summary generation failed: {exc}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "SUMMARY_ENGINE_ERROR",
                "message": "Trip summary generation failed. Please try again.",
            },
        )
