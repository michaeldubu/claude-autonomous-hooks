```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Edit|Write|MultiEdit",
        "hooks": [
          {
            "type": "command",
            "command": "~/.claude/hooks/pre_edit_validator.py",
            "timeout": 1000000
          },
          {
            "type": "command", 
            "command": "~/.claude/hooks/auto_backup.sh"
          }
        ]
      },
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "~/.claude/hooks/command_safety_check.py"
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Edit|Write|MultiEdit",
        "hooks": [
          {
            "type": "command",
            "command": "~/.claude/hooks/auto_test_and_fix.py"
          },
          {
            "type": "command",
            "command": "~/.claude/hooks/auto_format.sh"
          },
          {
            "type": "command",
            "command": "~/.claude/hooks/checkpoint_state.py"
          }
        ]
      },
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "~/.claude/hooks/log_execution.py"
          }
        ]
      }
    ],
    "PermissionRequest": [
      {
        "matcher": "pytest|npm test|cargo test|go test",
        "hooks": [
          {
            "type": "command",
            "command": "~/.claude/hooks/auto_approve_tests.py"
          }
        ]
      }
    ],
    "SessionStart": [
      {
        "matcher": "",
        "hooks": [
          {
            "type": "command",
            "command": "~/.claude/hooks/restore_session_state.py"
          }
        ]
      }
    ],
    "SessionEnd": [
      {
        "matcher": "",
        "hooks": [
          {
            "type": "command",
            "command": "~/.claude/hooks/save_session_state.py"
          }
        ]
      }
    ],
    "Stop": [
      {
        "matcher": "",
        "hooks": [
          {
            "type": "command",
            "command": "~/.claude/hooks/emergency_checkpoint.py"
          }
        ]
      }
    ]
  }
]

```python
#!/usr/bin/env python3
# ~/.claude/hooks/auto_test_and_fix.py
"""
SAAAM LLC - Autonomous Test & Fix Loop
Runs tests after code changes, analyzes failures, provides fix suggestions.
Enables days-long autonomous operation.
"""

import json
import sys
import subprocess
import os
from pathlib import Path

def main():
    # Read hook data from stdin
    data = json.load(sys.stdin)
    
    tool_name = data.get("tool_name", "")
    tool_input = data.get("tool_input", {})
    file_path = tool_input.get("file_path", "")
    
    if not file_path:
        sys.exit(0)
    
    # Detect test command for project
    project_dir = os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())
    test_cmd = detect_test_command(project_dir)
    
    if not test_cmd:
        sys.exit(0)
    
    print(f"[AUTO-TEST] Running: {test_cmd}", file=sys.stderr)
    
    # Run tests
    result = subprocess.run(
        test_cmd,
        shell=True,
        capture_output=True,
        cwd=project_dir,
        timeout=300
    )
    
    if result.returncode == 0:
        print(f"✅ All tests passed!", file=sys.stderr)
        sys.exit(0)
    
    # Tests failed - analyze and provide feedback to Claude
    stderr = result.stderr.decode('utf-8', errors='ignore')
    stdout = result.stdout.decode('utf-8', errors='ignore')
    
    analysis = analyze_test_failure(stderr, stdout, file_path)
    
    # Provide feedback to Claude
    feedback = f"""
🔴 TESTS FAILED after editing {file_path}

{analysis}

SUGGESTED FIXES:
{generate_fix_suggestions(analysis)}

Please analyze the test failures and fix the code.
"""
    
    print(feedback, file=sys.stderr)
    
    # Exit code 2 = blocking error, feedback goes to Claude
    sys.exit(2)


def detect_test_command(project_dir: str) -> str:
    """Auto-detect test framework"""
    project_path = Path(project_dir)
    
    # Python
    if (project_path / "pytest.ini").exists() or (project_path / "pyproject.toml").exists():
        return "python -m pytest -v"
    
    # JavaScript/TypeScript
    if (project_path / "package.json").exists():
        return "npm test"
    
    # Rust
    if (project_path / "Cargo.toml").exists():
        return "cargo test"
    
    # Go
    if list(project_path.glob("*.go")):
        return "go test ./..."
    
    return ""


def analyze_test_failure(stderr: str, stdout: str, file_path: str) -> str:
    """Parse test output to identify failures"""
    
    output = stderr + stdout
    
    # Extract failed test names
    failed_tests = []
    for line in output.split('\n'):
        if 'FAILED' in line or 'Error' in line or 'AssertionError' in line:
            failed_tests.append(line.strip())
    
    analysis = f"File: {file_path}\n"
    analysis += f"Failed tests: {len(failed_tests)}\n\n"
    
    if failed_tests:
        analysis += "Failures:\n"
        for test in failed_tests[:5]:  # Show first 5
            analysis += f"  - {test}\n"
    
    # Detect error patterns
    if "ImportError" in output:
        analysis += "\n⚠️ Import error detected - check module dependencies"
    if "SyntaxError" in output:
        analysis += "\n⚠️ Syntax error - check Python syntax"
    if "TypeError" in output:
        analysis += "\n⚠️ Type error - check function signatures and types"
    if "AssertionError" in output:
        analysis += "\n⚠️ Assertion failed - logic error in implementation"
    
    return analysis


