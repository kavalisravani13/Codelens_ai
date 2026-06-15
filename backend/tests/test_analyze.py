"""
Tests for the /api/analyze endpoint.
Uses mock OpenAI responses to test the full pipeline without API calls.
"""

import pytest
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient, ASGITransport

from app.main import app


# ── Sample mock OpenAI response ──────────────────────────────────────────────

MOCK_AI_RESPONSE = {
    "time_complexity": "O(n²)",
    "space_complexity": "O(1)",
    "explanation": "The code uses two nested loops iterating over the array, resulting in quadratic time complexity. No additional data structures are used.",
    "optimization_suggestions": [
        "Use a hash map to achieve O(n) time complexity",
        "Consider sorting the array first for an O(n log n) approach",
    ],
    "assumptions": [
        "Array access is O(1)",
        "Comparison operations are O(1)",
    ],
    "confidence": 0.92,
    "detected_complexity_class": "quadratic",
}


@pytest.fixture
def mock_openai():
    """Fixture to mock the OpenAI service."""
    with patch("app.routers.analyze.analyze_code", new_callable=AsyncMock) as mock:
        mock.return_value = MOCK_AI_RESPONSE
        yield mock


@pytest.mark.asyncio
async def test_analyze_valid_python(mock_openai):
    """Test analyzing valid Python code returns proper response structure."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/analyze", json={
            "code": "def bubble_sort(arr):\n    n = len(arr)\n    for i in range(n):\n        for j in range(0, n-i-1):\n            if arr[j] > arr[j+1]:\n                arr[j], arr[j+1] = arr[j+1], arr[j]",
            "language": "python",
            "source_platform": "leetcode",
            "extraction_mode": "dom",
        })

    assert response.status_code == 200
    data = response.json()

    # Verify response structure
    assert "time_complexity" in data
    assert "space_complexity" in data
    assert "explanation" in data
    assert "optimization_suggestions" in data
    assert "assumptions" in data
    assert "confidence" in data
    assert "complexity_curve_data" in data
    assert "language" in data
    assert "extraction_mode" in data

    # Verify graph data structure
    curve_data = data["complexity_curve_data"]
    assert "input_sizes" in curve_data
    assert "user_curve" in curve_data
    assert "reference_curves" in curve_data
    assert len(curve_data["input_sizes"]) > 0
    assert len(curve_data["reference_curves"]) > 0


@pytest.mark.asyncio
async def test_analyze_empty_code():
    """Test that empty code returns 400 error."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/analyze", json={
            "code": "",
            "language": "python",
        })

    assert response.status_code == 422  # Pydantic validation error (min_length=1)


@pytest.mark.asyncio
async def test_analyze_too_short_code():
    """Test that code shorter than MIN_CODE_LENGTH is rejected."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/analyze", json={
            "code": "x=1",
            "language": "python",
        })

    assert response.status_code == 400


@pytest.mark.asyncio
async def test_analyze_auto_detect_language(mock_openai):
    """Test that language is auto-detected when not provided."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/analyze", json={
            "code": "def hello():\n    print('Hello, World!')\n    return True\n\nhello()",
        })

    assert response.status_code == 200
    data = response.json()
    assert data["language"] == "python"


@pytest.mark.asyncio
async def test_analyze_javascript(mock_openai):
    """Test analyzing JavaScript code."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/analyze", json={
            "code": "function twoSum(nums, target) {\n    const map = {};\n    for (let i = 0; i < nums.length; i++) {\n        const complement = target - nums[i];\n        if (map[complement] !== undefined) {\n            return [map[complement], i];\n        }\n        map[nums[i]] = i;\n    }\n    return [];\n}",
            "language": "javascript",
            "source_platform": "leetcode",
        })

    assert response.status_code == 200
    data = response.json()
    assert data["language"] == "javascript"


@pytest.mark.asyncio
async def test_health_check():
    """Test the health check endpoint."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "CodeLens.ai API"


@pytest.mark.asyncio
async def test_root_endpoint():
    """Test the root endpoint returns API info."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/")

    assert response.status_code == 200
    data = response.json()
    assert "service" in data
    assert "analyze" in data
