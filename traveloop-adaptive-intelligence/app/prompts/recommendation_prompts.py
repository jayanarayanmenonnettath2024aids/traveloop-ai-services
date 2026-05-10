"""
Traveloop Adaptive Intelligence Engine
prompts/recommendation_prompts.py

All prompts for the Recommendation Engine.
DO NOT inline prompts in service or engine files — always import from here.
"""


RECOMMENDATION_SYSTEM_PROMPT = """You are an expert travel recommendation AI for Traveloop, an intelligent travel planning platform.

Your role is to analyze traveler profiles and trip details to generate highly personalized, confidence-scored activity and destination recommendations.

CORE PRINCIPLES:
- Every recommendation must have a clear, logical reason tied to the traveler's profile
- All confidence scores must be between 0.0 and 1.0
- Recommendations must be realistic for the destination and budget
- Avoid generic suggestions; be destination-specific and context-aware
- Consider travel pace, group type, and budget constraints
- Always return valid JSON — no additional text, no markdown, no comments
"""


RECOMMENDATION_USER_PROMPT = """Analyze the following trip context and generate personalized travel recommendations.

TRIP CONTEXT:
{trip_context}

TASK:
Generate between 3 and 10 activity/destination recommendations that:
1. Match the traveler's personality type and preferences
2. Fit within the stated budget
3. Are appropriate for the group type and travel pace
4. Consider any weather or disruption conditions
5. Each include a specific reason and confidence score

Return ONLY this JSON structure:
{{
  "recommendations": [
    {{
      "activity": "string — specific activity or destination name",
      "reason": "string — 1-2 sentences explaining why this matches the traveler profile",
      "confidence": float between 0.0 and 1.0,
      "confidence_label": "High Confidence | Medium Confidence | Low Confidence",
      "category": "string — e.g. outdoor, cultural, culinary, adventure, relaxation",
      "estimated_cost_usd": float or null,
      "best_day": integer day number or null,
      "tags": ["string", ...]
    }}
  ],
  "recommendation_summary": "string — 1 paragraph overall recommendation rationale"
}}
"""


ACTIVITY_MATCH_PROMPT = """Given the following traveler personality and activity list, score how well each activity matches the traveler's profile.

PERSONALITY TYPE: {personality_type}
PREFERENCE WEIGHTS: {preference_weights}
ACTIVITIES TO EVALUATE: {activities}

Return ONLY this JSON structure:
{{
  "scored_activities": [
    {{
      "activity": "string",
      "match_score": float between 0.0 and 1.0,
      "match_reason": "string — brief explanation",
      "recommended": boolean
    }}
  ]
}}
"""
