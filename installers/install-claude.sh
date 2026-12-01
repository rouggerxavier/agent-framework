#!/usr/bin/env bash
set -eu

FRAMEWORK_DIR="${AGENT_FRAMEWORK_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
SOURCE_DIR="$FRAMEWORK_DIR/skills"
TARGET_DIR="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
BACKUP_DIR="$TARGET_DIR/.agent-framework-backups/$(date +%Y%m%d-%H%M%S)-$$"

if [ ! -d "$SOURCE_DIR" ]; then
  echo "error: skills source not found: $SOURCE_DIR" >&2
  exit 1
fi

mkdir -p "$TARGET_DIR"

copied=0
replaced=0
skipped=0

for skill in "$SOURCE_DIR"/*; do
  [ -d "$skill" ] || continue
  [ -f "$skill/SKILL.md" ] || {
    echo "skip: $(basename "$skill") has no SKILL.md"
    skipped=$((skipped + 1))
    continue
  }

  name="$(basename "$skill")"
  dest="$TARGET_DIR/$name"

  case "$name" in
    ""|.|..|*/*)
      echo "skip: invalid skill name: $name"
      skipped=$((skipped + 1))
      continue
      ;;
  esac

  if [ -e "$dest" ]; then
    mkdir -p "$BACKUP_DIR"
    mv "$dest" "$BACKUP_DIR/$name"
    replaced=$((replaced + 1))
  fi

  cp -R "$skill" "$dest"
  echo "sync: $name -> $dest"
  copied=$((copied + 1))
done

AGENT_FRAMEWORK_TARGET_ROOT="$(dirname "$TARGET_DIR")" \
AGENT_FRAMEWORK_SHARED_BACKUP_DIR="$BACKUP_DIR/shared" \
  bash "$FRAMEWORK_DIR/installers/install-shared-assets.sh"

# Registers the router hooks so it runs without being asked: SessionStart
# reminds once, UserPromptSubmit routes every prompt. Idempotent;
# AGENT_FRAMEWORK_SKIP_HOOK=1 opts out. Never fatal: skills are already
# installed by this point.
if [ "${AGENT_FRAMEWORK_SKIP_HOOK:-0}" != "1" ]; then
  CLAUDE_ROOT="$(dirname "$TARGET_DIR")"
  python3 - "$CLAUDE_ROOT/settings.json" \
    "SessionStart=\"$CLAUDE_ROOT/scripts/agent-framework-session-hint\"" \
    "UserPromptSubmit=\"$CLAUDE_ROOT/scripts/agent-framework-prompt-hint\"" <<'PY' || echo "warn: could not register router hooks; add them to settings.json by hand" >&2
import json, shutil, sys
from pathlib import Path

path = Path(sys.argv[1])
data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
changed = False
for pair in sys.argv[2:]:
    event, command = pair.split("=", 1)
    entries = data.setdefault("hooks", {}).setdefault(event, [])
    if any(h.get("command") == command for e in entries for h in e.get("hooks", [])):
        print("hook: {} already registered".format(event))
        continue
    entries.append({"hooks": [{"type": "command", "command": command}]})
    changed = True
    print("hook: {} registered in {}".format(event, path))
if changed:
    if path.exists():
        shutil.copy2(path, str(path) + ".agent-framework.bak")
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
PY
fi

echo "done: copied=$copied replaced=$replaced skipped=$skipped target=$TARGET_DIR"
if [ -d "$BACKUP_DIR" ]; then
  echo "backup: previous same-name skills moved to $BACKUP_DIR"
fi
