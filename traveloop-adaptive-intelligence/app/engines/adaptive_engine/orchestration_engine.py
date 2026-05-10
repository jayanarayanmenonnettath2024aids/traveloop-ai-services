"""
Traveloop Adaptive Intelligence Engine
engines/adaptive_engine/orchestration_engine.py

THE CENTRAL AI ORCHESTRATOR.
Coordinates all sub-engines and returns a single unified intelligence response.

Architecture:
    Recommendation Engine  ─┐
    Budget Engine          ─┤
    Adaptation Engine      ─┼─► OrchestrationEngine ─► TripIntelligenceResponse
    Optimization Engine    ─┤
    Reasoning Engine       ─┘

Integration Note:
    Only this module needs to be called from the intelligence service.
    All sub-engine coordination happens internally here.
"""

import asyncio
import json
import time
from typing import Any, Dict, Optional

from app.engines.adaptive_engine.recommendation_engine import RecommendationEngine
from app.engines.adaptive_engine.budget_engine import BudgetEngine
from app.engines.adaptive_engine.adaptation_engine import AdaptationEngine
from app.engines.adaptive_engine.optimization_engine import OptimizationEngine
from app.engines.adaptive_engine.reasoning_engine import ReasoningEngine
from app.utils.logger import get_logger, Timer
from app.utils.helpers import (
    generate_request_id,
    utcnow_iso,
    trip_health_label,
    clamp,
)
from app.config.settings import settings
from app.models.response_models import TripIntelligenceResponse, BudgetAnalysis
from app.models.request_models import TripIntelligenceRequest

logger = get_logger(__name__)


