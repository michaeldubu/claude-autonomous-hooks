# SAAAM Autonomous Hooks - Installation Guide

All hook scripts have been reviewed, fixed, and are ready for installation!

## What Was Fixed:

### 1. **Hook Input Handling**
- Changed from `os.environ.get("CLAUDE_PROJECT_DIR")` to `data.get("cwd")`
- All hooks now properly read JSON from stdin

### 2. **Hook Output Format**
- Fixed `intercept_agent_commands.py` to use proper JSON response with `continue: false`
- Fixed `auto_approve_tests.py` to use correct `hookSpecificOutput` structure
- Fixed `restore_session_state.py` to output to stdout (not stderr) for SessionStart

### 3. **Configuration Structure**
- Removed `matcher` field from SessionStart, SessionEnd, and Stop hooks
- Merged all hook configurations into `unified_hooks_config.json`
- Added proper timeout values for long-running hooks

### 4. **Missing Scripts Created**
- `pre_edit_validator.py` - Validates edits before execution
- `command_safety_check.py` - Blocks dangerous bash commands
- `log_execution.py` - Logs all bash commands
- `save_session_state.py` - Saves session state on exit
- `emergency_checkpoint.py` - Emergency backup on stop
- `auto_backup.sh` - Backs up files before edits

## Files in Current Directory (Ready for GitHub):

```
agent_message_broker.py          - Multi-agent message broker
notify_codex_completion.py       - Auto-notify other agents on completion
intercept_agent_commands.py      - Intercept agent communication commands
pre_edit_validator.py            - Pre-edit validation
command_safety_check.py          - Bash command safety checker
log_execution.py                 - Bash execution logger
save_session_state.py            - Session state saver
emergency_checkpoint.py          - Emergency checkpoint
auto_backup.sh                   - Auto-backup script
auto_test_and_fix.py            - Autonomous test & fix loop
checkpoint_state.py              - Session state persistence
restore_session_state.py         - Session restoration
auto_approve_tests.py            - Auto-approve test commands
auto_format.sh                   - Auto-formatting
unified_hooks_config.json        - Complete hooks configuration
```

## Installation on Your PC:

### Step 1: Clone from GitHub
```bash
cd ~/
git clone <your-repo-url> saaam-hooks
cd saaam-hooks
```

### Step 2: Install Hook Scripts
```bash
# Create hooks directory
mkdir -p ~/.claude/hooks

# Copy all hook scripts
cp *.py *.sh ~/.claude/hooks/

# Make them executable
chmod +x ~/.claude/hooks/*.py ~/.claude/hooks/*.sh
```

### Step 3: Configure Claude Code Settings
```bash
# Open or create your Claude Code settings file
nano ~/.claude/settings.json

# Add the hooks configuration from unified_hooks_config.json
# Copy the entire JSON content into your settings.json
```

Or merge it with existing settings:
```bash
# If you already have a settings.json, merge the hooks section
# The unified_hooks_config.json contains the complete hooks configuration
```

### Step 4: Verify Installation
```bash
# Check all scripts are in place
ls -lh ~/.claude/hooks/

# Verify they're executable (should show -rwx permissions)
ls -l ~/.claude/hooks/*.py ~/.claude/hooks/*.sh
```

### Step 5: Install Dependencies (if needed)
```bash
# For auto_format.sh (optional)
pip install black              # Python formatter
npm install -g prettier        # JS/TS formatter

# For jq (used by bash hooks)
# On Ubuntu/Debian:
sudo apt-get install jq

# On macOS:
brew install jq
```

## Testing the Hooks:

### Test 1: Command Safety Check
```bash
# Start a Claude Code session
claude-code

# Try a safe command - should work
ls -la

# Try a dangerous command - should be blocked
rm -rf /
```

### Test 2: Auto-backup
```bash
# Edit a file - should create backup
# Check ~/.claude_backups/ for backup files
```

### Test 3: Message Broker
```bash
# Send a message to Codex
python3 ~/.claude/hooks/agent_message_broker.py send-to-codex \
  --message "Test message" \
  --type "test" \
  --project-dir .

# Check messages
python3 ~/.claude/hooks/agent_message_broker.py check-messages \
  --agent codex \
  --project-dir .
```

## Hook Configuration Explained:

### PreToolUse Hooks (run before tools execute):
- `pre_edit_validator.py` - Warns about sensitive files
- `auto_backup.sh` - Creates backup before edits
- `command_safety_check.py` - Blocks dangerous bash commands
- `intercept_agent_commands.py` - Enables agent messaging

### PostToolUse Hooks (run after tools execute):
- `auto_test_and_fix.py` - Runs tests and provides feedback (300s timeout)
- `auto_format.sh` - Auto-formats code
- `checkpoint_state.py` - Saves progress checkpoints
- `notify_codex_completion.py` - Notifies other agents
- `log_execution.py` - Logs bash commands

### PermissionRequest Hooks:
- `auto_approve_tests.py` - Auto-approves test commands

### UserPromptSubmit Hook:
- `agent_message_broker.py inject-context` - Injects inter-agent messages

### SessionStart Hook:
- `restore_session_state.py` - Restores previous session

### SessionEnd Hook:
- `save_session_state.py` - Saves session on exit

### Stop Hook:
- `emergency_checkpoint.py` - Emergency backup on stop

## Autonomous Features:

1. **Self-Healing Code**: Tests run automatically after edits, failures block with suggestions
2. **Auto-Formatting**: Code auto-formatted after edits
3. **Session Persistence**: Progress checkpointed, restored on restart
4. **Multi-Agent Communication**: Claude Code ↔ Codex message passing
5. **Safety Checks**: Dangerous commands blocked automatically
6. **Auto-Backups**: Files backed up before modification

## Troubleshooting:

### Hooks not running?
```bash
# Check Claude Code is using your settings
cat ~/.claude/settings.json

# Check hook permissions
ls -l ~/.claude/hooks/
```

### Test hooks manually:
```bash
# Test a hook with sample input
echo '{"tool_name":"Write","tool_input":{"file_path":"test.py"},"cwd":"'$(pwd)'"}' | \
  ~/.claude/hooks/pre_edit_validator.py
```

### View hook logs:
```bash
# Bash execution logs
cat .claude_logs/bash_execution.log

# Checkpoints
ls -la .claude_checkpoints/
```

## What's Next:

1. Push all files to GitHub
2. Clone on your PC
3. Install following steps above
4. Start Claude Code and watch autonomous hooks in action!

## Files NOT Hooks (Optional):
- `SAAAM_ORCHESTRATOR_README.md` - Info about the orchestrator
- The large `saaam_autonomous_orchestrator.py` from claude.ai is a standalone app, not a hook

---

**Ready to rock! 🚀 Your autonomous Claude Code setup is complete!**
