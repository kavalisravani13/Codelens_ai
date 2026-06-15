"""
Input validation helpers for the analysis endpoint.
Provides additional checks beyond Pydantic's built-in validation.
"""

import re
from app.config import settings


def validate_code_content(code: str) -> tuple[bool, str]:
    """
    Validate that the submitted code is analyzable.

    Returns:
        (is_valid, error_message) — error_message is empty if valid.
    """
    # Check minimum length
    if len(code.strip()) < settings.MIN_CODE_LENGTH:
        return False, "Code is too short to analyze. Please provide at least a few lines of code."

    # Check maximum length
    if len(code) > settings.MAX_CODE_LENGTH:
        return False, (
            f"Code exceeds the maximum length of {settings.MAX_CODE_LENGTH} characters. "
            "Please submit a shorter snippet."
        )

    # Check for binary/non-text content
    # If more than 10% of characters are non-printable, likely binary
    # We ignore standard whitespace, zero-width characters, and formatting markers
    ignored_non_printable = {
        '\n', '\r', '\t',
        '\u200b', '\u200c', '\u200d', '\ufeff',  # Zero-width spaces & byte-order mark
        '\u00a0',  # Non-breaking space
        '\u202a', '\u202b', '\u202c', '\u202d', '\u202e'  # Bidirectional text formatting controls
    }
    non_printable = sum(1 for c in code if not c.isprintable() and c not in ignored_non_printable)
    if non_printable / max(len(code), 1) > 0.15:  # Loosen threshold to 15%
        return False, "The submitted content appears to be binary data, not source code."

    # Check for extremely repetitive content (likely copy-paste error)
    lines = code.strip().split('\n')
    if len(lines) > 5:
        unique_lines = set(line.strip() for line in lines if line.strip())
        if len(unique_lines) == 1:
            return False, "The submitted code appears to contain only repeated lines."

    return True, ""


def validate_language(language: str | None) -> str | None:
    """
    Normalize and validate the programming language string.
    Returns normalized language or None if unrecognized.
    """
    if not language:
        return None

    # Normalize common language names
    lang_map = {
        "py": "python",
        "python3": "python",
        "python2": "python",
        "js": "javascript",
        "ts": "typescript",
        "jsx": "javascript",
        "tsx": "typescript",
        "cpp": "cpp",
        "c++": "cpp",
        "cxx": "cpp",
        "cc": "cpp",
        "c#": "csharp",
        "cs": "csharp",
        "rb": "ruby",
        "rs": "rust",
        "go": "go",
        "golang": "go",
        "kt": "kotlin",
        "swift": "swift",
        "java": "java",
        "scala": "scala",
        "php": "php",
        "r": "r",
        "dart": "dart",
    }

    normalized = language.lower().strip()
    return lang_map.get(normalized, normalized)


def validate_platform(platform: str | None) -> str:
    """Normalize the source platform name."""
    if not platform:
        return "unknown"

    valid_platforms = {
        "leetcode", "hackerrank", "codechef", "codeforces",
        "geeksforgeeks", "atcoder", "unknown"
    }

    normalized = platform.lower().strip().replace(" ", "")
    return normalized if normalized in valid_platforms else "unknown"


def validate_extraction_mode(mode: str | None) -> str:
    """Validate extraction mode is either 'dom' or 'ocr'."""
    if not mode:
        return "dom"
    normalized = mode.lower().strip()
    return normalized if normalized in ("dom", "ocr") else "dom"
