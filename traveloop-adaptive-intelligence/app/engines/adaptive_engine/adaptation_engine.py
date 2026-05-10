"""
Traveloop Adaptive Intelligence Engine
engines/adaptive_engine/adaptation_engine.py

Dynamically adapts itineraries in response to disruptions,
weather changes, delays, and cancellations.
"""

import json
from typing import Any, Dict, List

from app.utils.ai_client import ai_client
from app.utils.parsers import extract_list_field
from app.utils.logger import get_logger
from app.utils.helpers import clamp
from app.prompts.adaptation_prompts import (
    ADAPTATION_SYSTEM_PROMPT,
    ADAPTATION_ANALYSIS_PROMPT,
)
from app.models.response_models import AdaptationItem

logger = get_logger(__name__)


class AdaptationEngine:
    """
    Handles real-time itinerary adaptations.

    Integration Note:
        If no disruptions or problematic weather are present
        in the request, this engine returns an empty list gracefully.
    """

    async def generate_adaptations(
        self,
        trip_context: Dict[str, Any],
        disruptions: List[Dict],
        weather_conditions: List[Dict],
    ) -> List[AdaptationItem]:
        """
        Analyze disruptions and weather to generate itinerary adaptations.

        Args:
            trip_context:      Serialized trip request data.
            disruptions:       List of disruption event dicts.
            weather_conditions: List of weather info dicts.

        Returns:
            List of AdaptationItem objects.
        """
        # Skip AI call if no disruptions or adverse weather
        if not disruptions and not self._has_adverse_weather(weather_conditions):
            logger.info("AdaptationEngine: no disruptions detected, skipping AI call")
            return []

        logger.info(
            "AdaptationEngine: generating adaptations",
            extra={
                "disruptions_count": len(disruptions),
                "weather_count": len(weather_conditions),
            },
        )

        prompt = ADAPTATION_ANALYSIS_PROMPT.format(
            trip_context=json.dumps(trip_context, indent=2),
            disruptions=json.dumps(disruptions, indent=2),
            weather_conditions=json.dumps(weather_conditions, indent=2),
        )

        try:
            raw = await ai_client.generate_structured(
                prompt=prompt,
                system=ADAPTATION_SYSTEM_PROMPT,
            )
        except Exception as exc:
            logger.error(f"AdaptationEngine AI call failed: {exc}")
            return self._fallback_adaptations(disruptions)

        return self._parse_adaptations(raw)

    def _has_adverse_weather(self, weather_conditions: List[Dict]) -> bool:
        """Check if any weather condition is adverse."""
        adverse = {"rainy", "stormy", "snowy", "extreme"}
        for w in weather_conditions:
            if isinstance(w, dict) and w.get("condition", "").lower() in adverse:
                return True
        return False

    def _parse_adaptations(self, raw: Dict) -> List[AdaptationItem]:
        """Parse raw AI adaptation response."""
        raw_items = extract_list_field(raw, "adaptations", default=[])
        results = []
        for item in raw_items:
            try:
                confidence = clamp(float(item.get("confidence", 0.75)), 0.0, 1.0)
                results.append(
                    AdaptationItem(
                        trigger=item.get("trigger", "Unknown trigger"),
                        original_plan=item.get("original_plan"),
                        adaptation=item.get("adaptation", ""),
                        affected_day=item.get("affected_day"),
                        impact=item.get("impact"),
                        confidence=confidence,
                    )
                )
            except Exception as exc:
                logger.warning(f"Skipping malformed adaptation item: {exc}")
        logger.info(f"AdaptationEngine: generated {len(results)} adaptations")
        return results

    def _fallback_adaptations(self, disruptions: List[Dict]) -> List[AdaptationItem]:
        """Return minimal fallback adaptations."""
        results = []
        for d in disruptions[:3]:  # Limit fallback to 3 disruptions
            results.append(
                AdaptationItem(
                    trigger=d.get("description", "Unknown disruption"),
                    adaptation="Please review your itinerary and contact local operators for alternatives.",
                    confidence=0.4,
                )
            )
        return results
