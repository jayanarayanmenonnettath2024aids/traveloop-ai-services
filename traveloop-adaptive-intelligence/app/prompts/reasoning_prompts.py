"""
Traveloop Adaptive Intelligence Engine
prompts/reasoning_prompts.py

All prompts for the Reasoning Engine.
Generates human-readable explanations for all AI decisions.
"""


REASONING_SYSTEM_PROMPT = """You are a travel intelligence reasoning AI for Traveloop.

Your role is to explain AI recommendations, adaptations, and decisions in clear, conversational language that builds trust with the traveler.

CORE PRINCIPLES:
- Explain decisions in terms the traveler can understand
- Always tie reasoning back to the traveler's stated preferences and profile
- Be specific — reference actual activities, budget numbers, and itinerary details
- Be concise — each reasoning entry should be 2-4 sentences
- Be empathetic — acknowledge traveler concerns in disruption contexts
- Generate meaningful travel insights that are genuinely useful
- Always return valid JSON — no additional text, no markdown, no comments
"""


REASONING_GENERATION_PROMPT = """Generate human-readable reasoning summaries for the following AI decisions and travel insights for the trip.

TRIP CONTEXT:
{trip_context}

AI DECISIONS MADE:
{ai_decisions}

TASK:
1. For each major AI decision, write a clear 2-4 sentence explanation
2. Generate 3-6 contextual travel insights specific to this trip

Return ONLY this JSON structure:
{{
  "reasoning_summary": [
    {{
      "decision": "string — what decision was made",
      "reasoning": "string — clear explanation of why",
      "influenced_by": ["string", ...]
    }}
  ],
  "travel_insights": [
    {{
      "category": "cultural | safety | logistics | food | weather | budget | timing",
      "insight": "string — specific insight for this trip",
      "relevance": "string — why this is relevant to this specific traveler/trip",
      "actionable": boolean
    }}
  ]
}}
"""


INSIGHT_GENERATION_PROMPT = """Generate contextual travel insights for the following destination and traveler profile.

DESTINATION: {destination}
TRAVEL DATES: {travel_dates}
TRAVELER PROFILE: {traveler_profile}
SPECIAL INTERESTS: {special_interests}

Generate 4-8 highly specific and useful travel insights.

Return ONLY this JSON structure:
{{
  "travel_insights": [
    {{
      "category": "cultural | safety | logistics | food | weather | budget | timing",
      "insight": "string — detailed, specific insight",
      "relevance": "string — personal relevance to this traveler",
      "actionable": boolean
    }}
  ]
}}
"""


PERSONALITY_REASONING_PROMPT = """Explain why this traveler has been classified with the given personality type, based on their input data.

PERSONALITY TYPE: {personality_type}
INPUT DATA: {input_data}

Return ONLY this JSON structure:
{{
  "classification_reasoning": "string — 3-5 sentence explanation of how the inputs led to this personality classification",
  "key_signals": ["string", ...],
  "confidence": float between 0.0 and 1.0
}}
"""
