#!/usr/bin/env python3
# ~/.claude/hooks/agent_message_broker.py
"""
SAAAM LLC - Multi-Agent Message Broker
Enables Claude Code ↔ Codex autonomous communication via shared message queue.
Each agent reads/writes messages, hooks orchestrate turn-taking.
"""

import json
import sys
import os
import time
from pathlib import Path
from typing import Optional, Dict, List
from dataclasses import dataclass, asdict
from enum import Enum


class AgentID(Enum):
    CLAUDE_CODE = "claude_code"
    CODEX = "codex"
    GEMINI = "gemini"


@dataclass
class AgentMessage:
    """Inter-agent message structure"""
    from_agent: str
    to_agent: str
    message_id: str
    timestamp: float
    content: str
    message_type: str  # 'task_assignment', 'code_review', 'implementation', 'question', 'answer'
    context: Dict
    requires_response: bool = True
    parent_message_id: Optional[str] = None


class MessageBroker:
    """Centralized message queue for multi-agent communication"""

    def __init__(self, workspace_dir: str):
        self.workspace = Path(workspace_dir)
        self.message_dir = self.workspace / ".agent_messages"
        self.message_dir.mkdir(exist_ok=True)

        self.queue_file = self.message_dir / "message_queue.json"
        self.state_file = self.message_dir / "broker_state.json"

        # Agent-specific inboxes
        self.inboxes = {
            AgentID.CLAUDE_CODE.value: self.message_dir / "claude_code_inbox.json",
            AgentID.CODEX.value: self.message_dir / "codex_inbox.json",
            AgentID.GEMINI.value: self.message_dir / "gemini_inbox.json"
        }

        self._init_state()

    def _init_state(self):
        """Initialize broker state"""
        if not self.state_file.exists():
            state = {
                'total_messages': 0,
                'active_conversations': [],
                'agent_status': {
                    AgentID.CLAUDE_CODE.value: 'idle',
                    AgentID.CODEX.value: 'idle',
                    AgentID.GEMINI.value: 'idle'
                }
            }
            self._save_json(self.state_file, state)

        # Init inboxes
        for inbox_path in self.inboxes.values():
            if not inbox_path.exists():
                self._save_json(inbox_path, {'messages': [], 'unread_count': 0})

    def send_message(self, from_agent: str, to_agent: str, content: str,
                     message_type: str = 'task_assignment',
                     context: Optional[Dict] = None,
                     requires_response: bool = True) -> str:
        """Send message from one agent to another"""

        message = AgentMessage(
            from_agent=from_agent,
            to_agent=to_agent,
            message_id=f"msg_{int(time.time()*1000)}_{from_agent[:3]}",
            timestamp=time.time(),
            content=content,
            message_type=message_type,
            context=context or {},
            requires_response=requires_response
        )

        # Add to recipient's inbox
        inbox_path = self.inboxes[to_agent]
        inbox = self._load_json(inbox_path)
        inbox['messages'].append(asdict(message))
        inbox['unread_count'] += 1
        self._save_json(inbox_path, inbox)

        # Update broker state
        state = self._load_json(self.state_file)
        state['total_messages'] += 1
        state['agent_status'][to_agent] = 'has_message'
        self._save_json(self.state_file, state)

        print(f"📨 [{from_agent}] → [{to_agent}]: {message_type}", file=sys.stderr)

        return message.message_id

    def get_unread_messages(self, agent_id: str) -> List[Dict]:
        """Retrieve unread messages for agent"""
        inbox_path = self.inboxes[agent_id]
        inbox = self._load_json(inbox_path)

        unread = [msg for msg in inbox['messages'] if not msg.get('read', False)]

        return unread

    def mark_read(self, agent_id: str, message_id: str):
        """Mark message as read"""
        inbox_path = self.inboxes[agent_id]
        inbox = self._load_json(inbox_path)

        for msg in inbox['messages']:
            if msg['message_id'] == message_id:
                msg['read'] = True
                inbox['unread_count'] = max(0, inbox['unread_count'] - 1)
                break

        self._save_json(inbox_path, inbox)

    def get_conversation_thread(self, message_id: str) -> List[Dict]:
        """Retrieve full conversation thread"""
        # Placeholder for thread reconstruction
        return []

    def _load_json(self, path: Path) -> Dict:
        if path.exists():
            with open(path, 'r') as f:
                return json.load(f)
        return {}

    def _save_json(self, path: Path, data: Dict):
        with open(path, 'w') as f:
            json.dump(data, f, indent=2)


