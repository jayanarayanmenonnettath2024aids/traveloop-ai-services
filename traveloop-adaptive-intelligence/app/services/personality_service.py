"""
Traveloop Adaptive Intelligence Engine
services/personality_service.py

Handles travel personality analysis.
Calls AI to classify traveler personality and produce weighted profiles.
"""

import json
from app.utils.ai_client import ai_client
from app.utils.logger import get_logger
from app.utils.helpers import generate_request_id, utcnow_iso
from app.utils.parsers import extract_list_field, extract_str_field
from app.models.request_models import PersonalityAnalysisRequest
from app.models.response_models import PersonalityAnalysisResponse
from app.prompts.summary_prompts import PERSONALITY_ANALYSIS_PROMPT

logger = get_logger(__name__)

_PERSONALITY_SYSTEM = """You are a travel personality classification AI for Traveloop.
Analyze traveler preferences and classify them into a precise personality type.
Always return valid JSON — no additional text, no markdown, no comments."""


class PersonalityService:
    """
    Classifies traveler personality based on preferences and travel style.

    Integration Note:
        Results from this service can be passed to the intelligence endpoint
        as the personality_type field to improve recommendation quality.
    """

    async def analyze_personality(
        self, request: PersonalityAnalysisRequest
    ) -> PersonalityAnalysisResponse:
        """
        Classify a traveler's personality type.

        Args:
            request: Validated PersonalityAnalysisRequest.

        Returns:
            PersonalityAnalysisResponse with type, description, and weights.
        """
        request_id = generate_request_id()
        logger.info(
            "PersonalityService: analyzing personality",
            extra={
                "request_id": request_id,
                "group_type": request.group_type.value,
                "pace": request.pace_preference.value,
            },
        )

        prompt = PERSONALITY_ANALYSIS_PROMPT.format(
            budget_range_usd=request.budget_range_usd,
            preferred_activities=", ".join(request.preferred_activities),
            pace_preference=request.pace_preference.value,
            luxury_preference=request.luxury_preference.value,
            group_type=request.group_type.value,
            food_interest=request.food_interest or "not specified",
            travel_duration_days=request.travel_duration_days,
            additional_notes=request.additional_notes or "none",
        )

        try:
            raw = await ai_client.generate_structured(
                prompt=prompt,
                system=_PERSONALITY_SYSTEM,
            )
        except Exception as exc:
            logger.error(f"PersonalityService AI call failed: {exc}")
            return self._fallback_personality(request_id)

        return PersonalityAnalysisResponse(
            personality_type=extract_str_field(raw, "personality_type", "Backpack Explorer"),
            description=extract_str_field(raw, "description", ""),
            travel_tags=extract_list_field(raw, "travel_tags", []),
            preference_weights=raw.get("preference_weights", {}),
            recommended_trip_styles=extract_list_field(raw, "recommended_trip_styles", []),
            ideal_destinations=extract_list_field(raw, "ideal_destinations", []),
            avoid_patterns=extract_list_field(raw, "avoid_patterns", []),
            request_id=request_id,
            generated_at=utcnow_iso(),
        )

    def _fallback_personality(self, request_id: str) -> PersonalityAnalysisResponse:
        """Return a safe fallback when AI call fails."""
        return PersonalityAnalysisResponse(
            personality_type="Backpack Explorer",
            description="Unable to determine precise personality. Default profile applied.",
            travel_tags=["flexible", "adventurous"],
            preference_weights={"adventure": 0.7, "culture": 0.6, "luxury": 0.3},
            recommended_trip_styles=["Backpacking", "Budget Travel"],
            request_id=request_id,
            generated_at=utcnow_iso(),
        )


personality_service = PersonalityService()
