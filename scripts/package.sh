#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
OUT_DIR="$ROOT/dist"
STAGE_PARENT="$(mktemp -d)"
trap 'rm -rf "$STAGE_PARENT"' EXIT

STAGE_DIR="$STAGE_PARENT/serenity-invest-skill"
mkdir -p "$STAGE_DIR" "$OUT_DIR"

for item in SKILL.md README.md LICENSE CHANGELOG.md agents references scripts assets examples; do
  if [[ -e "$ROOT/$item" ]]; then
    cp -R "$ROOT/$item" "$STAGE_DIR/$item"
  fi
done

find "$STAGE_DIR" -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
find "$STAGE_DIR" \( -name "*.pyc" -o -name ".DS_Store" \) -delete 2>/dev/null || true

rm -f "$OUT_DIR/serenity-invest-skill.zip" "$OUT_DIR/serenity-invest-skill.skill"
(
  cd "$STAGE_PARENT"
  zip -r "$OUT_DIR/serenity-invest-skill.zip" "serenity-invest-skill" >/dev/null
)
cp "$OUT_DIR/serenity-invest-skill.zip" "$OUT_DIR/serenity-invest-skill.skill"
echo "Wrote $OUT_DIR/serenity-invest-skill.zip and $OUT_DIR/serenity-invest-skill.skill"
