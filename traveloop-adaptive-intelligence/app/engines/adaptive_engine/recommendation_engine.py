"""
Traveloop Adaptive Intelligence Engine
engines/adaptive_engine/recommendation_engine.py

Generates personalized activity and destination recommendations
based on traveler personality, preferences, and trip context.
"""

import json
from typing import Any, Dict, List

from app.utils.ai_client import ai_client
from app.utils.parsers import extract_list_field, safe_parse_json
from app.utils.logger import get_logger
from app.utils.helpers import confidence_label
from app.prompts.recommendation_prompts import (
    RECOMMENDATION_SYSTEM_PROMPT,
    RECOMMENDATION_USER_PROMPT,
)
from app.models.response_models import RecommendationItem

logger = get_logger(__name__)


class RecommendationEngine:
    """
    Generates AI-powered travel recommendations.

    Integration Note:
        This engine is standalone and can be called independently
        from the orchestration engine or directly from a service.
    """

    async def generate_recommendations(
        self, trip_context: Dict[str, Any]
    ) -> List[RecommendationItem]:
        """
        Analyze trip context and return scored recommendations.

        Args:
            trip_context: Serialized trip request data.

        Returns:
            List of RecommendationItem objects.
        """
        logger.info("RecommendationEngine: generating recommendations")

        prompt = RECOMMENDATION_USER_PROMPT.format(
            trip_context=json.dumps(trip_context, indent=2)
        )

        try:
            raw = await ai_client.generate_structured(
                prompt=prompt,
                system=RECOMMENDATION_SYSTEM_PROMPT,
            )
        except Exception as exc:
            logger.error(f"RecommendationEngine AI call failed: {exc}")
            return self._fallback_recommendations(trip_context)

        raw_items = extract_list_field(raw, "recommendations", default=[])
        return self._parse_recommendations(raw_items)

    def _parse_recommendations(self, raw_items: List[Dict]) -> List[RecommendationItem]:
        """Parse and validate raw AI recommendation items."""
        results = []
        for item in raw_items:
            try:
                confidence = float(item.get("confidence", 0.5))
                confidence = max(0.0, min(1.0, confidence))
                rec = RecommendationItem(
                    activity=item.get("activity", "Unknown Activity"),
                    reason=item.get("reason", ""),
                    confidence=confidence,
                    confidence_label=item.get("confidence_label") or confidence_label(confidence),
                    category=item.get("category"),
                    estimated_cost_usd=item.get("estimated_cost_usd"),
                    best_day=item.get("best_day"),
                    tags=item.get("tags", []),
                )
                results.append(rec)
            except Exception as exc:
                logger.warning(f"Skipping malformed recommendation item: {exc}")
        logger.info(f"RecommendationEngine: parsed {len(results)} recommendations")
        return results

    def _fallback_recommendations(self, trip_context: Dict) -> List[RecommendationItem]:
        """Return minimal fallback when AI call fails."""
        destination = trip_context.get("destination", "your destination")
        return [
            RecommendationItem(
                activity=f"Explore local attractions in {destination}",
                reason="Generic fallback recommendation due to AI service unavailability.",
                confidence=0.5,
                confidence_label="Medium Confidence",
                tags=["general"],
            )
        ]
