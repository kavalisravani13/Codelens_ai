"""
Tests for the code preprocessor service.
"""

import pytest
from app.services.preprocessor import (
    preprocess_code,
    detect_language,
    normalize_indentation,
    remove_excessive_blank_lines,
    strip_common_artifacts,
)


class TestLanguageDetection:
    """Tests for programming language detection."""

    def test_detect_python(self):
        code = """
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

print(fibonacci(10))
"""
        assert detect_language(code) == "python"

    def test_detect_javascript(self):
        code = """
function mergeSort(arr) {
    if (arr.length <= 1) return arr;
    const mid = Math.floor(arr.length / 2);
    const left = mergeSort(arr.slice(0, mid));
    const right = mergeSort(arr.slice(mid));
    return merge(left, right);
}
console.log(mergeSort([3, 1, 4, 1, 5]));
"""
        assert detect_language(code) == "javascript"

    def test_detect_java(self):
        code = """
public class Solution {
    public static void main(String[] args) {
        System.out.println("Hello World");
    }

    private int binarySearch(int[] arr, int target) {
        ArrayList<Integer> list = new ArrayList<>();
        return -1;
    }
}
"""
        assert detect_language(code) == "java"

    def test_detect_cpp(self):
        code = """
#include <iostream>
#include <vector>
using namespace std;

int main() {
    vector<int> nums = {1, 2, 3};
    cout << nums.size() << endl;
    return 0;
}
"""
        assert detect_language(code) == "cpp"

    def test_detect_unknown(self):
        code = "x = 1"
        assert detect_language(code) == "unknown"

    def test_detect_go(self):
        code = """
package main

import "fmt"

func main() {
    fmt.Println("Hello, World!")
}
"""
        assert detect_language(code) == "go"

    def test_detect_rust(self):
        code = """
fn main() {
    let mut x = 5;
    println!("The value is: {}", x);
}
"""
        assert detect_language(code) == "rust"


class TestNormalization:
    """Tests for code normalization functions."""

    def test_tab_to_spaces(self):
        code = "def foo():\n\treturn 1"
        result = normalize_indentation(code)
        assert "\t" not in result
        assert "    return 1" in result

    def test_trailing_whitespace(self):
        code = "x = 1   \ny = 2  "
        result = normalize_indentation(code)
        assert not any(line.endswith(" ") for line in result.split("\n"))

    def test_excessive_blank_lines(self):
        code = "line1\n\n\n\n\n\nline2"
        result = remove_excessive_blank_lines(code)
        assert "\n\n\n\n" not in result

    def test_strip_line_numbers(self):
        code = "1  def foo():\n2      return 1\n3  "
        result = strip_common_artifacts(code)
        assert "def foo():" in result


class TestPreprocessPipeline:
    """Tests for the full preprocessing pipeline."""

    def test_preprocess_python(self):
        code = "\n\n\tdef hello():\n\t\tprint('hi')\n\n\n\n\n"
        cleaned, lang = preprocess_code(code)
        assert lang == "python"
        assert "\t" not in cleaned
        assert cleaned.strip() == cleaned

    def test_preprocess_with_language_hint(self):
        code = "x = 1\ny = 2\nz = x + y"
        cleaned, lang = preprocess_code(code, language="python")
        assert lang == "python"

    def test_preprocess_preserves_logic(self):
        original = "for i in range(10):\n    if i % 2 == 0:\n        print(i)"
        cleaned, _ = preprocess_code(original)
        # Core logic lines should be preserved
        assert "for i in range(10):" in cleaned
        assert "if i % 2 == 0:" in cleaned
        assert "print(i)" in cleaned
