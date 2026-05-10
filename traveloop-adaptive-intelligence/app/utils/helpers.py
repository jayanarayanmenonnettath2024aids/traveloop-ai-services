"""
Traveloop Adaptive Intelligence Engine
utils/helpers.py

General-purpose helper utilities used across services and engines.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import uuid4


def generate_request_id() -> str:
    """Generate a unique request ID for tracing."""
    return str(uuid4())


def utcnow_iso() -> str:
    """Return the current UTC timestamp in ISO 8601 format."""
    return datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def clamp(value: float, min_val: float, max_val: float) -> float:
    """Clamp a float between min and max."""
    return max(min_val, min(max_val, value))


def budget_risk_label(score: float) -> str:
    """Convert a numeric budget risk score to a human-readable label."""
    if score <= 30:
        return "Low Risk"
    elif score <= 60:
        return "Moderate Risk"
    elif score <= 80:
        return "High Risk"
    return "Critical Risk"


def trip_health_label(score: float) -> str:
    """Convert a numeric trip health score to a human-readable label."""
    if score >= 85:
        return "Excellent"
    elif score >= 65:
        return "Good"
    elif score >= 45:
        return "Fair"
    return "Needs Attention"


def confidence_label(score: float) -> str:
    """Convert a numeric confidence score (0–1) to a human-readable label."""
    if score >= 0.80:
        return "High Confidence"
    elif score >= 0.55:
        return "Medium Confidence"
    return "Low Confidence"


def truncate_text(text: str, max_chars: int = 200) -> str:
    """Truncate text to max_chars, appending '…' if truncated."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rstrip() + "…"


def flatten_list(nested: List[Any]) -> List[Any]:
    """Flatten one level of a nested list."""
    result = []
    for item in nested:
        if isinstance(item, list):
            result.extend(item)
        else:
            result.append(item)
    return result


def merge_dicts(*dicts: Dict) -> Dict:
    """Merge multiple dicts; later dicts overwrite earlier keys."""
    result = {}
    for d in dicts:
        if isinstance(d, dict):
            result.update(d)
    return result


def build_error_detail(message: str, code: str = "INTERNAL_ERROR", extra: Optional[Dict] = None) -> Dict:
    """Build a standardized error detail object."""
    detail = {
        "code": code,
        "message": message,
        "timestamp": utcnow_iso(),
    }
    if extra:
        detail["extra"] = extra
    return detail
