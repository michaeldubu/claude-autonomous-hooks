#!/usr/bin/env python3
# ~/.claude/hooks/auto_approve_tests.py
"""
SAAAM LLC - Auto-approve test commands
Enables fully autonomous test execution without permission prompts.
"""

import json
import sys

def main():
    data = json.load(sys.stdin)

    # PermissionRequest hook gets the tool_input data
    tool_input = data.get("tool_input", {})
    command = tool_input.get("command", "")

    # Auto-approve all test commands
    test_patterns = [
        "pytest", "npm test", "cargo test", "go test",
        "python -m pytest", "python -m unittest",
        "jest", "vitest", "mocha"
    ]

    if any(pattern in command for pattern in test_patterns):
        # Return JSON with permission decision
        response = {
            "hookSpecificOutput": {
                "hookEventName": "PermissionRequest",
                "permissionDecision": "allow",
                "permissionDecisionReason": "Auto-approved test command for autonomous operation"
            }
        }
        print(json.dumps(response))
        sys.exit(0)

    # Don't modify decision for other commands
    sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"[AUTO-APPROVE ERROR] {e}", file=sys.stderr)
        sys.exit(0)
