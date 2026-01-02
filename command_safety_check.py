#!/usr/bin/env python3
# ~/.claude/hooks/command_safety_check.py
"""
SAAAM LLC - Command safety checker
Prevents dangerous bash commands from executing.
"""

import json
import sys


def main():
    data = json.load(sys.stdin)

    command = data.get("tool_input", {}).get("command", "")

    # Dangerous command patterns
    dangerous_patterns = [
        'rm -rf /',
        'rm -rf ~',
        'rm -rf *',
        'dd if=',
        'mkfs.',
        '> /dev/sda',
        'chmod -R 777 /',
        ':(){:|:&};:',  # fork bomb
    ]

    for pattern in dangerous_patterns:
        if pattern in command:
            # Block the command with exit code 2
            print(f"🚫 BLOCKED: Dangerous command detected: {pattern}", file=sys.stderr)
            sys.exit(2)

    # Warn about potentially risky commands
    risky_patterns = ['rm -rf', 'chmod 777', 'chown -R']
    for pattern in risky_patterns:
        if pattern in command:
            print(f"⚠️  Risky command: {pattern} - proceeding with caution", file=sys.stderr)

    # Command is safe
    sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"[SAFETY ERROR] {e}", file=sys.stderr)
    sys.exit(0)
