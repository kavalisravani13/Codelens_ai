"""
Graph data generator for complexity visualization.
Converts complexity class labels into chart-ready numerical data
with reference curves for common Big-O classes.
"""

import math
from app.models import ComplexityCurveData, ReferenceCurve

# Standard input sizes for the X axis
INPUT_SIZES = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000]

# Maximum Y value to cap curves that explode (e.g., factorial, exponential)
MAX_Y_VALUE = 1_000_000


def _safe_value(val: float) -> float:
    """Clamp a value to prevent chart overflow."""
    if math.isinf(val) or math.isnan(val):
        return MAX_Y_VALUE
    return min(val, MAX_Y_VALUE)


def _compute_curve(complexity_class: str, input_sizes: list[int]) -> list[float]:
    """
    Compute Y-values for a given complexity class over the input sizes.

    Args:
        complexity_class: One of the standard complexity classes.
        input_sizes: List of input sizes (X-values).

    Returns:
        List of Y-values (operations count, normalized).
    """
    generators = {
        "constant":      lambda n: 1.0,
        "logarithmic":   lambda n: math.log2(max(n, 1)),
        "linear":        lambda n: float(n),
        "linearithmic":  lambda n: n * math.log2(max(n, 1)),
        "quadratic":     lambda n: float(n ** 2),
        "cubic":         lambda n: float(n ** 3),
        "exponential":   lambda n: float(2 ** min(n, 30)),  # Cap at 2^30
        "factorial":     lambda n: float(math.factorial(min(n, 20))),  # Cap at 20!
    }

    func = generators.get(complexity_class, generators["linear"])
    return [_safe_value(func(n)) for n in input_sizes]


# ─── Label mapping for display ────────────────────────────────────────────────

_CLASS_LABELS = {
    "constant":     "O(1)",
    "logarithmic":  "O(log n)",
    "linear":       "O(n)",
    "linearithmic": "O(n log n)",
    "quadratic":    "O(n²)",
    "cubic":        "O(n³)",
    "exponential":  "O(2ⁿ)",
    "factorial":    "O(n!)",
}

# Reference curves to always show (provides context for comparison)
_REFERENCE_CLASSES = [
    "constant",
    "logarithmic",
    "linear",
    "linearithmic",
    "quadratic",
    "exponential",
]


def generate_complexity_curves(
    complexity_class: str,
    time_complexity_label: str = ""
) -> ComplexityCurveData:
    """
    Generate chart-ready curve data for the detected complexity
    and standard reference curves.

    Args:
        complexity_class: The detected complexity class (e.g., 'quadratic').
        time_complexity_label: The raw Big-O label (e.g., 'O(n²)').

    Returns:
        ComplexityCurveData with user curve and reference curves.
    """
    # Normalize the class
    if complexity_class not in _CLASS_LABELS:
        complexity_class = "linear"  # Safe fallback

    # Generate the user's code complexity curve
    user_label = time_complexity_label or _CLASS_LABELS.get(complexity_class, "O(n)")
    user_values = _compute_curve(complexity_class, INPUT_SIZES)
    user_curve = ReferenceCurve(label=f"Your Code: {user_label}", values=user_values)

    # Generate reference curves (exclude the user's own class to avoid duplication)
    reference_curves = []
    for ref_class in _REFERENCE_CLASSES:
        label = _CLASS_LABELS[ref_class]
        values = _compute_curve(ref_class, INPUT_SIZES)
        reference_curves.append(ReferenceCurve(label=label, values=values))

    return ComplexityCurveData(
        input_sizes=INPUT_SIZES,
        user_curve=user_curve,
        reference_curves=reference_curves,
    )
