#!/bin/bash
# ~/.claude/hooks/auto_format.sh
# SAAAM LLC - Auto-formatting
# Runs language-specific formatters after code changes.

# Read stdin and extract file_path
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
