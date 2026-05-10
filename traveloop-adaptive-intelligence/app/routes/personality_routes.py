"""
Traveloop Adaptive Intelligence Engine
routes/personality_routes.py

Travel personality analysis endpoint: POST /api/v1/personality/analyze
"""

from fastapi import APIRouter, HTTPException, status
from app.models.request_models import PersonalityAnalysisRequest
from app.models.response_models import PersonalityAnalysisResponse, ErrorResponse
from app.services.personality_service import personality_service
from app.utils.logger import get_logger
from app.constants.constants import TAG_PERSONALITY

logger = get_logger(__name__)

router = APIRouter(prefix="/personality", tags=[TAG_PERSONALITY])


@router.post(
    "/analyze",
    response_model=PersonalityAnalysisResponse,
    status_code=status.HTTP_200_OK,
    summary="Analyze Travel Personality",
    description="""
Analyzes traveler preferences and classifies them into a **Travel Personality Type**.

Personality types include:
- 🎒 **Backpack Explorer** — Budget-conscious, authentic experiences
- 💎 **Luxury Escapist** — Premium comfort, high-end travel
- 🏛️ **Culture Hunter** — History, art, local traditions
- 🍜 **Food Trailblazer** — Culinary-first travel philosophy
- ⚡ **Weekend Hustler** — Fast-paced, high-efficiency short trips
- 🌿 **Nature Nomad** — Wildlife, outdoors, eco-travel
- 🧗 **Adventure Seeker** — Extreme activities, adrenaline
- 🐢 **Slow Traveler** — Deep immersion, unhurried exploration

The returned **preference_weights** can be fed into the `/intelligence/analyze-trip` endpoint
for more personalized recommendations.
    """,
    responses={
        200: {"description": "Personality analysis successful"},
        422: {"description": "Validation error in request body"},
        500: {"description": "AI engine error", "model": ErrorResponse},
    },
)
async def analyze_personality(
    request: PersonalityAnalysisRequest,
) -> PersonalityAnalysisResponse:
    """Classify traveler personality and return profile with preference weights."""
    logger.info(
        "POST /personality/analyze",
        extra={
            "group_type": request.group_type.value,
            "budget": request.budget_range_usd,
        },
    )
    try:
        return await personality_service.analyze_personality(request)
    except Exception as exc:
        logger.error(f"Personality analysis failed: {exc}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "PERSONALITY_ENGINE_ERROR",
                "message": "Personality analysis failed. Please try again.",
            },
        )
