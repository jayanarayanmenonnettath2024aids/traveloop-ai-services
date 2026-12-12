"""
Traveloop Adaptive Intelligence Engine
models/request_models.py

Pydantic request models with full validation and examples.
All routes accept these typed models.
"""

from typing import Dict, List, Optional
from pydantic import BaseModel, Field, field_validator
from app.models.enums import (
    DisruptionSeverity,
    DisruptionType,
    GroupType,
    LuxuryScale,
    PacePreference,
    WeatherCondition,
)
from app.models.response_models import (
    RecommendationItem,
    BudgetAnalysis,
    AdaptationItem,
    OptimizationResult,
    TravelInsight,
    ReasoningEntry,
)


# ── Shared Sub-models ─────────────────────────────────────────

class ActivityItem(BaseModel):
    """A single planned activity in an itinerary."""
    name: str = Field(..., description="Activity name", json_schema_extra={"example": "Sunrise Trek"})
    day: int = Field(..., ge=1, description="Day number in the trip")
    duration_hours: Optional[float] = Field(None, ge=0.5, le=24.0, description="Duration in hours")
    estimated_cost: Optional[float] = Field(None, ge=0, description="Estimated cost in USD")
    location: Optional[str] = Field(None, description="City or venue")
    category: Optional[str] = Field(None, description="Activity category, e.g. 'outdoor', 'cultural'")
    is_bookable: Optional[bool] = Field(False, description="Whether advance booking is required")


class DayItinerary(BaseModel):
    """A single day in the trip itinerary."""
    day: int = Field(..., ge=1, description="Day number")
    location: str = Field(..., description="City or region for this day")
    activities: List[str] = Field(default_factory=list, description="List of activity names")
    estimated_spend: Optional[float] = Field(None, ge=0, description="Estimated spend for this day")
    notes: Optional[str] = Field(None, description="Additional notes")


class WeatherInfo(BaseModel):
    """Weather conditions during the trip."""
    condition: WeatherCondition = Field(WeatherCondition.UNKNOWN, description="Overall weather condition")
    temperature_celsius: Optional[float] = Field(None, description="Average temperature")
    description: Optional[str] = Field(None, description="Additional weather description")
    affected_days: Optional[List[int]] = Field(default_factory=list, description="Day numbers affected by weather")


class DisruptionEvent(BaseModel):
    """A disruption or unexpected event affecting the trip."""
    type: DisruptionType = Field(..., description="Type of disruption")
    severity: DisruptionSeverity = Field(DisruptionSeverity.MEDIUM, description="Disruption severity")
    description: str = Field(..., description="Human-readable description of the disruption")
    affected_day: Optional[int] = Field(None, description="Day number affected")
    affected_activity: Optional[str] = Field(None, description="Specific activity affected")


class BudgetBreakdown(BaseModel):
    """Detailed budget breakdown for the trip."""
    accommodation: Optional[float] = Field(None, ge=0, description="Accommodation budget")
    transport: Optional[float] = Field(None, ge=0, description="Transport budget")
    food: Optional[float] = Field(None, ge=0, description="Food and dining budget")
    activities: Optional[float] = Field(None, ge=0, description="Activities and experiences budget")
    shopping: Optional[float] = Field(None, ge=0, description="Shopping budget")
    emergency: Optional[float] = Field(None, ge=0, description="Emergency buffer")


# ── Personality Analysis Request ──────────────────────────────

class PersonalityAnalysisRequest(BaseModel):
    """
    Input for the travel personality analysis engine.
    POST /api/v1/personality/analyze
    """
    budget_range_usd: float = Field(..., gt=0, description="Total budget in USD", json_schema_extra={"example": 3000.0})
    preferred_activities: List[str] = Field(
        ...,
        min_length=1,
        description="List of preferred activity types",
        json_schema_extra={"example": ["hiking", "local food", "photography"]},
    )
    pace_preference: PacePreference = Field(
        PacePreference.MODERATE,
        description="Preferred travel pace",
        json_schema_extra={"example": "moderate"},
    )
    luxury_preference: LuxuryScale = Field(
        LuxuryScale.MID_RANGE,
        description="Luxury level preference",
        json_schema_extra={"example": "mid_range"},
    )
    group_type: GroupType = Field(GroupType.SOLO, description="Travel group type", json_schema_extra={"example": "solo"})
    food_interest: Optional[str] = Field(
        None,
        description="Food interest level or preferences",
        json_schema_extra={"example": "high — loves street food and local cuisine"},
    )
    travel_duration_days: int = Field(..., ge=1, le=365, description="Preferred trip duration in days", json_schema_extra={"example": 7})
    additional_notes: Optional[str] = Field(None, description="Any additional traveler notes")


# ── Trip Intelligence Analysis Request ────────────────────────

