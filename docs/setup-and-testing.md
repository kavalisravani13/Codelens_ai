# CodeLens.ai Setup and Testing Guide

This document provides step-by-step instructions to configure, run, and verify the CodeLens.ai Chrome Extension and Python FastAPI backend.

---

## 1. Prerequisites

Ensure you have the following installed on your machine:
- **Python 3.10+** (verify with `python --version`)
- **Google Chrome** or any Chromium-based browser (Edge, Brave, Opera)
- **Git** (optional)

---

## 2. Step 1: Set up the Python Backend

1. **Open your Terminal** (Command Prompt, PowerShell, or Git Bash) and navigate to the backend directory:
   ```bash
   cd c:\Users\shiva\OneDrive\Desktop\codelens.ai\backend
   ```

2. **Create a Virtual Environment**:
   ```bash
   python -m venv .venv
   ```

3. **Activate the Virtual Environment**:
   - **Windows (PowerShell)**:
     ```powershell
     .venv\Scripts\Activate.ps1
     ```
   - **Windows (Command Prompt)**:
     ```cmd
     .venv\Scripts\activate.bat
     ```
   - **macOS / Linux / Git Bash**:
     ```bash
     source .venv/bin/activate
     ```

4. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Verify Environment Variables**:
   A `.env` file containing your OpenAI API Key has been configured for you. If you need to modify it or change the model, edit the `backend/.env` file:
   ```env
   OPENAI_API_KEY=sk-proj-j9V-W4...
   OPENAI_MODEL=gpt-4o
   BACKEND_PORT=8000
   ```

6. **Start the FastAPI Dev Server**:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

7. **Verify Server Health**:
   Open your browser and navigate to [http://localhost:8000/health](http://localhost:8000/health). You should receive:
   ```json
   {
     "status": "healthy",
     "service": "CodeLens.ai API",
     "version": "1.0.0",
     "openai_configured": true
   }
   ```

---

## 3. Step 2: Set up the Chrome Extension

1. Open Google Chrome and navigate to the extensions control panel:
   ```text
   chrome://extensions/
   ```

2. **Enable Developer Mode** using the toggle switch in the top-right corner.

3. Click the **Load unpacked** button in the top-left corner.

4. Browse to your project directory and select the `extension` folder:
   `c:\Users\shiva\OneDrive\Desktop\codelens.ai\extension`

5. Pin **CodeLens.ai** to your toolbar by clicking the puzzle piece icon next to your profile picture.

---

## 4. Step 3: Run Automated Tests

To ensure the extraction heuristics, language classifiers, response parsers, and graph curve generators function as expected:

1. In your backend terminal, with the virtual environment active, run:
   ```bash
   pytest tests/ -v
   ```

You should see all **44 test assertions pass** successfully. The test suite uses mock OpenAI objects, allowing you to test offline without costing any API tokens.

---

## 5. Step 4: Run End-to-End Analysis (Real-World Test)

1. Make sure your FastAPI backend server is active (`uvicorn app.main:app --reload`).
2. Go to any coding platform problem, such as:
   - [LeetCode Two Sum](https://leetcode.com/problems/two-sum/)
   - [HackerRank Sample Problem](https://www.hackerrank.com/challenges/solve-me-first/problem)
3. Write or paste a solution in the coding editor.
4. Click the **CodeLens** extension icon in your toolbar.
   - The extension will auto-detect the platform and coding language.
5. Click the **Analyze Code** button.
   - The status bar will show "Extracting code..." followed by "sending for analysis...".
6. A new tab will automatically open with your **Complexity Report Dashboard**, rendering:
   - **Time & Space Complexity** Big-O annotations.
   - **Logarithmic Growth Graph** comparing your code's curve against baseline reference curves ($O(1)$, $O(n)$, etc.).
   - **Detailed explanations** and actionable optimization suggestions.
