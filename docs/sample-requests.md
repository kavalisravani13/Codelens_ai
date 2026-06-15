# CodeLens.ai API Documentation: Sample Request & Response

This document provides sample payloads for the CodeLens.ai backend API endpoints.

---

## 1. POST /api/analyze

Analyze a code snippet's time and space complexity.

### Request Payload

**Headers:**
- `Content-Type: application/json`

**Body:**
```json
{
  "code": "def two_sum(nums, target):\n    prev_map = {}\n    for i, n in enumerate(nums):\n        diff = target - n\n        if diff in prev_map:\n            return [prev_map[diff], i]\n        prev_map[n] = i\n    return []",
  "language": "python",
  "source_platform": "leetcode",
  "extraction_mode": "dom"
}
```

### Successful Response (200 OK)

```json
{
  "time_complexity": "O(n)",
  "space_complexity": "O(n)",
  "explanation": "The algorithm iterates through the input array 'nums' exactly once. In each iteration, it performs a lookup in a hash map, which takes O(1) time on average. As a result, the overall time complexity is linear, O(n), where n is the number of elements in the array.\n\nThe algorithm uses a hash map 'prev_map' to store elements and their indices. In the worst case, if the target pair is at the very end or doesn't exist, we will insert all n elements into the hash map. Therefore, the space complexity scales linearly with the input size, O(n).",
  "optimization_suggestions": [
    "If the array is already sorted, you can use a two-pointer approach to achieve O(1) space complexity, though sorting first would raise time complexity to O(n log n)."
  ],
  "assumptions": [
    "Hash map search, insertion, and retrieval operations are O(1) average time complexity."
  ],
  "confidence": 0.98,
  "complexity_curve_data": {
    "input_sizes": [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000],
    "user_curve": {
      "label": "Your Code: O(n)",
      "values": [1.0, 2.0, 5.0, 10.0, 20.0, 50.0, 100.0, 200.0, 500.0, 1000.0]
    },
    "reference_curves": [
      {
        "label": "O(1)",
        "values": [1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0]
      },
      {
        "label": "O(log n)",
        "values": [0.0, 1.0, 2.32, 3.32, 4.32, 5.64, 6.64, 7.64, 8.96, 9.96]
      },
      {
        "label": "O(n)",
        "values": [1.0, 2.0, 5.0, 10.0, 20.0, 50.0, 100.0, 200.0, 500.0, 1000.0]
      },
      {
        "label": "O(n log n)",
        "values": [0.0, 2.0, 11.6, 33.2, 86.4, 282.1, 664.3, 1528.7, 4482.8, 9965.7]
      },
      {
        "label": "O(n²)",
        "values": [1.0, 4.0, 25.0, 100.0, 400.0, 2500.0, 10000.0, 40000.0, 250000.0, 1000000.0]
      },
      {
        "label": "O(2ⁿ)",
        "values": [2.0, 4.0, 32.0, 1024.0, 1048576.0, 1000000.0, 1000000.0, 1000000.0, 1000000.0, 1000000.0]
      }
    ]
  },
  "language": "python",
  "extraction_mode": "dom"
}
```

---

## 2. Error Responses

### Code Too Short (400 Bad Request)

Returned if the submitted code is empty or below the minimum length threshold.

```json
{
  "detail": "Code is too short to analyze. Please provide at least a few lines of code."
}
```

### AI Service Unavailable (503 Service Unavailable)

Returned if the OpenAI API key is incorrect, rate-limited, or times out.

```json
{
  "detail": "OpenAI rate limit exceeded. Please wait a moment and try again."
}
```
