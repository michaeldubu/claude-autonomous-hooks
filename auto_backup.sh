#!/bin/bash
# ~/.claude/hooks/auto_backup.sh
# SAAAM LLC - Auto-backup before edits
# Creates backup of files before they are modified

# Read stdin and extract file_path
file_path=$(jq -r '.tool_input.file_path // empty')

if [ -z "$file_path" ]; then
    exit 0
fi

# Only backup if file exists
if [ ! -f "$file_path" ]; then
    exit 0
fi

# Get project directory
project_dir=$(jq -r '.cwd // empty')
if [ -z "$project_dir" ]; then
    project_dir=$(pwd)
fi

# Create backup directory
backup_dir="$project_dir/.claude_backups"
mkdir -p "$backup_dir"

# Create timestamped backup
timestamp=$(date +%s)
filename=$(basename "$file_path")
backup_file="$backup_dir/${filename}.${timestamp}.bak"

# Copy file to backup
cp "$file_path" "$backup_file" 2>&1 | head -n 3 >&2

if [ $? -eq 0 ]; then
    echo "[BACKUP] Saved: $backup_file" >&2
fi

exit 0
