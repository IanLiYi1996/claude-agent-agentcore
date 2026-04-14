#!/usr/bin/env bash
set -e

WORKSPACE="${WORKSPACE_DIR:-/mnt/workspace}"
mkdir -p "$WORKSPACE" 2>/dev/null || true

# Ensure Bedrock mode is enabled for the Claude Code CLI.
export CLAUDE_CODE_USE_BEDROCK=1

exec "$@"
