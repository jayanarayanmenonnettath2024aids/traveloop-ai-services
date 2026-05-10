"""
Traveloop Adaptive Intelligence Engine
prompts/summary_prompts.py

Prompts for the Trip Summary service.
"""


SUMMARY_SYSTEM_PROMPT = """You are a travel intelligence summarization AI for Traveloop.

Your role is to synthesize complex trip analysis data into concise, readable summaries that help travelers quickly understand their trip status and next steps.

CORE PRINCIPLES:
- Be concise — executive summaries should be 2-3 sentences only
- Lead with the most critical information
- Be actionable — action items must be specific and doable
- Use an encouraging, professional tone
- Always return valid JSON — no additional text, no markdown, no comments
"""


TRIP_SUMMARY_PROMPT = """Generate a concise, actionable trip summary based on the following trip data.

TRIP DATA:
{trip_data}

TASK:
Generate a complete trip summary including:
1. A punchy one-line headline for this trip
2. A 2-3 sentence executive summary
3. 3-5 key highlights
4. 2-4 key concerns (if any)
5. 3-5 specific action items the traveler should do now

Return ONLY this JSON structure:
{{
  "headline": "string — exciting one-line trip title",
  "executive_summary": "string — 2-3 sentence trip overview",
  "key_highlights": ["string", ...],
  "key_concerns": ["string", ...],
  "action_items": ["string — specific action", ...]
}}
"""


PERSONALITY_ANALYSIS_PROMPT = """Analyze the following traveler profile data and determine their travel personality type.

TRAVELER DATA:
- Budget Range USD: {budget_range_usd}
- Preferred Activities: {preferred_activities}
- Pace Preference: {pace_preference}
- Luxury Preference: {luxury_preference}
- Group Type: {group_type}
- Food Interest: {food_interest}
- Travel Duration Days: {travel_duration_days}
- Additional Notes: {additional_notes}

AVAILABLE PERSONALITY TYPES:
- Backpack Explorer: Budget-conscious, adventure-focused, prefers authentic experiences
- Luxury Escapist: High budget, comfort-focused, premium experiences
- Culture Hunter: Deeply interested in history, museums, local traditions
- Food Trailblazer: Food-first traveler, seeks culinary experiences above all
- Weekend Hustler: Short trips, high-efficiency, fast-paced
- Nature Nomad: Nature, wildlife, outdoors-focused
- Adventure Seeker: Extreme activities, physical challenges, adrenaline
- Slow Traveler: Long stays, deep immersion, relaxed pace

TASK:
Classify this traveler, describe their personality, and provide recommendations.

Return ONLY this JSON structure:
{{
  "personality_type": "string — exact personality type name",
  "description": "string — 3-4 sentences describing this traveler personality",
  "travel_tags": ["string", ...],
  "preference_weights": {{
    "adventure": float 0-1,
    "culture": float 0-1,
    "luxury": float 0-1,
    "food": float 0-1,
    "nature": float 0-1,
    "social": float 0-1,
    "budget_consciousness": float 0-1
  }},
  "recommended_trip_styles": ["string", ...],
  "ideal_destinations": ["string", ...],
  "avoid_patterns": ["string", ...]
}}
"""


OPTIMIZATION_PROMPT = """Analyze the following trip itinerary and generate route and schedule optimization suggestions.

TRIP CONTEXT:
{trip_context}

TASK:
Identify 3-7 optimization opportunities across:
- Route efficiency (city ordering, travel direction)
- Timing (activity grouping, time-of-day recommendations)
- Cost optimization (transport modes, booking strategies)
- Activity grouping (cluster nearby activities together)

Return ONLY this JSON structure:
{{
  "optimization_results": [
    {{
      "area": "route | timing | cost | grouping | scheduling",
      "suggestion": "string — specific optimization",
      "benefit": "string — expected benefit",
      "priority": "low | medium | high",
      "estimated_saving": "string or null — e.g. '2 hours travel time' or '$85 transport cost'"
    }}
  ],
  "optimization_summary": "string — overall optimization impact statement"
}}
"""
