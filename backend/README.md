# CodeLens.ai Backend

This is the Python FastAPI backend for CodeLens.ai. It preprocesses raw code sent by the Chrome extension, queries OpenAI for structured complexity analysis, and generates complexity curve coordinates suitable for Chart.js.

## Endpoints

### 1. Health Check
- **URL**: `GET /health`
- **Description**: Verify server is running and check if the OpenAI API key is loaded.
- **Response**:
  ```json
  {
    "status": "healthy",
    "service": "CodeLens.ai API",
    "version": "1.0.0",
    "openai_configured": true
  }
  ```

### 2. Analyze Code
- **URL**: `POST /api/analyze`
- **Description**: Clean, preprocess, and run AI complexity analysis on a code snippet.
- **Request Body**:
  ```json
  {
    "code": "def bubble(arr):\n  ...",
    "language": "python",
    "source_platform": "leetcode",
    "extraction_mode": "dom"
  }
  ```
- **Response Schema**:
  ```json
  {
    "time_complexity": "O(n²)",
    "space_complexity": "O(1)",
    "explanation": "Walkthrough of algorithm operations...",
    "optimization_suggestions": [
      "Use merge sort for O(n log n) performance."
    ],
    "assumptions": [
      "Array swap operations are O(1)."
    ],
    "confidence": 0.95,
    "complexity_curve_data": {
      "input_sizes": [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000],
      "user_curve": {
        "label": "Your Code: O(n²)",
        "values": [1.0, 4.0, 25.0, 100.0, 400.0, 2500.0, 10000.0, 40000.0, 250000.0, 1000000.0]
      },
      "reference_curves": [
        { "label": "O(1)", "values": [1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0] },
        { "label": "O(n)", "values": [1.0, 2.0, 5.0, 10.0, 20.0, 50.0, 100.0, 200.0, 500.0, 1000.0] }
        // ... O(log n), O(n log n), O(n²), O(2ⁿ)
      ]
    },
    "language": "python",
    "extraction_mode": "dom"
  }
  ```

---

## Local Development & Testing

### Create Virtual Environment (Optional but Recommended)
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Run Tests
```bash
pytest tests/ -v
```

### Running Server
```bash
uvicorn app.main:app --reload
```
The server will run on `http://127.0.0.1:8000`.
