"""
Traveloop Adaptive Intelligence Engine
models/response_models.py

Pydantic response models defining the unified output contract.
Frontend integrations should rely on these models as the API contract.
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from app.models.enums import (
    BudgetRiskLevel,
    TravelPersonalityType,
    TripHealthStatus,
)


# ── Shared Sub-models ─────────────────────────────────────────

class RecommendationItem(BaseModel):
    """A single AI-generated recommendation with reasoning."""
    activity: str = Field(..., description="Recommended activity or destination")
    reason: str = Field(..., description="Why this recommendation was made")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score (0–1)")
    confidence_label: Optional[str] = Field(None, description="Human-readable confidence label")
    category: Optional[str] = Field(None, description="Activity category")
    estimated_cost_usd: Optional[float] = Field(None, description="Estimated cost in USD")
    best_day: Optional[int] = Field(None, description="Suggested day for this activity")
    tags: Optional[List[str]] = Field(default_factory=list, description="Descriptive tags")


class BudgetAlert(BaseModel):
    """A single budget warning or alert."""
    day: Optional[int] = Field(None, description="Affected day number")
    alert_type: str = Field(..., description="Type of budget alert")
    message: str = Field(..., description="Human-readable alert message")
    severity: str = Field("medium", description="Alert severity: low | medium | high | critical")
    amount_usd: Optional[float] = Field(None, description="Amount related to this alert")


class BudgetOptimizationSuggestion(BaseModel):
    """A single budget optimization suggestion."""
    category: str = Field(..., description="Budget category affected")
    suggestion: str = Field(..., description="Actionable optimization suggestion")
    potential_saving_usd: Optional[float] = Field(None, description="Estimated savings in USD")
    confidence: Optional[float] = Field(None, ge=0.0, le=1.0)


class BudgetAnalysis(BaseModel):
    """Full budget intelligence analysis output."""
    risk_score: float = Field(..., ge=0, le=100, description="Overall budget risk score (0–100)")
    risk_level: Optional[str] = Field(None, description="Risk level label")
    estimated_total_spend_usd: Optional[float] = Field(None, description="AI-estimated total spend")
    daily_average_usd: Optional[float] = Field(None, description="Daily average spend")
    alerts: List[BudgetAlert] = Field(default_factory=list, description="Budget alerts")
    optimization_suggestions: List[BudgetOptimizationSuggestion] = Field(
        default_factory=list, description="Budget optimization suggestions"
    )
    summary: Optional[str] = Field(None, description="Human-readable budget summary")


class AdaptationItem(BaseModel):
    """A single itinerary adaptation made by the AI."""
    trigger: str = Field(..., description="What triggered this adaptation")
    original_plan: Optional[str] = Field(None, description="What the original plan was")
    adaptation: str = Field(..., description="What change was made")
    affected_day: Optional[int] = Field(None, description="Day number affected")
    impact: Optional[str] = Field(None, description="Impact of this adaptation")
    confidence: Optional[float] = Field(None, ge=0.0, le=1.0)


class OptimizationResult(BaseModel):
    """A single optimization suggestion from the optimization engine."""
    area: str = Field(..., description="Area being optimized (e.g., 'route', 'timing', 'grouping')")
    suggestion: str = Field(..., description="Specific optimization suggestion")
    benefit: str = Field(..., description="Expected benefit of applying this optimization")
    priority: str = Field("medium", description="Priority: low | medium | high")
    estimated_saving: Optional[str] = Field(None, description="Estimated savings (time/money/effort)")


class TravelInsight(BaseModel):
    """A contextual travel intelligence insight."""
    category: str = Field(..., description="Insight category (e.g., 'cultural', 'safety', 'logistics')")
    insight: str = Field(..., description="The insight text")
    relevance: str = Field("general", description="Why this insight is relevant to this trip")
    actionable: bool = Field(True, description="Whether the traveler can act on this insight")


class ReasoningEntry(BaseModel):
    """A single entry in the reasoning summary explaining an AI decision."""
    decision: str = Field(..., description="The AI decision being explained")
    reasoning: str = Field(..., description="Detailed explanation of the reasoning")
    influenced_by: Optional[List[str]] = Field(
        default_factory=list, description="Factors that influenced this decision"
    )


# ── Primary Responses ─────────────────────────────────────────

class PersonalityAnalysisResponse(BaseModel):
    """
    Response from POST /api/v1/personality/analyze
    """
    personality_type: str = Field(..., description="Identified travel personality type")
    description: str = Field(..., description="Narrative description of this personality")
    travel_tags: List[str] = Field(default_factory=list, description="Descriptive travel style tags")
    preference_weights: Dict[str, float] = Field(
        default_factory=dict,
        description="Weight map of preference dimensions (0–1)",
    )
    recommended_trip_styles: List[str] = Field(
        default_factory=list, description="Recommended trip styles matching this personality"
    )
    ideal_destinations: Optional[List[str]] = Field(
        default_factory=list, description="AI-suggested ideal destinations"
    )
    avoid_patterns: Optional[List[str]] = Field(
        default_factory=list, description="Travel patterns this personality should avoid"
    )
    request_id: Optional[str] = Field(None, description="Unique request ID for tracing")
    generated_at: Optional[str] = Field(None, description="ISO 8601 timestamp of generation")

    model_config = {
        "json_schema_extra": {
            "example": {
                "personality_type": "Adventure Seeker",
                "description": "You thrive on adrenaline and authentic experiences. You prefer less-traveled paths and physical challenges over luxury and comfort.",
                "travel_tags": ["adventure", "outdoors", "off-beat", "active"],
                "preference_weights": {"adventure": 0.92, "culture": 0.65, "luxury": 0.21, "food": 0.70, "nature": 0.88},
                "recommended_trip_styles": ["Backpacking", "Adventure Tours", "Trekking Expeditions"],
                "ideal_destinations": ["Nepal", "Patagonia", "New Zealand"],
                "avoid_patterns": ["Resort-only stays", "Cruise packages"],
            }
        }
    }


class TripIntelligenceResponse(BaseModel):
    """
    Unified response from POST /api/v1/intelligence/analyze-trip

    This is the master output of the Adaptive Travel Intelligence Engine.
    All sub-engines contribute to this single structured response.
    """
    # ── Top-level scores ──────────────────────────────────────
    trip_health_score: float = Field(..., ge=0, le=100, description="Overall trip health score (0–100)")
    trip_health_status: Optional[str] = Field(None, description="Human-readable health status label")

    # ── Engine outputs ────────────────────────────────────────
    recommendations: List[RecommendationItem] = Field(
        default_factory=list, description="AI-generated activity and destination recommendations"
    )
    budget_analysis: BudgetAnalysis = Field(..., description="Full budget intelligence analysis")
    adaptations: List[AdaptationItem] = Field(
        default_factory=list, description="Itinerary adaptations triggered by conditions"
    )
    optimization_results: List[OptimizationResult] = Field(
        default_factory=list, description="Route and schedule optimization suggestions"
    )
    travel_insights: List[TravelInsight] = Field(
        default_factory=list, description="Contextual travel intelligence insights"
    )
    reasoning_summary: List[ReasoningEntry] = Field(
        default_factory=list, description="Explanations of key AI decisions"
    )

    # ── Metadata ──────────────────────────────────────────────
    destination: Optional[str] = Field(None, description="Primary destination analyzed")
    trip_duration_days: Optional[int] = Field(None, description="Trip duration in days")
    ai_provider_used: Optional[str] = Field(None, description="AI provider that generated this response")
    request_id: Optional[str] = Field(None, description="Unique request ID for tracing")
    generated_at: Optional[str] = Field(None, description="ISO 8601 timestamp of generation")
    processing_time_ms: Optional[float] = Field(None, description="Total processing time in milliseconds")

    model_config = {
        "json_schema_extra": {
            "example": {
                "trip_health_score": 87,
                "trip_health_status": "Excellent",
                "recommendations": [
                    {"activity": "Sunrise Trek", "reason": "Matches your adventurous personality", "confidence": 0.91, "confidence_label": "High Confidence"}
                ],
                "budget_analysis": {
                    "risk_score": 42,
                    "risk_level": "Moderate Risk",
                    "alerts": [{"day": 4, "alert_type": "accommodation_surge", "message": "Hotel surge pricing detected on Day 4", "severity": "medium"}],
                    "optimization_suggestions": [{"category": "accommodation", "suggestion": "Move to northern district to save 30%", "potential_saving_usd": 120}]
                },
                "adaptations": [{"trigger": "Heavy rain on Day 4", "adaptation": "Moved trekking activity to Day 3", "affected_day": 4}],
                "optimization_results": [{"area": "route", "suggestion": "Visit Ubud before Seminyak to reduce backtracking", "benefit": "Saves 2 hours of travel time", "priority": "high"}],
                "travel_insights": [{"category": "cultural", "insight": "Bali observes Galungan festival in late July — expect vibrant decorations.", "relevance": "Your trip overlaps this period.", "actionable": True}],
                "reasoning_summary": [{"decision": "Recommended Sunrise Trek", "reasoning": "Your adventure seeker profile and morning preference strongly match this activity.", "influenced_by": ["personality_type", "pace_preference"]}],
            }
        }
    }


class TripSummaryResponse(BaseModel):
    """
    Response from POST /api/v1/summary/generate
    """
    headline: str = Field(..., description="One-line trip headline")
    executive_summary: str = Field(..., description="2–3 sentence executive summary of the trip")
    key_highlights: List[str] = Field(default_factory=list, description="Top highlights of the trip")
    key_concerns: List[str] = Field(default_factory=list, description="Key concerns or issues identified")
    recommendations_count: int = Field(0, description="Number of recommendations generated")
    trip_health_score: Optional[float] = Field(None, ge=0, le=100)
    budget_risk_score: Optional[float] = Field(None, ge=0, le=100)
    action_items: List[str] = Field(default_factory=list, description="Actionable next steps for the traveler")
    request_id: Optional[str] = Field(None)
    generated_at: Optional[str] = Field(None)


class HealthResponse(BaseModel):
    """Response from GET /health"""
    status: str = Field("ok", description="Service health status")
    version: str = Field(..., description="API version")
    ai_provider: str = Field(..., description="Configured AI provider")
    timestamp: str = Field(..., description="Server timestamp")


class ErrorResponse(BaseModel):
    """Standardized error response format."""
    error: str = Field(..., description="Error type / code")
    message: str = Field(..., description="Human-readable error message")
    details: Optional[Any] = Field(None, description="Additional error details")
    request_id: Optional[str] = Field(None)
    timestamp: Optional[str] = Field(None)