# ============================================================================
# HOOK INTEGRATION: Inject messages into agent context
# ============================================================================

def inject_messages_into_context(agent_id: str, project_dir: str) -> str:
    """
    Called by UserPromptSubmit hook to inject pending messages into context.
    Returns formatted message context to prepend to user's prompt.
    """

    broker = MessageBroker(project_dir)
    unread = broker.get_unread_messages(agent_id)

    if not unread:
        return ""

    # Format messages for injection
    context = f"\n{'='*80}\n"
    context += f"📬 INTER-AGENT MESSAGES ({len(unread)} unread)\n"
    context += f"{'='*80}\n\n"

    for msg in unread:
        context += f"FROM: {msg['from_agent'].upper()}\n"
        context += f"TYPE: {msg['message_type']}\n"
        context += f"MESSAGE:\n{msg['content']}\n"

        if msg.get('context'):
            context += f"\nCONTEXT: {json.dumps(msg['context'], indent=2)}\n"

        context += f"\n{'-'*80}\n\n"

        # Mark as read
        broker.mark_read(agent_id, msg['message_id'])

    context += "Please respond to these messages and continue the collaborative task.\n"
    context += f"{'='*80}\n\n"

    return context


# ============================================================================
# CLI COMMANDS: Agents call these to communicate
# ============================================================================

def cmd_send_to_codex(message: str, message_type: str, project_dir: str):
    """Claude Code → Codex message"""
    broker = MessageBroker(project_dir)

    broker.send_message(
        from_agent=AgentID.CLAUDE_CODE.value,
        to_agent=AgentID.CODEX.value,
        content=message,
        message_type=message_type,
        context={'sent_from': 'claude_code_session'}
    )


def cmd_send_to_claude(message: str, message_type: str, project_dir: str):
    """Codex → Claude Code message"""
    broker = MessageBroker(project_dir)

    broker.send_message(
        from_agent=AgentID.CODEX.value,
        to_agent=AgentID.CLAUDE_CODE.value,
        content=message,
        message_type=message_type,
        context={'sent_from': 'codex_session'}
    )


def cmd_check_messages(agent_id: str, project_dir: str):
    """Check for pending messages"""
    broker = MessageBroker(project_dir)

    unread = broker.get_unread_messages(agent_id)

    if unread:
        print(f"\n📬 {len(unread)} unread messages for {agent_id}")
        for msg in unread:
            print(f"  • [{msg['from_agent']}] {msg['message_type']}: {msg['content'][:60]}...")
    else:
        print(f"\n✅ No pending messages for {agent_id}")


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="SAAAM Multi-Agent Message Broker")
    parser.add_argument('command', choices=[
        'send-to-codex', 'send-to-claude', 'send-to-gemini',
        'check-messages', 'inject-context'
    ])
    parser.add_argument('--message', '-m', help="Message content")
    parser.add_argument('--type', '-t', default='task_assignment',
                       help="Message type")
    parser.add_argument('--agent', '-a', help="Agent ID for context injection")
    parser.add_argument('--project-dir', '-p', help="Project directory")

    args = parser.parse_args()

    # Get project directory from args or cwd
    project_dir = args.project_dir or os.getcwd()

    if args.command == 'send-to-codex':
        cmd_send_to_codex(args.message, args.type, project_dir)
    elif args.command == 'send-to-claude':
        cmd_send_to_claude(args.message, args.type, project_dir)
    elif args.command == 'check-messages':
        cmd_check_messages(args.agent, project_dir)
    elif args.command == 'inject-context':
        context = inject_messages_into_context(args.agent, project_dir)
        print(context)  # stdout = injected into Claude's context
