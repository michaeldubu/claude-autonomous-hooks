#!/usr/bin/env python3
# ~/.claude/hooks/log_execution.py
"""
SAAAM LLC - Bash execution logger
Logs all bash commands for audit trail.
"""

import json
import sys
import os
import time
from pathlib import Path
from datetime import datetime


def main():
    data = json.load(sys.stdin)

    command = data.get("tool_input", {}).get("command", "")
    project_dir = data.get("cwd", os.getcwd())

    if not command:
        sys.exit(0)

    # Create log directory
    log_dir = Path(project_dir) / ".claude_logs"
    log_dir.mkdir(exist_ok=True)

    # Log file
    log_file = log_dir / "bash_execution.log"

    # Create log entry
    timestamp = datetime.now().isoformat()
    log_entry = f"[{timestamp}] {command}\n"

    # Append to log file
    with open(log_file, 'a') as f:
        f.write(log_entry)

    print(f"[LOG] Command logged to {log_file}", file=sys.stderr)
    sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"[LOG ERROR] {e}", file=sys.stderr)
    sys.exit(0)
