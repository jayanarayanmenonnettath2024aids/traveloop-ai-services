"""
Traveloop Adaptive Intelligence Engine
engines/adaptive_engine/budget_engine.py

Analyzes trip budget, detects financial risks, generates alerts
and optimization suggestions.
"""

import json
from typing import Any, Dict, List

from app.utils.ai_client import ai_client
from app.utils.parsers import extract_list_field, extract_float_field, extract_str_field, safe_parse_json
from app.utils.logger import get_logger
from app.utils.helpers import budget_risk_label, clamp
from app.prompts.budget_prompts import BUDGET_SYSTEM_PROMPT, BUDGET_ANALYSIS_PROMPT
from app.models.response_models import BudgetAnalysis, BudgetAlert, BudgetOptimizationSuggestion

logger = get_logger(__name__)


class BudgetEngine:
    """
    Detects budget risks and generates financial optimization recommendations.

    Integration Note:
        Can be called standalone for budget-only analysis,
        or composed inside the orchestration engine.
    """

    async def analyze_budget(self, trip_context: Dict[str, Any]) -> BudgetAnalysis:
        """
        Full budget analysis for a trip.

        Args:
            trip_context: Serialized trip request data.

        Returns:
            BudgetAnalysis object.
        """
        logger.info("BudgetEngine: analyzing budget")

        prompt = BUDGET_ANALYSIS_PROMPT.format(
            budget_context=json.dumps(trip_context, indent=2)
        )

        try:
            raw = await ai_client.generate_structured(
                prompt=prompt,
                system=BUDGET_SYSTEM_PROMPT,
            )
            if not raw:
                logger.error("BudgetEngine: AI returned empty response")
                return self._fallback_budget_analysis(trip_context)
        except Exception as exc:
            logger.error(f"BudgetEngine AI call failed: {exc}")
            return self._fallback_budget_analysis(trip_context)

        return self._parse_budget_analysis(raw, trip_context)

    def _parse_budget_analysis(
        self, raw: Dict, trip_context: Dict
    ) -> BudgetAnalysis:
        """Parse raw AI budget analysis into structured model."""
        risk_score = extract_float_field(raw, "risk_score", default=50.0, min_val=0.0, max_val=100.0)
        risk_level = extract_str_field(raw, "risk_level") or budget_risk_label(risk_score)

        raw_alerts = extract_list_field(raw, "alerts", default=[])
        alerts = []
        for a in raw_alerts:
            try:
                alerts.append(
                    BudgetAlert(
                        day=a.get("day"),
                        alert_type=a.get("alert_type", "general"),
                        message=a.get("message", ""),
                        severity=a.get("severity", "medium"),
                        amount_usd=a.get("amount_usd"),
                    )
                )
            except Exception as exc:
                logger.warning(f"Skipping malformed budget alert: {exc}")

        raw_suggestions = extract_list_field(raw, "optimization_suggestions", default=[])
        suggestions = []
        for s in raw_suggestions:
            try:
                suggestions.append(
                    BudgetOptimizationSuggestion(
                        category=s.get("category", "general"),
                        suggestion=s.get("suggestion", ""),
                        potential_saving_usd=s.get("potential_saving_usd"),
                        confidence=clamp(float(s.get("confidence", 0.7)), 0.0, 1.0),
                    )
                )
            except Exception as exc:
                logger.warning(f"Skipping malformed suggestion: {exc}")

        logger.info(
            f"BudgetEngine: risk_score={risk_score}, alerts={len(alerts)}, suggestions={len(suggestions)}"
        )

        return BudgetAnalysis(
            risk_score=risk_score,
            risk_level=risk_level,
            estimated_total_spend_usd=raw.get("estimated_total_spend_usd"),
            daily_average_usd=raw.get("daily_average_usd"),
            alerts=alerts,
            optimization_suggestions=suggestions,
            summary=raw.get("summary", ""),
        )

    def _fallback_budget_analysis(self, trip_context: Dict) -> BudgetAnalysis:
        """Return safe fallback when AI call fails."""
        budget = trip_context.get("total_budget_usd", 0)
        return BudgetAnalysis(
            risk_score=50.0,
            risk_level="Moderate Risk",
            estimated_total_spend_usd=budget,
            daily_average_usd=budget / max(trip_context.get("trip_duration_days", 1), 1),
            alerts=[
                BudgetAlert(
                    alert_type="service_unavailable",
                    message="Budget analysis is currently unavailable. Review your budget manually.",
                    severity="low",
                )
            ],
            optimization_suggestions=[],
            summary="Budget analysis service temporarily unavailable.",
        )
