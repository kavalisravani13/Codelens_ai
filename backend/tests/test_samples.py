"""
Integration tests with sample code in multiple languages.
Verifies the full pipeline (preprocessing + mock AI + graph data) works end-to-end.
"""

import pytest
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient, ASGITransport

from app.main import app


# ─── Sample code snippets per language ────────────────────────────────────────

SAMPLES = {
    "python_bubble_sort": {
        "code": """def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
        if not swapped:
            break
    return arr""",
        "language": "python",
        "expected_detection": "python",
    },
    "javascript_binary_search": {
        "code": """function binarySearch(arr, target) {
    let left = 0;
    let right = arr.length - 1;
    while (left <= right) {
        const mid = Math.floor((left + right) / 2);
        if (arr[mid] === target) return mid;
        if (arr[mid] < target) left = mid + 1;
        else right = mid - 1;
    }
    return -1;
}""",
        "language": "javascript",
        "expected_detection": "javascript",
    },
    "java_merge_sort": {
        "code": """public class MergeSort {
    public static void mergeSort(int[] arr, int left, int right) {
        if (left < right) {
            int mid = (left + right) / 2;
            mergeSort(arr, left, mid);
            mergeSort(arr, mid + 1, right);
            merge(arr, left, mid, right);
        }
    }

    private static void merge(int[] arr, int left, int mid, int right) {
        int n1 = mid - left + 1;
        int n2 = right - mid;
        int[] L = new int[n1];
        int[] R = new int[n2];
        System.arraycopy(arr, left, L, 0, n1);
        System.arraycopy(arr, mid + 1, R, 0, n2);
        int i = 0, j = 0, k = left;
        while (i < n1 && j < n2) {
            if (L[i] <= R[j]) arr[k++] = L[i++];
            else arr[k++] = R[j++];
        }
        while (i < n1) arr[k++] = L[i++];
        while (j < n2) arr[k++] = R[j++];
    }
}""",
        "language": "java",
        "expected_detection": "java",
    },
    "cpp_two_pointer": {
        "code": """#include <vector>
#include <algorithm>
using namespace std;

vector<vector<int>> threeSum(vector<int>& nums) {
    vector<vector<int>> result;
    sort(nums.begin(), nums.end());
    for (int i = 0; i < nums.size(); i++) {
        if (i > 0 && nums[i] == nums[i-1]) continue;
        int left = i + 1, right = nums.size() - 1;
        while (left < right) {
            int sum = nums[i] + nums[left] + nums[right];
            if (sum == 0) {
                result.push_back({nums[i], nums[left], nums[right]});
                while (left < right && nums[left] == nums[left+1]) left++;
                while (left < right && nums[right] == nums[right-1]) right--;
                left++; right--;
            } else if (sum < 0) left++;
            else right--;
        }
    }
    return result;
}""",
        "language": "cpp",
        "expected_detection": "cpp",
    },
}


MOCK_RESPONSES = {
    "python": {
        "time_complexity": "O(n²)",
        "space_complexity": "O(1)",
        "explanation": "Bubble sort uses nested loops comparing adjacent elements.",
        "optimization_suggestions": ["Use merge sort for O(n log n)"],
        "assumptions": ["In-place sorting"],
        "confidence": 0.95,
        "detected_complexity_class": "quadratic",
    },
    "javascript": {
        "time_complexity": "O(log n)",
        "space_complexity": "O(1)",
        "explanation": "Binary search halves the search space each iteration.",
        "optimization_suggestions": ["Already optimal for sorted arrays"],
        "assumptions": ["Input array is sorted"],
        "confidence": 0.98,
        "detected_complexity_class": "logarithmic",
    },
    "java": {
        "time_complexity": "O(n log n)",
        "space_complexity": "O(n)",
        "explanation": "Merge sort divides the array recursively and merges in linear time.",
        "optimization_suggestions": ["Use in-place merge sort to reduce space"],
        "assumptions": ["Stable sort required"],
        "confidence": 0.97,
        "detected_complexity_class": "linearithmic",
    },
    "cpp": {
        "time_complexity": "O(n²)",
        "space_complexity": "O(n)",
        "explanation": "Three sum with two pointers after sorting.",
        "optimization_suggestions": ["Already an optimal approach for this problem"],
        "assumptions": ["No duplicate triplets needed"],
        "confidence": 0.93,
        "detected_complexity_class": "quadratic",
    },
}


@pytest.mark.asyncio
@pytest.mark.parametrize("sample_key", SAMPLES.keys())
async def test_sample_code(sample_key):
    """Test each language sample through the full pipeline."""
    sample = SAMPLES[sample_key]
    lang = sample["language"]
    mock_response = MOCK_RESPONSES[lang]

    with patch("app.routers.analyze.analyze_code", new_callable=AsyncMock) as mock_ai:
        mock_ai.return_value = mock_response

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post("/api/analyze", json={
                "code": sample["code"],
                "language": sample["language"],
                "source_platform": "leetcode",
            })

    assert response.status_code == 200
    data = response.json()

    # Verify all required fields
    assert "time_complexity" in data
    assert "space_complexity" in data
    assert "explanation" in data
    assert "complexity_curve_data" in data
    assert data["language"] == sample["expected_detection"]

    # Verify graph data is renderable
    curve_data = data["complexity_curve_data"]
    assert len(curve_data["input_sizes"]) == len(curve_data["user_curve"]["values"])
    for ref in curve_data["reference_curves"]:
        assert len(ref["values"]) == len(curve_data["input_sizes"])


@pytest.mark.asyncio
async def test_auto_detect_all_languages():
    """Verify language auto-detection works for all sample languages."""
    from app.services.preprocessor import detect_language

    for key, sample in SAMPLES.items():
        detected = detect_language(sample["code"])
        assert detected == sample["expected_detection"], (
            f"Failed to detect language for {key}: "
            f"expected {sample['expected_detection']}, got {detected}"
        )
