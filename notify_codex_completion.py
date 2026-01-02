#!/usr/bin/env python3
# ~/.claude/hooks/notify_codex_completion.py
"""
Auto-notify Codex when Claude Code completes significant work.
Enables autonomous handoff between agents.
"""

import json
import sys
import os
from pathlib import Path

# Import broker
sys.path.insert(0, str(Path.home() / '.claude/hooks'))
from agent_message_broker import MessageBroker, AgentID

def main():
    data = json.load(sys.stdin)

    tool_name = data.get("tool_name", "")
    tool_input = data.get("tool_input", {})
    file_path = tool_input.get("file_path", "")

    # Detect significant completions worthy of handoff
    if not file_path:
        sys.exit(0)

    project_dir = data.get("cwd", os.getcwd())

    # Check if this is a major component completion
    completion_patterns = [
        '_complete.py', '_finished.py', 'main.py',
        'index.ts', 'App.tsx', 'server.py'
    ]

    is_major_completion = any(pattern in file_path for pattern in completion_patterns)

    if is_major_completion:
        broker = MessageBroker(project_dir)

        # Send handoff message to Codex
        message = f"""
🎯 COMPONENT COMPLETION HANDOFF

File: {file_path}
Status: Implementation complete

NEXT STEPS FOR CODEX:
1. Review implementation for optimization opportunities
2. Add comprehensive test coverage
3. Benchmark performance
4. Identify edge cases

Please proceed with autonomous testing and optimization.
"""

        broker.send_message(
            from_agent=AgentID.CLAUDE_CODE.value,
            to_agent=AgentID.CODEX.value,
            content=message,
            message_type='handoff',
            context={
                'file_path': file_path,
                'completion_stage': 'implementation'
            },
            requires_response=True
        )

        print(f"🤝 Handed off to Codex: {file_path}", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"[NOTIFY ERROR] {e}", file=sys.stderr)
    sys.exit(0)
