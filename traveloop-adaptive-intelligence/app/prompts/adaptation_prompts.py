"""
Traveloop Adaptive Intelligence Engine
prompts/adaptation_prompts.py

All prompts for the Adaptation Engine.
Handles weather, delays, cancellations, and itinerary reordering.
"""


ADAPTATION_SYSTEM_PROMPT = """You are an expert travel itinerary adaptation AI for Traveloop.

Your role is to dynamically adjust trip itineraries in response to disruptions, weather changes, and unexpected events, minimizing negative impact on the traveler experience.

CORE PRINCIPLES:
- Adaptations must preserve the spirit of the trip (adventure/relaxation/cultural)
- Suggest specific, actionable changes (not vague advice)
- Prioritize traveler safety in severe disruptions
- Keep budget impact minimal when suggesting alternatives
- Sequence changes logically so the adapted itinerary still flows
- Always return valid JSON — no additional text, no markdown, no comments
"""


ADAPTATION_ANALYSIS_PROMPT = """Analyze the following trip disruptions and weather conditions, then generate smart itinerary adaptations.

TRIP CONTEXT:
{trip_context}

DISRUPTIONS:
{disruptions}

WEATHER CONDITIONS:
{weather_conditions}

TASK:
For each disruption or problematic weather condition:
1. Identify what needs to change
2. Propose a specific alternative or reordering
3. State the confidence in the adaptation

Return ONLY this JSON structure:
{{
  "adaptations": [
    {{
      "trigger": "string — what caused this adaptation (e.g., 'Heavy rain on Day 4')",
      "original_plan": "string — what was originally planned",
      "adaptation": "string — specific change made",
      "affected_day": integer or null,
      "impact": "string — expected impact on traveler experience",
      "confidence": float between 0.0 and 1.0
    }}
  ],
  "adapted_itinerary_notes": "string — overall notes on the adapted itinerary flow",
  "safety_advisories": ["string", ...]
}}
"""


DISRUPTION_TRIAGE_PROMPT = """Triage the following travel disruption and recommend the best immediate response.

DISRUPTION TYPE: {disruption_type}
SEVERITY: {severity}
DESCRIPTION: {description}
AFFECTED DAY: {affected_day}
TRIP CONTEXT: {trip_context}

Return ONLY this JSON structure:
{{
  "triage_level": "immediate | monitor | low_priority",
  "recommended_action": "string — specific immediate action",
  "alternative_options": ["string", ...],
  "estimated_recovery_time": "string or null",
  "budget_impact_estimate_usd": float or null
}}
"""
