"""
Traveloop Adaptive Intelligence Engine
utils/validators.py

Input validation helpers.
Used by routes before passing data to services/engines.
"""

from typing import List, Optional, Any, Dict
from app.utils.logger import get_logger

logger = get_logger(__name__)


def validate_budget(budget: float, min_val: float = 0.0) -> bool:
    """Ensure budget is a positive number."""
    if budget < min_val:
        logger.warning(f"Budget validation failed: {budget} < {min_val}")
        return False
    return True


def validate_duration_days(days: int, max_days: int = 365) -> bool:
    """Ensure trip duration is within sensible bounds."""
    if days < 1 or days > max_days:
        logger.warning(f"Duration validation failed: {days} days")
        return False
    return True


def validate_activities_list(activities: List[str]) -> bool:
    """Ensure activities list is non-empty and contains strings."""
    if not activities:
        return False
    if not all(isinstance(a, str) and a.strip() for a in activities):
        return False
    return True


def validate_string_field(value: str, field_name: str, min_len: int = 1) -> bool:
    """Validate a required string field."""
    if not value or len(value.strip()) < min_len:
        logger.warning(f"Validation failed for field '{field_name}': too short or empty")
        return False
    return True


def validate_score_range(value: float, name: str = "score") -> bool:
    """Ensure a score is between 0 and 100."""
    if not (0.0 <= value <= 100.0):
        logger.warning(f"Score out of range: {name}={value}")
        return False
    return True


def validate_confidence_range(value: float) -> bool:
    """Ensure a confidence score is between 0 and 1."""
    return 0.0 <= value <= 1.0


def sanitize_string(value: str, max_length: int = 1000) -> str:
    """Strip whitespace and truncate a string to max_length."""
    return value.strip()[:max_length]


def sanitize_dict(d: Dict[str, Any]) -> Dict[str, Any]:
    """
    Recursively strip string values in a dictionary.
    Useful for cleaning user-submitted data.
    """
    cleaned = {}
    for k, v in d.items():
        if isinstance(v, str):
            cleaned[k] = v.strip()
        elif isinstance(v, dict):
            cleaned[k] = sanitize_dict(v)
        elif isinstance(v, list):
            cleaned[k] = [item.strip() if isinstance(item, str) else item for item in v]
        else:
            cleaned[k] = v
    return cleaned
