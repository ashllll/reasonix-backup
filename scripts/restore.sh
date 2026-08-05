#!/bin/sh
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
REPO_ROOT=$(CDPATH= cd -- "$SCRIPT_DIR/.." && pwd)
REASONIX_DIR=${REASONIX_DIR:-"$HOME/.reasonix"}

mkdir -p "$REASONIX_DIR/memory/global" "$REASONIX_DIR/skills" "$REASONIX_DIR/agent-prompts"
rsync -a "$REPO_ROOT/memory/global/" "$REASONIX_DIR/memory/global/"
rsync -a "$REPO_ROOT/skills/" "$REASONIX_DIR/skills/"
rsync -a "$REPO_ROOT/agent-prompts/" "$REASONIX_DIR/agent-prompts/"
cp "$REPO_ROOT/config/config.toml" "$REASONIX_DIR/config.toml.restored"

echo "Memory, skills, and agent prompts restored. Review $REASONIX_DIR/config.toml.restored before replacing the active config."
