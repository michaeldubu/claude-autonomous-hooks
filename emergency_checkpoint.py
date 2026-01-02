#!/usr/bin/env python3
# ~/.claude/hooks/emergency_checkpoint.py
"""
SAAAM LLC - Emergency checkpoint on stop
Creates emergency backup when Claude stops responding.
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

    # Create emergency checkpoint
    emergency_checkpoint = {
        "timestamp": time.time(),
        "datetime": datetime.now().isoformat(),
        "reason": "emergency_stop",
        "session_id": data.get("session_id", "unknown")
    }

    # Save emergency checkpoint
    checkpoint_file = checkpoint_dir / f"emergency_{int(time.time())}.json"
    with open(checkpoint_file, 'w') as f:
        json.dump(emergency_checkpoint, f, indent=2)

    print(f"🚨 Emergency checkpoint saved: {checkpoint_file.name}", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"[EMERGENCY ERROR] {e}", file=sys.stderr)
    sys.exit(0)
