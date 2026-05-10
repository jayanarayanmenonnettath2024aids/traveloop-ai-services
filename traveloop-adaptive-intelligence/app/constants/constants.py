"""
Traveloop Adaptive Intelligence Engine
constants/constants.py

Application-wide constants.  No magic strings elsewhere in the codebase.
"""

# ── API Versioning ────────────────────────────────────────────
API_V1_PREFIX = "/api/v1"

# ── Route Tags ────────────────────────────────────────────────
TAG_PERSONALITY = "Personality Intelligence"
TAG_INTELLIGENCE = "Trip Intelligence"
TAG_SUMMARY = "Trip Summary"
TAG_HEALTH = "Health"

# ── Travel Personality Types ──────────────────────────────────
PERSONALITY_TYPES = [
    "Backpack Explorer",
    "Luxury Escapist",
    "Culture Hunter",
    "Food Trailblazer",
    "Weekend Hustler",
    "Nature Nomad",
    "Adventure Seeker",
    "Slow Traveler",
]

# ── Budget Risk Thresholds ────────────────────────────────────
BUDGET_RISK_LOW = 30       # 0–30   → low risk
BUDGET_RISK_MEDIUM = 60    # 31–60  → moderate risk
BUDGET_RISK_HIGH = 80      # 61–80  → high risk
                           # 81–100 → critical risk

# ── Trip Health Score Thresholds ──────────────────────────────
TRIP_HEALTH_EXCELLENT = 85   # awesome trip
TRIP_HEALTH_GOOD = 65        # minor tweaks suggested
TRIP_HEALTH_FAIR = 45        # notable issues found
                              # <45 → poor — intervention needed

# ── Confidence Score Labels ───────────────────────────────────
CONFIDENCE_HIGH = 0.80
CONFIDENCE_MEDIUM = 0.55
CONFIDENCE_LOW = 0.0

# ── Disruption Severity ───────────────────────────────────────
DISRUPTION_SEVERITY_LOW = "low"
DISRUPTION_SEVERITY_MEDIUM = "medium"
DISRUPTION_SEVERITY_HIGH = "high"
DISRUPTION_SEVERITY_CRITICAL = "critical"

# ── Weather Condition Keys ────────────────────────────────────
WEATHER_SUNNY = "sunny"
WEATHER_CLOUDY = "cloudy"
WEATHER_RAINY = "rainy"
WEATHER_STORMY = "stormy"
WEATHER_SNOWY = "snowy"
WEATHER_EXTREME = "extreme"

# ── Pace Preferences ─────────────────────────────────────────
PACE_RELAXED = "relaxed"
PACE_MODERATE = "moderate"
PACE_FAST = "fast"
PACE_INTENSE = "intense"

# ── Group Types ───────────────────────────────────────────────
GROUP_SOLO = "solo"
GROUP_COUPLE = "couple"
GROUP_FAMILY = "family"
GROUP_FRIENDS = "friends"
GROUP_CORPORATE = "corporate"

# ── AI Provider Keys ─────────────────────────────────────────
AI_PROVIDER_OPENAI = "openai"
AI_PROVIDER_GEMINI = "gemini"
AI_PROVIDER_OPENROUTER = "openrouter"

# ── Misc ──────────────────────────────────────────────────────
DEFAULT_CURRENCY = "USD"
MAX_ACTIVITIES_PER_DAY = 6
MAX_RECOMMENDATIONS = 10
MAX_ADAPTATIONS = 5
MAX_INSIGHTS = 8
