"""
Traveloop Adaptive Intelligence Engine
services/summary_service.py

Generates concise AI-powered trip summaries.
"""

import json
from app.utils.ai_client import ai_client
from app.utils.logger import get_logger
from app.utils.helpers import generate_request_id, utcnow_iso
from app.utils.parsers import extract_list_field, extract_str_field
from app.models.request_models import TripSummaryRequest
from app.models.response_models import TripSummaryResponse
from app.prompts.summary_prompts import SUMMARY_SYSTEM_PROMPT, TRIP_SUMMARY_PROMPT

logger = get_logger(__name__)


class SummaryService:
    """
    Generates concise, executive-level trip summaries.

    Integration Note:
        This is a lightweight endpoint suitable for:
        - Dashboard cards
        - Email notifications
        - Trip overview panels
    """

    async def generate_summary(
        self, request: TripSummaryRequest
    ) -> TripSummaryResponse:
        """
        Generate a trip summary.

        Args:
            request: Validated TripSummaryRequest.

        Returns:
            TripSummaryResponse with headline, summary, highlights, and action items.
        """
        request_id = generate_request_id()
        logger.info(
            "SummaryService: generating trip summary",
            extra={"request_id": request_id, "destination": request.destination},
        )

        trip_data = {
            "destination": request.destination,
            "trip_duration_days": request.trip_duration_days,
            "total_budget_usd": request.total_budget_usd,
            "highlights": request.highlights or [],
            "personality_type": request.personality_type or "Unknown",
            "group_type": request.group_type.value,
            "trip_health_score": request.trip_health_score,
            "budget_risk_score": request.budget_risk_score,
            "special_notes": request.special_notes or "",
        }

        prompt = TRIP_SUMMARY_PROMPT.format(
            trip_data=json.dumps(trip_data, indent=2)
        )

        try:
            raw = await ai_client.generate_structured(
                prompt=prompt,
                system=SUMMARY_SYSTEM_PROMPT,
            )
        except Exception as exc:
            logger.error(f"SummaryService AI call failed: {exc}")
            return self._fallback_summary(request, request_id)

        return TripSummaryResponse(
            headline=extract_str_field(raw, "headline", f"{request.destination} Trip"),
            executive_summary=extract_str_field(raw, "executive_summary", ""),
            key_highlights=extract_list_field(raw, "key_highlights", []),
            key_concerns=extract_list_field(raw, "key_concerns", []),
            recommendations_count=0,
            trip_health_score=request.trip_health_score,
            budget_risk_score=request.budget_risk_score,
            action_items=extract_list_field(raw, "action_items", []),
            request_id=request_id,
            generated_at=utcnow_iso(),
        )

    def _fallback_summary(self, request: TripSummaryRequest, request_id: str) -> TripSummaryResponse:
        """Fallback summary when AI is unavailable."""
        return TripSummaryResponse(
            headline=f"{request.destination} — {request.trip_duration_days}-Day Adventure",
            executive_summary=f"A {request.trip_duration_days}-day trip to {request.destination} with a budget of ${request.total_budget_usd:,.0f}.",
            key_highlights=request.highlights or [],
            key_concerns=["AI summary generation temporarily unavailable."],
            recommendations_count=0,
            trip_health_score=request.trip_health_score,
            budget_risk_score=request.budget_risk_score,
            action_items=["Review your itinerary manually.", "Check local travel advisories."],
            request_id=request_id,
            generated_at=utcnow_iso(),
        )


summary_service = SummaryService()
