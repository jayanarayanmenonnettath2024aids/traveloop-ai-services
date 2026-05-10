"""
Traveloop Adaptive Intelligence Engine
models/enums.py

Shared enum types used across request/response models.
"""

from enum import Enum


class AIProvider(str, Enum):
    OPENAI = "openai"
    GEMINI = "gemini"


class TravelPersonalityType(str, Enum):
    BACKPACK_EXPLORER = "Backpack Explorer"
    LUXURY_ESCAPIST = "Luxury Escapist"
    CULTURE_HUNTER = "Culture Hunter"
    FOOD_TRAILBLAZER = "Food Trailblazer"
    WEEKEND_HUSTLER = "Weekend Hustler"
    NATURE_NOMAD = "Nature Nomad"
    ADVENTURE_SEEKER = "Adventure Seeker"
    SLOW_TRAVELER = "Slow Traveler"


class PacePreference(str, Enum):
    RELAXED = "relaxed"
    MODERATE = "moderate"
    FAST = "fast"
    INTENSE = "intense"


class GroupType(str, Enum):
    SOLO = "solo"
    COUPLE = "couple"
    FAMILY = "family"
    FRIENDS = "friends"
    CORPORATE = "corporate"


class LuxuryScale(str, Enum):
    BUDGET = "budget"
    MID_RANGE = "mid_range"
    LUXURY = "luxury"
    ULTRA_LUXURY = "ultra_luxury"


class WeatherCondition(str, Enum):
    SUNNY = "sunny"
    CLOUDY = "cloudy"
    RAINY = "rainy"
    STORMY = "stormy"
    SNOWY = "snowy"
    EXTREME = "extreme"
    UNKNOWN = "unknown"


class DisruptionSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class DisruptionType(str, Enum):
    WEATHER = "weather"
    FLIGHT_DELAY = "flight_delay"
    CANCELLATION = "cancellation"
    OVERBOOKING = "overbooking"
    STRIKE = "strike"
    MEDICAL = "medical"
    OTHER = "other"


class TripHealthStatus(str, Enum):
    EXCELLENT = "Excellent"
    GOOD = "Good"
    FAIR = "Fair"
    NEEDS_ATTENTION = "Needs Attention"


class BudgetRiskLevel(str, Enum):
    LOW = "Low Risk"
    MODERATE = "Moderate Risk"
    HIGH = "High Risk"
    CRITICAL = "Critical Risk"
