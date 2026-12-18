#!/usr/bin/env bash
set -euo pipefail

SOURCE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
TARGET_BASE="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
mkdir -p "$TARGET_BASE"
TARGET_BASE_REAL="$(cd "$TARGET_BASE" && pwd -P)"
TARGET_DIR="$TARGET_BASE_REAL/serenity-invest-skill"

if [[ "$SOURCE_DIR" == "$TARGET_DIR" || "$TARGET_DIR" == "$SOURCE_DIR/"* ]]; then
  echo "Error: Refusing to overwrite source directory ($TARGET_DIR)" >&2
  exit 1
fi

rm -rf "$TARGET_DIR"
mkdir -p "$TARGET_DIR"

for item in SKILL.md README.md LICENSE CHANGELOG.md agents references scripts assets examples; do
  if [[ -e "$SOURCE_DIR/$item" ]]; then
    cp -R "$SOURCE_DIR/$item" "$TARGET_DIR/$item"
  fi
done

find "$TARGET_DIR" -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
find "$TARGET_DIR" \( -name "*.pyc" -o -name ".DS_Store" \) -delete 2>/dev/null || true

echo "Installed serenity-invest-skill to $TARGET_DIR"
