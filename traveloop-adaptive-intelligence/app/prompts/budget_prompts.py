"""
Traveloop Adaptive Intelligence Engine
prompts/budget_prompts.py

All prompts for the Budget Intelligence Engine.
"""


BUDGET_SYSTEM_PROMPT = """You are an expert travel budget analyst for Traveloop.

Your role is to analyze trip budgets, identify financial risks, detect overspending patterns, and provide actionable savings recommendations.

CORE PRINCIPLES:
- Risk scores are integers between 0 (no risk) and 100 (critical risk)
- Alerts must identify specific days, activities, or categories causing issues
- Optimization suggestions must be practical and destination-specific
- Do NOT suggest unrealistic cost cuts (e.g., skip accommodation entirely)
- Factor in seasonal pricing, group size, and luxury preference
- Always return valid JSON — no additional text, no markdown, no comments
"""


BUDGET_ANALYSIS_PROMPT = """Analyze the budget for the following trip and identify risks, alerts, and optimization opportunities.

TRIP BUDGET CONTEXT:
{budget_context}

TASK:
1. Calculate an overall budget risk score (0=safe, 100=critical)
2. Identify specific budget alerts with day/category details
3. Suggest practical optimizations with estimated savings
4. Provide an estimated total spend based on provided activities and itinerary

Return ONLY this JSON structure:
{{
  "risk_score": integer 0-100,
  "risk_level": "Low Risk | Moderate Risk | High Risk | Critical Risk",
  "estimated_total_spend_usd": float,
  "daily_average_usd": float,
  "alerts": [
    {{
      "day": integer or null,
      "alert_type": "string — e.g. accommodation_surge, activity_overspend, transport_cost",
      "message": "string — specific actionable alert message",
      "severity": "low | medium | high | critical",
      "amount_usd": float or null
    }}
  ],
  "optimization_suggestions": [
    {{
      "category": "string — accommodation | transport | food | activities | shopping",
      "suggestion": "string — specific actionable suggestion",
      "potential_saving_usd": float or null,
      "confidence": float between 0.0 and 1.0
    }}
  ],
  "summary": "string — 2-3 sentence budget health summary"
}}
"""


BUDGET_RISK_SCORING_PROMPT = """Given the following daily spend estimates vs the total budget, compute a precise budget risk score and explain key risk factors.

DAILY SPEND ESTIMATES: {daily_spends}
TOTAL BUDGET USD: {total_budget}
TRIP DURATION DAYS: {duration_days}
GROUP SIZE: {group_size}

Return ONLY this JSON structure:
{{
  "risk_score": integer 0-100,
  "burn_rate_daily": float,
  "projected_total": float,
  "overspend_projected": boolean,
  "overspend_amount_usd": float or null,
  "risk_factors": ["string", ...]
}}
"""
