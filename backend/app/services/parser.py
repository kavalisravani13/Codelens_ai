"""
Response parser for OpenAI analysis output.
Validates the AI response, fills defaults for missing fields,
and transforms it into the consistent AnalyzeResponse schema.
"""

import logging
from typing import Any

logger = logging.getLogger(__name__)


# Required fields and their types for validation
_REQUIRED_FIELDS = {
    "time_complexity": str,
    "space_complexity": str,
    "explanation": str,
}

# Optional fields with defaults
_OPTIONAL_DEFAULTS: dict[str, Any] = {
    "optimization_suggestions": [],
    "assumptions": [],
    "confidence": 0.7,
    "detected_complexity_class": "unknown",
}

# Valid complexity classes for normalization
_VALID_COMPLEXITY_CLASSES = {
    "constant", "logarithmic", "linear", "linearithmic",
    "quadratic", "cubic", "exponential", "factorial", "unknown"
}


def validate_and_parse(raw_response: dict[str, Any]) -> dict[str, Any]:
    """
    Validate and normalize the raw OpenAI response into a clean dict.

    Args:
        raw_response: Parsed JSON dict from OpenAI.

    Returns:
        Validated and normalized response dict.

    Raises:
        ParserError: If required fields are missing or invalid.
    """
    result: dict[str, Any] = {}

    # ── Validate required fields ──
    for field, expected_type in _REQUIRED_FIELDS.items():
        value = raw_response.get(field)
        if value is None:
            raise ParserError(f"AI response missing required field: '{field}'")
        if not isinstance(value, expected_type):
            # Try to coerce to string
            value = str(value)
        result[field] = value

    # ── Fill optional fields with defaults ──
    for field, default in _OPTIONAL_DEFAULTS.items():
        value = raw_response.get(field, default)

        # Type checking and coercion
        if field == "confidence":
            try:
                value = float(value)
                value = max(0.0, min(1.0, value))  # Clamp to [0, 1]
            except (ValueError, TypeError):
                value = 0.7

        elif field in ("optimization_suggestions", "assumptions"):
            if not isinstance(value, list):
                value = [str(value)] if value else []
            # Ensure all items are strings
            value = [str(item) for item in value if item]

        elif field == "detected_complexity_class":
            if not isinstance(value, str) or value.lower() not in _VALID_COMPLEXITY_CLASSES:
                value = _infer_complexity_class(result.get("time_complexity", ""))

        result[field] = value

    # ── Sanitize explanation length ──
    if len(result["explanation"]) > 3000:
        result["explanation"] = result["explanation"][:2997] + "..."
        logger.warning("Truncated overly long explanation")

    # ── Normalize complexity notation ──
    result["time_complexity"] = _normalize_complexity(result["time_complexity"])
    result["space_complexity"] = _normalize_complexity(result["space_complexity"])

    # ── Ensure complexity class is set ──
    if result.get("detected_complexity_class") == "unknown":
        result["detected_complexity_class"] = _infer_complexity_class(result["time_complexity"])

    return result


def _normalize_complexity(notation: str) -> str:
    """
    Normalize Big-O notation for consistent display.
    E.g., 'O(N^2)' → 'O(n²)', 'o(n)' → 'O(n)'
    """
    s = notation.strip()

    # Ensure it starts with uppercase O
    if s.lower().startswith("o(") and not s.startswith("O("):
        s = "O(" + s[2:]

    # Wrap bare complexities: "n^2" → "O(n²)"
    if not s.startswith("O("):
        s = f"O({s})"

    # Normalize variable case: N → n
    s = s.replace("N", "n").replace("M", "m")

    # Convert caret notation to superscripts
    s = s.replace("^2", "²").replace("^3", "³")
    s = s.replace("**2", "²").replace("**3", "³")

    # Normalize log notation
    s = s.replace("logn", "log n").replace("log(n)", "log n")

    return s


def _infer_complexity_class(time_complexity: str) -> str:
    """Infer the complexity class from the Big-O notation string."""
    tc = time_complexity.lower()

    if "1)" in tc and "n" not in tc:
        return "constant"
    if "log" in tc and "n log" not in tc:
        return "logarithmic"
    if "n log" in tc or "n*log" in tc or "nlog" in tc:
        return "linearithmic"
    if "n!" in tc or "factorial" in tc:
        return "factorial"
    if "2^" in tc or "2ⁿ" in tc or "2**n" in tc:
        return "exponential"
    if "n³" in tc or "n^3" in tc or "n**3" in tc:
        return "cubic"
    if "n²" in tc or "n^2" in tc or "n**2" in tc:
        return "quadratic"
    if "n" in tc:
        return "linear"

    return "unknown"


class ParserError(Exception):
    """Custom exception for response parsing failures."""
    pass
