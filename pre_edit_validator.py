#!/usr/bin/env python3
# ~/.claude/hooks/pre_edit_validator.py
"""
SAAAM LLC - Pre-edit validation
Validates edit operations before execution to prevent common mistakes.
"""

import json
import sys
import os
from pathlib import Path


def main():
    data = json.load(sys.stdin)

    tool_input = data.get("tool_input", {})
    file_path = tool_input.get("file_path", "")

    if not file_path:
        sys.exit(0)

    # Check for sensitive files
    sensitive_patterns = [
        '.env', 'credentials', 'secrets', 'private_key',
        'id_rsa', '.pem', 'password', 'token.pickle'
    ]

    file_lower = file_path.lower()
    if any(pattern in file_lower for pattern in sensitive_patterns):
        warning = f"""
⚠️  WARNING: Editing potentially sensitive file: {file_path}

This file may contain credentials or secrets.
Please review the changes carefully before committing.
"""
        print(warning, file=sys.stderr)

    # Check if file exists for Write operations
    tool_name = data.get("tool_name", "")
    if tool_name == "Write" and Path(file_path).exists():
        print(f"[VALIDATOR] Write operation will overwrite existing file: {file_path}", file=sys.stderr)

    # All validations passed
    sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"[VALIDATOR ERROR] {e}", file=sys.stderr)
    sys.exit(0)
