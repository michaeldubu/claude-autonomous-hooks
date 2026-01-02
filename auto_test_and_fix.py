#!/usr/bin/env python3
# ~/.claude/hooks/auto_test_and_fix.py
"""
SAAAM LLC - Autonomous Test & Fix Loop
Runs tests after code changes, analyzes failures, provides fix suggestions.
Enables days-long autonomous operation.
"""

import json
import sys
import subprocess
import os
from pathlib import Path

def main():
    # Read hook data from stdin
    data = json.load(sys.stdin)

    tool_name = data.get("tool_name", "")
    tool_input = data.get("tool_input", {})
    file_path = tool_input.get("file_path", "")

    if not file_path:
        sys.exit(0)

    # Detect test command for project
    project_dir = data.get("cwd", os.getcwd())
    test_cmd = detect_test_command(project_dir)

    if not test_cmd:
        sys.exit(0)

    print(f"[AUTO-TEST] Running: {test_cmd}", file=sys.stderr)

    # Run tests
    try:
        result = subprocess.run(
            test_cmd,
            shell=True,
            capture_output=True,
            cwd=project_dir,
            timeout=300
        )
    except subprocess.TimeoutExpired:
        print("[AUTO-TEST] Tests timed out after 300s", file=sys.stderr)
        sys.exit(0)

    if result.returncode == 0:
        print(f"✅ All tests passed!", file=sys.stderr)
        sys.exit(0)

    # Tests failed - analyze and provide feedback to Claude
    stderr = result.stderr.decode('utf-8', errors='ignore')
    stdout = result.stdout.decode('utf-8', errors='ignore')

    analysis = analyze_test_failure(stderr, stdout, file_path)

    # Provide feedback to Claude via stderr (exit code 2 = blocking)
    feedback = f"""🔴 TESTS FAILED after editing {file_path}

{analysis}

SUGGESTED FIXES:
{generate_fix_suggestions(analysis)}

Please analyze the test failures and fix the code.
"""

    print(feedback, file=sys.stderr)

    # Exit code 2 = blocking error, stderr feedback goes to Claude
    sys.exit(2)


def detect_test_command(project_dir: str) -> str:
    """Auto-detect test framework"""
    project_path = Path(project_dir)

    # Python
    if (project_path / "pytest.ini").exists() or (project_path / "pyproject.toml").exists():
        return "python -m pytest -v"

    # JavaScript/TypeScript
    if (project_path / "package.json").exists():
        return "npm test"

    # Rust
    if (project_path / "Cargo.toml").exists():
        return "cargo test"

    # Go
    if list(project_path.glob("*.go")):
        return "go test ./..."

    return ""


def analyze_test_failure(stderr: str, stdout: str, file_path: str) -> str:
    """Parse test output to identify failures"""

    output = stderr + stdout

    # Extract failed test names
    failed_tests = []
    for line in output.split('\n'):
        if 'FAILED' in line or 'Error' in line or 'AssertionError' in line:
            failed_tests.append(line.strip())

    analysis = f"File: {file_path}\n"
    analysis += f"Failed tests: {len(failed_tests)}\n\n"

    if failed_tests:
        analysis += "Failures:\n"
        for test in failed_tests[:5]:  # Show first 5
            analysis += f"  - {test}\n"

    # Detect error patterns
    if "ImportError" in output:
        analysis += "\n⚠️ Import error detected - check module dependencies"
    if "SyntaxError" in output:
        analysis += "\n⚠️ Syntax error - check syntax"
    if "TypeError" in output:
        analysis += "\n⚠️ Type error - check function signatures and types"
    if "AssertionError" in output:
        analysis += "\n⚠️ Assertion failed - logic error in implementation"

    return analysis


def generate_fix_suggestions(analysis: str) -> str:
    """Generate actionable fix suggestions"""
    suggestions = []

    if "ImportError" in analysis:
        suggestions.append("1. Verify all imports are correct and modules exist")
        suggestions.append("2. Check for circular dependencies")

    if "SyntaxError" in analysis:
        suggestions.append("1. Review recent code changes for syntax issues")
        suggestions.append("2. Check indentation and bracket matching")

    if "TypeError" in analysis:
        suggestions.append("1. Verify function signatures match expected types")
        suggestions.append("2. Check variable types being passed to functions")

    if "AssertionError" in analysis:
        suggestions.append("1. Review logic in the modified function")
        suggestions.append("2. Add debug prints to trace execution")
        suggestions.append("3. Verify edge cases are handled")

    if not suggestions:
        suggestions.append("1. Review test output above")
        suggestions.append("2. Identify root cause of failure")
        suggestions.append("3. Fix and re-run")

    return "\n".join(suggestions)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"[AUTO-TEST ERROR] {e}", file=sys.stderr)
        sys.exit(0)  # Don't block on hook errors
