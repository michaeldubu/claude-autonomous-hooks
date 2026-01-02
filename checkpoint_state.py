#!/usr/bin/env python3
# ~/.claude/hooks/checkpoint_state.py
"""
SAAAM LLC - Session State Persistence
Checkpoint progress for multi-day autonomous operation.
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

    # Create checkpoint
    checkpoint = {
        "timestamp": time.time(),
        "datetime": datetime.now().isoformat(),
        "tool_name": data.get("tool_name"),
        "tool_input": data.get("tool_input", {}),
        "file_modified": data.get("tool_input", {}).get("file_path"),
        "session_metrics": load_session_metrics(project_dir)
    }

    # Save checkpoint
    checkpoint_file = checkpoint_dir / f"checkpoint_{int(time.time())}.json"
    with open(checkpoint_file, 'w') as f:
        json.dump(checkpoint, f, indent=2)

    # Keep only last 100 checkpoints
    cleanup_old_checkpoints(checkpoint_dir, keep=100)

    print(f"💾 Checkpoint saved: {checkpoint_file.name}", file=sys.stderr)


def load_session_metrics(project_dir: str) -> dict:
    """Load current session metrics"""
    metrics_file = Path(project_dir) / ".claude_checkpoints" / "session_metrics.json"

    if metrics_file.exists():
        with open(metrics_file, 'r') as f:
            return json.load(f)

    return {
        "files_modified": 0,
        "tests_run": 0,
        "failures_fixed": 0,
        "session_start": time.time()
    }


def cleanup_old_checkpoints(checkpoint_dir: Path, keep: int = 100):
    """Keep only the N most recent checkpoints"""
    checkpoints = sorted(checkpoint_dir.glob("checkpoint_*.json"))

    if len(checkpoints) > keep:
        for old_checkpoint in checkpoints[:-keep]:
            old_checkpoint.unlink()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"[CHECKPOINT ERROR] {e}", file=sys.stderr)
    sys.exit(0)
