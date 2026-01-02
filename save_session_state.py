#!/usr/bin/env python3
# ~/.claude/hooks/save_session_state.py
"""
SAAAM LLC - Session state saver
Saves session state on session end for future restoration.
"""

import json
import sys
import os
import time
from pathlib import Path
from datetime import datetime


def main():
    data = json.load(sys.stdin)

    project_dir = data.get("cwd", os.getcwd())
    checkpoint_dir = Path(project_dir) / ".claude_checkpoints"
    checkpoint_dir.mkdir(exist_ok=True)

    # Load current session metrics
    metrics_file = checkpoint_dir / "session_metrics.json"
    if metrics_file.exists():
        with open(metrics_file, 'r') as f:
            metrics = json.load(f)
    else:
        metrics = {
            "files_modified": 0,
            "tests_run": 0,
            "failures_fixed": 0,
            "session_start": time.time()
        }

    # Save final session state
    session_end_file = checkpoint_dir / "session_end.json"
    end_state = {
        "end_time": time.time(),
        "end_datetime": datetime.now().isoformat(),
        "session_metrics": metrics,
        "session_duration": time.time() - metrics.get("session_start", time.time())
    }

    with open(session_end_file, 'w') as f:
        json.dump(end_state, f, indent=2)

    print(f"💾 Session state saved to {session_end_file}", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"[SAVE ERROR] {e}", file=sys.stderr)
    sys.exit(0)