class TripIntelligenceRequest(BaseModel):
    """
    The primary request for the unified Adaptive Travel Intelligence Engine.
    POST /api/v1/intelligence/analyze-trip

    Accepts full trip context and returns comprehensive AI analysis.
    """
    # -- Traveler Context --
    traveler_name: Optional[str] = Field(None, description="Optional traveler name for personalization")
    personality_type: Optional[str] = Field(None, description="Pre-computed personality type if available")
    group_type: GroupType = Field(GroupType.SOLO, description="Travel group type")
    group_size: Optional[int] = Field(1, ge=1, le=100, description="Number of travelers")

    # -- Trip Basics --
    destination: str = Field(..., description="Primary destination or trip title", json_schema_extra={"example": "Bali, Indonesia"})
    trip_duration_days: int = Field(..., ge=1, le=365, description="Total trip duration in days", json_schema_extra={"example": 7})
    start_date: Optional[str] = Field(None, description="Trip start date (YYYY-MM-DD)", json_schema_extra={"example": "2025-08-01"})

    # -- Budget --
    total_budget_usd: float = Field(..., gt=0, description="Total trip budget in USD", json_schema_extra={"example": 3500.0})
    budget_breakdown: Optional[BudgetBreakdown] = Field(None, description="Optional detailed budget breakdown")

    # -- Itinerary --
    itinerary: List[DayItinerary] = Field(
        default_factory=list,
        description="Day-by-day itinerary",
    )
    activities: List[ActivityItem] = Field(
        default_factory=list,
        description="Detailed activity list",
    )

    # -- Preferences --
    preferred_activities: Optional[List[str]] = Field(
        default_factory=list,
        description="Traveler's activity preferences",
        json_schema_extra={"example": ["hiking", "snorkeling", "local food", "temple visits"]},
    )
    travel_constraints: Optional[List[str]] = Field(
        default_factory=list,
        description="Any travel constraints or restrictions",
        json_schema_extra={"example": ["vegetarian only", "no extreme sports"]},
    )
    pace_preference: PacePreference = Field(PacePreference.MODERATE, description="Preferred travel pace")
    luxury_preference: LuxuryScale = Field(LuxuryScale.MID_RANGE, description="Luxury level preference")

    # -- Conditions --
    weather_conditions: Optional[List[WeatherInfo]] = Field(
        default_factory=list,
        description="Weather conditions during the trip",
    )
    disruptions: Optional[List[DisruptionEvent]] = Field(
        default_factory=list,
        description="Any disruptions or unexpected events",
    )

    # -- Extra Context --
    special_interests: Optional[List[str]] = Field(
        default_factory=list,
        description="Special interests or requirements",
        json_schema_extra={"example": ["photography", "solo female travel safety"]},
    )
    additional_context: Optional[str] = Field(
        None,
        description="Any additional context for the AI engine",
    )

    # -- Existing Results (for partial retries) --
    existing_recommendations: Optional[List[RecommendationItem]] = Field(None, description="Previously computed recommendations")
    existing_budget_analysis: Optional[BudgetAnalysis] = Field(None, description="Previously computed budget analysis")
    existing_adaptations: Optional[List[AdaptationItem]] = Field(None, description="Previously computed adaptations")
    existing_optimization_results: Optional[List[OptimizationResult]] = Field(None, description="Previously computed optimization results")
    existing_travel_insights: Optional[List[TravelInsight]] = Field(None, description="Previously computed travel insights")
    existing_reasoning_summary: Optional[List[ReasoningEntry]] = Field(None, description="Previously computed reasoning summary")

    model_config = {
        "json_schema_extra": {
            "example": {
                "destination": "Bali, Indonesia",
                "trip_duration_days": 7,
                "total_budget_usd": 3500.0,
                "group_type": "solo",
                "group_size": 1,
                "personality_type": "Adventure Seeker",
                "pace_preference": "moderate",
                "luxury_preference": "mid_range",
                "preferred_activities": ["hiking", "snorkeling", "local food"],
                "travel_constraints": ["vegetarian only"],
                "itinerary": [
                    {"day": 1, "location": "Denpasar", "activities": ["Airport arrival", "Hotel check-in"], "estimated_spend": 150},
                    {"day": 2, "location": "Ubud", "activities": ["Rice terrace walk", "Monkey forest"], "estimated_spend": 80},
                ],
                "activities": [
                    {"name": "Mount Batur Sunrise Trek", "day": 3, "duration_hours": 5, "estimated_cost": 45, "location": "Kintamani"},
                ],
                "weather_conditions": [{"condition": "rainy", "affected_days": [4, 5]}],
                "disruptions": [],
            }
        }
    }


# ── Trip Summary Request ───────────────────────────────────────

class TripSummaryRequest(BaseModel):
    """
    Request for generating a concise trip summary.
    POST /api/v1/summary/generate
    """
    destination: str = Field(..., description="Trip destination", json_schema_extra={"example": "Bali, Indonesia"})
    trip_duration_days: int = Field(..., ge=1, description="Trip duration in days", json_schema_extra={"example": 7})
    total_budget_usd: float = Field(..., gt=0, description="Total budget in USD", json_schema_extra={"example": 3500.0})
    highlights: Optional[List[str]] = Field(
        default_factory=list,
        description="Key trip highlights",
        json_schema_extra={"example": ["Mount Batur Sunrise Trek", "Seminyak Beach", "Ubud Rice Terraces"]},
    )
    personality_type: Optional[str] = Field(None, description="Traveler personality type")
    group_type: GroupType = Field(GroupType.SOLO, description="Group type")
    trip_health_score: Optional[float] = Field(None, ge=0, le=100, description="Pre-computed trip health score")
    budget_risk_score: Optional[float] = Field(None, ge=0, le=100, description="Pre-computed budget risk score")
    special_notes: Optional[str] = Field(None, description="Additional notes for summary generation")
