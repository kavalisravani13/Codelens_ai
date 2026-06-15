"""
Tests for the AI response parser.
"""

import pytest
from app.services.parser import validate_and_parse, ParserError, _normalize_complexity, _infer_complexity_class


class TestParser:
    """Tests for response parsing and validation."""

    def test_valid_full_response(self):
        raw = {
            "time_complexity": "O(n²)",
            "space_complexity": "O(1)",
            "explanation": "Two nested loops.",
            "optimization_suggestions": ["Use hash map"],
            "assumptions": ["Array is unsorted"],
            "confidence": 0.9,
            "detected_complexity_class": "quadratic",
        }
        result = validate_and_parse(raw)
        assert result["time_complexity"] == "O(n²)"
        assert result["space_complexity"] == "O(1)"
        assert result["confidence"] == 0.9

    def test_missing_optional_fields(self):
        raw = {
            "time_complexity": "O(n)",
            "space_complexity": "O(n)",
            "explanation": "Single loop with array.",
        }
        result = validate_and_parse(raw)
        assert result["optimization_suggestions"] == []
        assert result["assumptions"] == []
        assert isinstance(result["confidence"], float)

    def test_missing_required_field(self):
        raw = {
            "time_complexity": "O(n)",
            "explanation": "Missing space complexity.",
        }
        with pytest.raises(ParserError):
            validate_and_parse(raw)

    def test_confidence_clamping(self):
        raw = {
            "time_complexity": "O(n)",
            "space_complexity": "O(1)",
            "explanation": "Test.",
            "confidence": 1.5,
        }
        result = validate_and_parse(raw)
        assert result["confidence"] == 1.0

    def test_confidence_negative(self):
        raw = {
            "time_complexity": "O(n)",
            "space_complexity": "O(1)",
            "explanation": "Test.",
            "confidence": -0.5,
        }
        result = validate_and_parse(raw)
        assert result["confidence"] == 0.0

    def test_long_explanation_truncated(self):
        raw = {
            "time_complexity": "O(n)",
            "space_complexity": "O(1)",
            "explanation": "x" * 5000,
        }
        result = validate_and_parse(raw)
        assert len(result["explanation"]) <= 3000


class TestNormalization:
    """Tests for Big-O notation normalization."""

    def test_lowercase_o(self):
        assert _normalize_complexity("o(n)") == "O(n)"

    def test_uppercase_n(self):
        assert _normalize_complexity("O(N)") == "O(n)"

    def test_caret_to_superscript(self):
        assert _normalize_complexity("O(n^2)") == "O(n²)"
        assert _normalize_complexity("O(n^3)") == "O(n³)"

    def test_bare_complexity(self):
        assert _normalize_complexity("n^2") == "O(n²)"

    def test_log_normalization(self):
        result = _normalize_complexity("O(nlogn)")
        assert "log n" in result


class TestComplexityClassInference:
    """Tests for inferring complexity class from notation."""

    def test_constant(self):
        assert _infer_complexity_class("O(1)") == "constant"

    def test_linear(self):
        assert _infer_complexity_class("O(n)") == "linear"

    def test_quadratic(self):
        assert _infer_complexity_class("O(n²)") == "quadratic"

    def test_linearithmic(self):
        assert _infer_complexity_class("O(n log n)") == "linearithmic"

    def test_exponential(self):
        assert _infer_complexity_class("O(2ⁿ)") == "exponential"

    def test_factorial(self):
        assert _infer_complexity_class("O(n!)") == "factorial"

    def test_logarithmic(self):
        assert _infer_complexity_class("O(log n)") == "logarithmic"
