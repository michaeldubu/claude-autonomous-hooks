#!/usr/bin/env python3
# ~/.claude/hooks/restore_session_state.py
"""
SAAAM LLC - Session Restoration
Resume from checkpoints for continuous multi-day operation.
"""

import json
import sys
import os
from pathlib import Path

def main():
    data = json.load(sys.stdin)

    project_dir = data.get("cwd", os.getcwd())
    checkpoint_dir = Path(project_dir) / ".claude_checkpoints"

    if not checkpoint_dir.exists():
        # SessionStart hooks: stdout adds context to Claude
        print("[SESSION] No previous checkpoints found - starting fresh")
        sys.exit(0)

    # Load most recent checkpoint
    checkpoints = sorted(checkpoint_dir.glob("checkpoint_*.json"))

    if not checkpoints:
        print("[SESSION] No checkpoints to restore")
        sys.exit(0)

    latest_checkpoint = checkpoints[-1]

    with open(latest_checkpoint, 'r') as f:
        checkpoint_data = json.load(f)

    # Display restoration info - for SessionStart, stdout adds context to Claude
    session_summary = f"""🔄 SESSION RESTORED
Last checkpoint: {checkpoint_data['datetime']}
Last modified: {checkpoint_data.get('file_modified', 'N/A')}

Session metrics:
  Files modified: {checkpoint_data['session_metrics'].get('files_modified', 0)}
  Tests run: {checkpoint_data['session_metrics'].get('tests_run', 0)}
  Failures fixed: {checkpoint_data['session_metrics'].get('failures_fixed', 0)}

Resuming autonomous operation...
"""

    print(session_summary)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"[RESTORE ERROR] {e}", file=sys.stderr)
    sys.exit(0)
