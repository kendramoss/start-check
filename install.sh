#!/usr/bin/env bash
# Installs /check: links the skill and start-check into place. Safe to run again.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
mkdir -p ~/.claude/skills ~/.local/bin
dest=~/.claude/skills/check
if [ -e "$dest" ] && [ ! -L "$dest" ]; then mv "$dest" ~/.claude/check-skill.bak.$(date +%s); fi
ln -sfn "$here/skills/check" "$dest"
ln -sf "$here/start-check" ~/.local/bin/start-check
echo "start-check installed: /check."
