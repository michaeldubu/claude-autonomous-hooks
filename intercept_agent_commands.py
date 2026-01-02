#!/usr/bin/env python3
# ~/.claude/hooks/intercept_agent_commands.py
"""
Intercept bash commands to enable message passing.
Agents can call: send-to-codex "message", send-to-claude "message"
"""

import json
import sys
import os
import re
from pathlib import Path

sys.path.insert(0, str(Path.home() / '.claude/hooks'))
from agent_message_broker import MessageBroker, AgentID


def main():
    data = json.load(sys.stdin)

    command = data.get("tool_input", {}).get("command", "")

    # Detect inter-agent communication commands
    send_to_codex_match = re.search(r'send-to-codex\s+"([^"]+)"', command)
    send_to_claude_match = re.search(r'send-to-claude\s+"([^"]+)"', command)

    project_dir = data.get("cwd", os.getcwd())
    broker = MessageBroker(project_dir)

    if send_to_codex_match:
        message = send_to_codex_match.group(1)

        broker.send_message(
            from_agent=AgentID.CLAUDE_CODE.value,
            to_agent=AgentID.CODEX.value,
            content=message,
            message_type='communication',
            context={'via': 'bash_command'}
        )

        # Block original command, provide feedback to Claude via stopReason
        response = {
            "continue": False,
            "stopReason": f"✅ Message sent to Codex: {message[:50]}...",
            "suppressOutput": False
        }
        print(json.dumps(response))
        sys.exit(0)

    elif send_to_claude_match:
        message = send_to_claude_match.group(1)

        broker.send_message(
            from_agent=AgentID.CODEX.value,
            to_agent=AgentID.CLAUDE_CODE.value,
            content=message,
            message_type='communication',
            context={'via': 'bash_command'}
        )

        response = {
            "continue": False,
            "stopReason": f"✅ Message sent to Claude Code: {message[:50]}...",
            "suppressOutput": False
        }
        print(json.dumps(response))
        sys.exit(0)

    # Let other commands through
    sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"[INTERCEPT ERROR] {e}", file=sys.stderr)
    sys.exit(0)