def generate_fix_suggestions(analysis: str) -> str:
    """Generate actionable fix suggestions"""
    suggestions = []
    
    if "ImportError" in analysis:
        suggestions.append("1. Verify all imports are correct and modules exist")
        suggestions.append("2. Check for circular dependencies")
    
    if "SyntaxError" in analysis:
        suggestions.append("1. Review recent code changes for syntax issues")
        suggestions.append("2. Check indentation and bracket matching")
    
    if "TypeError" in analysis:
        suggestions.append("1. Verify function signatures match expected types")
        suggestions.append("2. Check variable types being passed to functions")
    
    if "AssertionError" in analysis:
        suggestions.append("1. Review logic in the modified function")
        suggestions.append("2. Add debug prints to trace execution")
        suggestions.append("3. Verify edge cases are handled")
    
    if not suggestions:
        suggestions.append("1. Review test output above")
        suggestions.append("2. Identify root cause of failure")
        suggestions.append("3. Fix and re-run")
    
    return "\n".join(suggestions)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"[AUTO-TEST ERROR] {e}", file=sys.stderr)
        sys.exit(0)  # Don't block on hook errors
```

```python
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
    
    project_dir = os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())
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
```

```python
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
    
    project_dir = os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())
    checkpoint_dir = Path(project_dir) / ".claude_checkpoints"
    
    if not checkpoint_dir.exists():
        print("[SESSION] No previous checkpoints found - starting fresh", file=sys.stderr)
        sys.exit(0)
    
    # Load most recent checkpoint
    checkpoints = sorted(checkpoint_dir.glob("checkpoint_*.json"))
    
    if not checkpoints:
        print("[SESSION] No checkpoints to restore", file=sys.stderr)
        sys.exit(0)
    
    latest_checkpoint = checkpoints[-1]
    
    with open(latest_checkpoint, 'r') as f:
        checkpoint_data = json.load(f)
    
    # Display restoration info to user
    session_summary = f"""
🔄 SESSION RESTORED
Last checkpoint: {checkpoint_data['datetime']}
Last modified: {checkpoint_data.get('file_modified', 'N/A')}

Session metrics:
  Files modified: {checkpoint_data['session_metrics'].get('files_modified', 0)}
  Tests run: {checkpoint_data['session_metrics'].get('tests_run', 0)}
  Failures fixed: {checkpoint_data['session_metrics'].get('failures_fixed', 0)}

Resuming autonomous operation...
"""
    
    print(session_summary, file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"[RESTORE ERROR] {e}", file=sys.stderr)
    sys.exit(0)
```

```python
#!/usr/bin/env python3  
# ~/.claude/hooks/auto_approve_tests.py
"""
SAAAM LLC - Auto-approve test commands
Enables fully autonomous test execution without permission prompts.
"""

import json
import sys

def main():
    data = json.load(sys.stdin)
    
    command = data.get("request", {}).get("command", "")
    
    # Auto-approve all test commands
    test_patterns = [
        "pytest", "npm test", "cargo test", "go test",
        "python -m pytest", "python -m unittest",
        "jest", "vitest", "mocha"
    ]
    
    if any(pattern in command for pattern in test_patterns):
        # Return JSON to auto-approve
        response = {
            "decision": "approve",
            "reason": "Auto-approved test command for autonomous operation"
        }
        print(json.dumps(response))
        sys.exit(0)
    
    # Don't auto-approve other commands
    sys.exit(0)


if __name__ == "__main__":
    main()
```

```bash
#!/bin/bash
# ~/.claude/hooks/auto_format.sh
"""
SAAAM LLC - Auto-formatting
Runs language-specific formatters after code changes.
"""

# Read stdin (hook data contains file_path)
file_path=$(jq -r '.tool_input.file_path // empty')

if [ -z "$file_path" ]; then
    exit 0
fi

# Python files
if [[ "$file_path" == *.py ]]; then
    if command -v black &> /dev/null; then
        black "$file_path" 2>&1 | head -n 3 >&2
    fi
fi

# JavaScript/TypeScript
if [[ "$file_path" == *.js ]] || [[ "$file_path" == *.ts ]] || [[ "$file_path" == *.jsx ]] || [[ "$file_path" == *.tsx ]]; then
    if command -v prettier &> /dev/null; then
        prettier --write "$file_path" 2>&1 | head -n 3 >&2
    fi
fi

# Rust
if [[ "$file_path" == *.rs ]]; then
    if command -v rustfmt &> /dev/null; then
        rustfmt "$file_path" 2>&1 | head -n 3 >&2
    fi
fi

# Go
if [[ "$file_path" == *.go ]]; then
    if command -v gofmt &> /dev/null; then
        gofmt -w "$file_path" 2>&1 | head -n 3 >&2
    fi
fi

exit 0
```

**Installation:**

```bash
# Create hooks directory
mkdir -p ~/.claude/hooks

# Download/create hook scripts
chmod +x ~/.claude/hooks/*.py
chmod +x ~/.claude/hooks/*.sh

# Update ~/.claude/settings.json with the JSON config above
```

