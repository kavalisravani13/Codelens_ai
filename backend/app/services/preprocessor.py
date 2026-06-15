"""
Code preprocessing service.
Normalizes indentation, cleans whitespace, and detects programming language.
Keeps preprocessing lightweight — never modifies code logic.
"""

import re
from typing import Optional


# ─── Language Detection Patterns ──────────────────────────────────────────────

# Each entry: (compiled regex, language name, weight)
# Higher weight = stronger signal
_LANGUAGE_PATTERNS: list[tuple[re.Pattern, str, int]] = [
    # Python
    (re.compile(r'\bdef\s+\w+\s*\('),        "python",     3),
    (re.compile(r'\bimport\s+\w+'),           "python",     2),
    (re.compile(r'\bclass\s+\w+.*:'),         "python",     2),
    (re.compile(r'\bif\s+.*:\s*$', re.M),     "python",     1),
    (re.compile(r'\bself\.\w+'),              "python",     3),
    (re.compile(r'\bprint\s*\('),             "python",     1),
    (re.compile(r'\belif\b'),                 "python",     4),
    (re.compile(r'^\s*@\w+', re.M),           "python",     1),

    # JavaScript / TypeScript
    (re.compile(r'\bfunction\s+\w+\s*\('),    "javascript", 3),
    (re.compile(r'\bconst\s+\w+\s*='),        "javascript", 2),
    (re.compile(r'\blet\s+\w+\s*='),          "javascript", 2),
    (re.compile(r'=>\s*\{'),                  "javascript", 3),
    (re.compile(r'\bconsole\.log\b'),         "javascript", 3),
    (re.compile(r'\bvar\s+\w+\s*='),          "javascript", 1),
    (re.compile(r'\brequire\s*\('),           "javascript", 2),

    # Java
    (re.compile(r'\bpublic\s+(?:static\s+)?(?:void|int|String|boolean|class)\b'), "java", 4),
    (re.compile(r'\bSystem\.out\.print'),     "java",       4),
    (re.compile(r'\bprivate\s+\w+\s+\w+'),   "java",       2),
    (re.compile(r'\bnew\s+\w+\s*\['),         "java",       1),
    (re.compile(r'\bArrayList\b'),            "java",       3),
    (re.compile(r'\bHashMap\b'),              "java",       3),

    # C++
    (re.compile(r'#include\s*<\w+>'),         "cpp",        4),
    (re.compile(r'\bstd::\w+'),               "cpp",        4),
    (re.compile(r'\bcout\s*<<'),              "cpp",        4),
    (re.compile(r'\bcin\s*>>'),               "cpp",        3),
    (re.compile(r'\bvector\s*<'),             "cpp",        3),
    (re.compile(r'\busing\s+namespace\s+std'), "cpp",       5),
    (re.compile(r'\bint\s+main\s*\('),        "cpp",        2),

    # C
    (re.compile(r'#include\s*<stdio\.h>'),    "c",          5),
    (re.compile(r'\bprintf\s*\('),            "c",          2),
    (re.compile(r'\bmalloc\s*\('),            "c",          3),

    # Go
    (re.compile(r'\bfunc\s+\w+\s*\('),        "go",         3),
    (re.compile(r'\bpackage\s+main\b'),       "go",         5),
    (re.compile(r'\bfmt\.Print'),             "go",         4),

    # Rust
    (re.compile(r'\bfn\s+\w+\s*\('),          "rust",       3),
    (re.compile(r'\blet\s+mut\s+'),           "rust",       5),
    (re.compile(r'\bprintln!\s*\('),          "rust",       5),
    (re.compile(r'\bimpl\s+\w+'),             "rust",       4),
]


def detect_language(code: str) -> str:
    """
    Detect programming language from code content using pattern matching.
    Returns the most likely language or 'unknown'.
    """
    scores: dict[str, int] = {}

    for pattern, language, weight in _LANGUAGE_PATTERNS:
        matches = len(pattern.findall(code))
        if matches > 0:
            scores[language] = scores.get(language, 0) + (weight * min(matches, 5))

    if not scores:
        return "unknown"

    # Return the language with the highest score
    best = max(scores, key=scores.get)  # type: ignore[arg-type]

    # Require a minimum confidence threshold
    if scores[best] < 3:
        return "unknown"

    return best


def normalize_indentation(code: str) -> str:
    """
    Normalize indentation: convert tabs to 4 spaces and strip trailing whitespace.
    Preserves the relative indentation structure.
    """
    lines = code.split('\n')
    normalized = []

    for line in lines:
        # Convert tabs to 4 spaces
        line = line.replace('\t', '    ')
        # Strip trailing whitespace (preserve leading)
        line = line.rstrip()
        normalized.append(line)

    return '\n'.join(normalized)


def remove_excessive_blank_lines(code: str) -> str:
    """
    Collapse runs of 3+ blank lines down to 2.
    Preserves intentional spacing while cleaning up messy code.
    """
    return re.sub(r'\n{4,}', '\n\n\n', code)


def strip_common_artifacts(code: str) -> str:
    """
    Remove common copy-paste artifacts from code extraction.
    E.g., line numbers, diff markers, shell prompts.
    """
    lines = code.split('\n')
    cleaned = []

    for line in lines:
        # Remove leading line numbers like "1  " or "123: "
        stripped = re.sub(r'^\s*\d{1,4}[\s:|]\s?', '', line)

        # Remove diff markers
        if stripped.startswith('+++') or stripped.startswith('---'):
            continue
        if stripped.startswith('@@'):
            continue

        # Remove shell prompts
        stripped = re.sub(r'^[\$>]\s+', '', stripped)

        cleaned.append(stripped)

    return '\n'.join(cleaned)


def preprocess_code(code: str, language: Optional[str] = None) -> tuple[str, str]:
    """
    Main preprocessing pipeline.

    Args:
        code: Raw code string from the extension.
        language: Optional language hint.

    Returns:
        (cleaned_code, detected_language)
    """
    # Step 1: Basic cleanup (remove zero-width spaces, bidi markers, formatting characters)
    for char in ('\u200b', '\u200c', '\u200d', '\ufeff', '\u202a', '\u202b', '\u202c', '\u202d', '\u202e'):
        code = code.replace(char, '')
    cleaned = code.strip()

    # Step 2: Normalize indentation
    cleaned = normalize_indentation(cleaned)

    # Step 3: Remove excessive blank lines
    cleaned = remove_excessive_blank_lines(cleaned)

    # Step 4: Strip copy-paste artifacts
    cleaned = strip_common_artifacts(cleaned)

    # Step 5: Final trim
    cleaned = cleaned.strip()

    # Step 6: Detect language if not provided
    detected_language = language or detect_language(cleaned)

    return cleaned, detected_language
