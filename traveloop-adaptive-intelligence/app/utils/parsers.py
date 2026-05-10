"""
Traveloop Adaptive Intelligence Engine
utils/parsers.py

Parsing utilities for AI responses and data transformation.
Provides safe fallback handling when AI returns unexpected formats.
"""

import json
import re
from typing import Any, Dict, List, Optional

from app.utils.logger import get_logger

logger = get_logger(__name__)


def safe_parse_json(raw: str, fallback: Optional[Dict] = None) -> Dict[str, Any]:
    """
    Safely parse a JSON string, returning a fallback dict on failure.
    Also handles AI responses that wrap JSON in markdown code fences.

    Args:
        raw:      Raw string from AI.
        fallback: Default dict to return on parse failure.

    Returns:
        Parsed dictionary.
    """
    if not raw:
        logger.warning("Empty AI response received, using fallback")
        return fallback or {}

    # Strip markdown code fences if present (```json ... ```)
    cleaned = _strip_code_fences(raw)

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Try to extract the first {...} block
        extracted = _extract_json_block(cleaned)
        if extracted:
            try:
                return json.loads(extracted)
            except json.JSONDecodeError:
                pass

    logger.error(
        "Failed to parse AI JSON",
        extra={"raw_preview": raw[:300]},
    )
    return fallback or {}


def _strip_code_fences(text: str) -> str:
    """Remove ```json ... ``` or ``` ... ``` wrappers."""
    text = text.strip()
    # Remove ```json or ``` at the start
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    # Remove ``` at the end
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


def _extract_json_block(text: str) -> Optional[str]:
    """Extract the first complete {...} JSON object from a string."""
    start = text.find("{")
    if start == -1:
        return None
    depth = 0
    for i, ch in enumerate(text[start:], start):
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[start : i + 1]
    return None


def extract_list_field(data: Dict, key: str, default: Optional[List] = None) -> List:
    """Safely extract a list field from a dict, returning default on failure."""
    val = data.get(key, default or [])
    if not isinstance(val, list):
        logger.warning(f"Expected list for key '{key}', got {type(val).__name__}")
        return default or []
    return val


def extract_float_field(
    data: Dict, key: str, default: float = 0.0, min_val: float = 0.0, max_val: float = 100.0
) -> float:
    """Safely extract and clamp a float field from a dict."""
    val = data.get(key, default)
    try:
        val = float(val)
    except (TypeError, ValueError):
        val = default
    return max(min_val, min(max_val, val))


def extract_int_field(
    data: Dict, key: str, default: int = 0, min_val: int = 0, max_val: int = 100
) -> int:
    """Safely extract and clamp an int field from a dict."""
    val = data.get(key, default)
    try:
        val = int(val)
    except (TypeError, ValueError):
        val = default
    return max(min_val, min(max_val, val))


def extract_str_field(data: Dict, key: str, default: str = "") -> str:
    """Safely extract a string field from a dict."""
    val = data.get(key, default)
    if not isinstance(val, str):
        return str(val) if val is not None else default
    return val.strip()
