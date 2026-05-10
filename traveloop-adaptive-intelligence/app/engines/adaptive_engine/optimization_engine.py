"""
Traveloop Adaptive Intelligence Engine
engines/adaptive_engine/optimization_engine.py

Optimizes trip route, schedule, activity grouping,
transport choices, and time efficiency.
"""

import json
from typing import Any, Dict, List

from app.utils.ai_client import ai_client
from app.utils.parsers import extract_list_field
from app.utils.logger import get_logger
from app.prompts.summary_prompts import OPTIMIZATION_PROMPT
from app.models.response_models import OptimizationResult

logger = get_logger(__name__)

_OPTIMIZATION_SYSTEM = """You are a travel route and schedule optimization AI for Traveloop.
Your job is to analyze itineraries and find opportunities to reduce travel time, lower costs,
improve activity grouping, and create more efficient schedules.
Always return valid JSON — no additional text, no markdown, no comments."""


class OptimizationEngine:
    """
    Analyzes and optimizes trip logistics.

    Integration Note:
        Optimization is applied after recommendations and adaptations
        to fine-tune the final itinerary.
    """

    async def optimize_trip(
        self, trip_context: Dict[str, Any]
    ) -> List[OptimizationResult]:
        """
        Generate optimization suggestions for the trip.

        Args:
            trip_context: Serialized trip request data.

        Returns:
            List of OptimizationResult objects.
        """
        itinerary = trip_context.get("itinerary", [])
        if not itinerary:
            logger.info("OptimizationEngine: no itinerary provided, skipping")
            return []

        logger.info("OptimizationEngine: optimizing trip")

        prompt = OPTIMIZATION_PROMPT.format(
            trip_context=json.dumps(trip_context, indent=2)
        )

        try:
            raw = await ai_client.generate_structured(
                prompt=prompt,
                system=_OPTIMIZATION_SYSTEM,
            )
        except Exception as exc:
            logger.error(f"OptimizationEngine AI call failed: {exc}")
            return []

        return self._parse_optimizations(raw)

    def _parse_optimizations(self, raw: Dict) -> List[OptimizationResult]:
        """Parse raw AI optimization response."""
        raw_items = extract_list_field(raw, "optimization_results", default=[])
        results = []
        for item in raw_items:
            try:
                results.append(
                    OptimizationResult(
                        area=item.get("area", "general"),
                        suggestion=item.get("suggestion", ""),
                        benefit=item.get("benefit", ""),
                        priority=item.get("priority", "medium"),
                        estimated_saving=item.get("estimated_saving"),
                    )
                )
            except Exception as exc:
                logger.warning(f"Skipping malformed optimization item: {exc}")
        logger.info(f"OptimizationEngine: generated {len(results)} optimizations")
        return results
