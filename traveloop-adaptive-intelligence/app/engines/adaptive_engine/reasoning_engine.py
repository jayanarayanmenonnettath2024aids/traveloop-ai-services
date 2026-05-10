"""
Traveloop Adaptive Intelligence Engine
engines/adaptive_engine/reasoning_engine.py

Generates human-readable reasoning summaries for all AI decisions
and contextual travel insights.
"""

import json
from typing import Any, Dict, List, Optional

from app.utils.ai_client import ai_client
from app.utils.parsers import extract_list_field
from app.utils.logger import get_logger
from app.prompts.reasoning_prompts import (
    REASONING_SYSTEM_PROMPT,
    REASONING_GENERATION_PROMPT,
)
from app.models.response_models import ReasoningEntry, TravelInsight

logger = get_logger(__name__)


class ReasoningEngine:
    """
    Explains AI decisions in plain language and generates travel insights.

    Integration Note:
        Called last in the orchestration pipeline so it has access
        to all other engine outputs to explain.
    """

    async def generate_reasoning(
        self,
        trip_context: Dict[str, Any],
        ai_decisions: List[Dict[str, Any]],
    ) -> tuple[List[ReasoningEntry], List[TravelInsight]]:
        """
        Generate reasoning explanations and travel insights.

        Args:
            trip_context:  Serialized trip request data.
            ai_decisions:  Summary of decisions made by other engines.

        Returns:
            Tuple of (reasoning_summary, travel_insights).
        """
        logger.info("ReasoningEngine: generating reasoning and insights")

        prompt = REASONING_GENERATION_PROMPT.format(
            trip_context=json.dumps(trip_context, indent=2),
            ai_decisions=json.dumps(ai_decisions, indent=2),
        )

        try:
            raw = await ai_client.generate_structured(
                prompt=prompt,
                system=REASONING_SYSTEM_PROMPT,
            )
        except Exception as exc:
            logger.error(f"ReasoningEngine AI call failed: {exc}")
            return [], []

        reasoning = self._parse_reasoning(raw)
        insights = self._parse_insights(raw)
        logger.info(
            f"ReasoningEngine: {len(reasoning)} reasoning entries, {len(insights)} insights"
        )
        return reasoning, insights

    def _parse_reasoning(self, raw: Dict) -> List[ReasoningEntry]:
        """Parse reasoning summary entries."""
        raw_items = extract_list_field(raw, "reasoning_summary", default=[])
        results = []
        for item in raw_items:
            try:
                results.append(
                    ReasoningEntry(
                        decision=item.get("decision", ""),
                        reasoning=item.get("reasoning", ""),
                        influenced_by=item.get("influenced_by", []),
                    )
                )
            except Exception as exc:
                logger.warning(f"Skipping malformed reasoning entry: {exc}")
        return results

    def _parse_insights(self, raw: Dict) -> List[TravelInsight]:
        """Parse travel insights."""
        raw_items = extract_list_field(raw, "travel_insights", default=[])
        results = []
        for item in raw_items:
            try:
                results.append(
                    TravelInsight(
                        category=item.get("category", "general"),
                        insight=item.get("insight", ""),
                        relevance=item.get("relevance", "general"),
                        actionable=item.get("actionable", True),
                    )
                )
            except Exception as exc:
                logger.warning(f"Skipping malformed insight: {exc}")
        return results