class OrchestrationEngine:
    """
    Master orchestrator for all Traveloop AI intelligence engines.

    Runs budget analysis, adaptations, and optimizations in parallel,
    then sequentially generates recommendations and reasoning
    based on the full picture.
    """

    def __init__(self):
        self.recommendation_engine = RecommendationEngine()
        self.budget_engine = BudgetEngine()
        self.adaptation_engine = AdaptationEngine()
        self.optimization_engine = OptimizationEngine()
        self.reasoning_engine = ReasoningEngine()

    async def analyze_trip(
        self, request: TripIntelligenceRequest
    ) -> TripIntelligenceResponse:
        """
        Full trip intelligence analysis.

        Pipeline:
            1. Serialize request into AI-ready context dict
            2. Run budget, adaptation, optimization in PARALLEL (async)
            3. Run recommendation engine with full context
            4. Run reasoning engine with all prior outputs
            5. Compute trip health score
            6. Assemble and return unified response

        Args:
            request: Validated TripIntelligenceRequest from the route.

        Returns:
            TripIntelligenceResponse with all engine outputs.
        """
        request_id = generate_request_id()
        start_time = time.perf_counter()

        logger.info(
            "OrchestrationEngine: starting trip analysis",
            extra={"request_id": request_id, "destination": request.destination},
        )

        # ── Step 1: Build AI context dict ────────────────────
        trip_context = self._build_trip_context(request)

        disruptions = [
            d.model_dump() for d in (request.disruptions or [])
        ]
        weather_conditions = [
            w.model_dump() for w in (request.weather_conditions or [])
        ]

        # ── Step 2: Run parallel engines ─────────────────────
        with Timer("Parallel engine execution", logger):
            budget_task = self.budget_engine.analyze_budget(trip_context)
            adaptation_task = self.adaptation_engine.generate_adaptations(
                trip_context, disruptions, weather_conditions
            )
            optimization_task = self.optimization_engine.optimize_trip(trip_context)

            budget_analysis, adaptations, optimization_results = await asyncio.gather(
                budget_task,
                adaptation_task,
                optimization_task,
                return_exceptions=False,
            )

        # ── Step 3: Recommendation engine (needs budget context) ──
        enriched_context = {
            **trip_context,
            "budget_risk_score": budget_analysis.risk_score,
            "adaptations_count": len(adaptations),
        }
        with Timer("Recommendation engine", logger):
            recommendations = await self.recommendation_engine.generate_recommendations(
                enriched_context
            )

        # ── Step 4: Reasoning engine ─────────────────────────
        ai_decisions = self._summarize_ai_decisions(
            recommendations, budget_analysis, adaptations, optimization_results
        )
        with Timer("Reasoning engine", logger):
            reasoning_summary, travel_insights = (
                await self.reasoning_engine.generate_reasoning(trip_context, ai_decisions)
            )

        # ── Step 5: Compute trip health score ─────────────────
        trip_health_score = self._compute_trip_health_score(
            budget_analysis.risk_score,
            len(adaptations),
            len(recommendations),
            len(optimization_results),
        )

        # ── Step 6: Assemble response ─────────────────────────
        elapsed_ms = (time.perf_counter() - start_time) * 1000

        logger.info(
            "OrchestrationEngine: analysis complete",
            extra={
                "request_id": request_id,
                "trip_health_score": trip_health_score,
                "elapsed_ms": round(elapsed_ms, 2),
            },
        )

        return TripIntelligenceResponse(
            trip_health_score=trip_health_score,
            trip_health_status=trip_health_label(trip_health_score),
            recommendations=recommendations,
            budget_analysis=budget_analysis,
            adaptations=adaptations,
            optimization_results=optimization_results,
            travel_insights=travel_insights,
            reasoning_summary=reasoning_summary,
            destination=request.destination,
            trip_duration_days=request.trip_duration_days,
            ai_provider_used=settings.ai_provider,
            request_id=request_id,
            generated_at=utcnow_iso(),
            processing_time_ms=round(elapsed_ms, 2),
        )

    def _build_trip_context(self, request: TripIntelligenceRequest) -> Dict[str, Any]:
        """Serialize the request into a clean dict for AI prompts."""
        return {
            "destination": request.destination,
            "trip_duration_days": request.trip_duration_days,
            "start_date": request.start_date,
            "total_budget_usd": request.total_budget_usd,
            "group_type": request.group_type.value,
            "group_size": request.group_size,
            "personality_type": request.personality_type,
            "pace_preference": request.pace_preference.value,
            "luxury_preference": request.luxury_preference.value,
            "preferred_activities": request.preferred_activities or [],
            "travel_constraints": request.travel_constraints or [],
            "special_interests": request.special_interests or [],
            "itinerary": [day.model_dump() for day in request.itinerary],
            "activities": [act.model_dump() for act in request.activities],
            "additional_context": request.additional_context or "",
        }

    def _summarize_ai_decisions(
        self,
        recommendations,
        budget_analysis,
        adaptations,
        optimization_results,
    ) -> list:
        """Build a compact summary of engine decisions for the reasoning engine."""
        decisions = []

        if recommendations:
            top_rec = recommendations[0]
            decisions.append({
                "engine": "recommendation",
                "decision": f"Top recommendation: {top_rec.activity}",
                "confidence": top_rec.confidence,
            })

        decisions.append({
            "engine": "budget",
            "decision": f"Budget risk assessed at {budget_analysis.risk_score:.0f}/100",
            "alerts_count": len(budget_analysis.alerts),
        })

        if adaptations:
            decisions.append({
                "engine": "adaptation",
                "decision": f"Applied {len(adaptations)} itinerary adaptation(s)",
                "triggers": [a.trigger for a in adaptations[:3]],
            })

        if optimization_results:
            decisions.append({
                "engine": "optimization",
                "decision": f"Found {len(optimization_results)} optimization opportunity(ies)",
            })

        return decisions

    def _compute_trip_health_score(
        self,
        budget_risk_score: float,
        adaptations_count: int,
        recommendations_count: int,
        optimizations_count: int,
    ) -> float:
        """
        Compute a holistic trip health score (0–100).

        Logic:
            - Start at 100
            - Deduct for budget risk
            - Deduct for each disruption adaptation (capped)
            - Bonus for recommendations and optimizations found
        """
        score = 100.0

        # Budget risk penalty (budget contributes 50% to health)
        score -= budget_risk_score * 0.5

        # Disruption penalty (max 20 points)
        score -= min(adaptations_count * 5, 20)

        # Bonus for smart recommendations (max 5 points)
        score += min(recommendations_count * 0.5, 5)

        # Bonus for optimizations found (max 5 points)
        score += min(optimizations_count * 1.0, 5)

        return round(clamp(score, 0.0, 100.0), 1)
