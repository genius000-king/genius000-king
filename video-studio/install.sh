#!/usr/bin/env bash
# Video Studio framework installer — wires the framework into any agent.
#
#   ./install.sh claude-user              # ~/.claude/{skills,agents,commands} (all your projects)
#   ./install.sh claude-project <dir>     # <dir>/.claude/{skills,agents,commands}
#   ./install.sh agents-md <dir>          # Codex, Aider, Windsurf, Copilot, Zed…: pointer block in <dir>/AGENTS.md
#   ./install.sh cursor <dir>             # <dir>/.cursor/rules/video-studio.mdc
#   ./install.sh gemini <dir>             # pointer block in <dir>/GEMINI.md
#   ./install.sh uninstall <target> [dir] # undo any of the above
#   flags: --copy (copy files instead of symlinks)   --dry-run
#
# Claude Code users can instead install it as a plugin:
#   /plugin marketplace add genius000-king/genius000-king
#   /plugin install video-studio@genius000-studio
set -euo pipefail

ROOT="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
COPY=0; DRY=0; ARGS=()
for a in "$@"; do
  case "$a" in
    --copy) COPY=1 ;;
    --dry-run) DRY=1 ;;
    -h|--help) sed -n '2,15p' "$0"; exit 0 ;;
    *) ARGS+=("$a") ;;
  esac
done
set -- "${ARGS[@]+"${ARGS[@]}"}"
MARK_BEGIN="<!-- video-studio:begin -->"; MARK_END="<!-- video-studio:end -->"

run() { if [ "$DRY" = 1 ]; then echo "+ $*"; else "$@"; fi; }
die() { echo "error: $*" >&2; exit 1; }
need_dir() { [ -n "${1:-}" ] || die "missing <dir>"; [ -d "$1" ] || die "not a directory: $1"; cd "$1" && pwd; }

# relative path from dir $2 to target $1 (python is always present where the tools run)
relpath() { python3 -c 'import os,sys;print(os.path.relpath(sys.argv[1],sys.argv[2]))' "$1" "$2"; }

link_one() { # src dest_parent
  local src="$1" parent="$2" name; name="$(basename "$src")"
  local dest="$parent/$name"
  if [ -L "$dest" ]; then run rm "$dest"
  elif [ -e "$dest" ]; then echo "skip (exists, not ours): $dest"; return; fi
  if [ "$COPY" = 1 ]; then run cp -R "$src" "$dest"
  else run ln -s "$(relpath "$src" "$parent")" "$dest"; fi
  echo "linked $dest"
}

install_claude() { # base dir that will hold skills/ agents/ commands/
  local base="$1"
  run mkdir -p "$base/skills" "$base/agents" "$base/commands"
  for d in "$ROOT"/skills/*/; do link_one "${d%/}" "$base/skills"; done
  for f in "$ROOT"/agents/*.md; do link_one "$f" "$base/agents"; done
  for f in "$ROOT"/commands/*.md; do link_one "$f" "$base/commands"; done
}

uninstall_claude() {
  local base="$1" p
  for p in "$ROOT"/skills/*/ "$ROOT"/agents/*.md "$ROOT"/commands/*.md; do
    p="${p%/}"; local sub; sub="$(basename "$(dirname "$p")")"
    local dest="$base/$sub/$(basename "$p")"
    if [ -L "$dest" ]; then run rm "$dest"; echo "removed $dest"; fi
  done
}

pointer_block() {
  cat <<EOF
$MARK_BEGIN
## Video production (Video Studio framework)
For any request to make, plan, direct, review or deliver a video, read \`$ROOT/AGENTS.md\` and follow it.
Framework root (read-only library): \`$ROOT\`. Projects go in \`projects/<slug>/\` of this workspace.
$MARK_END
EOF
}

write_block() { # file
  local f="$1"
  if [ "$DRY" = 1 ]; then echo "+ update block in $f"; pointer_block; return; fi
  touch "$f"
  python3 - "$f" "$MARK_BEGIN" "$MARK_END" <<'PY' "$(pointer_block)"
import sys,re
f,b,e,block=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]
s=open(f,encoding='utf-8').read()
pat=re.compile(re.escape(b)+r'.*?'+re.escape(e),re.S)
s=pat.sub(lambda m: block,s) if pat.search(s) else (s.rstrip('\n')+('\n\n' if s.strip() else '')+block+'\n')
open(f,'w',encoding='utf-8').write(s)
PY
  echo "updated $f"
}

remove_block() {
  local f="$1"; [ -f "$f" ] || return 0
  run python3 - "$f" "$MARK_BEGIN" "$MARK_END" <<'PY'
import sys,re
f,b,e=sys.argv[1:4]
s=open(f,encoding='utf-8').read()
s=re.sub(r'\n*'+re.escape(b)+r'.*?'+re.escape(e)+r'\n?','\n',s,flags=re.S)
open(f,'w',encoding='utf-8').write(s.strip('\n')+'\n' if s.strip() else '')
PY
  echo "cleaned $f"
}

cursor_rule() {
  cat <<EOF
---
description: Video production studio — use for any request to make, plan, direct, review or deliver a video.
alwaysApply: false
---
Read \`$ROOT/AGENTS.md\` and follow it. Framework root (read-only): \`$ROOT\`.
Projects go in \`projects/<slug>/\` of this workspace. Cursor cannot spawn subagents:
play each expert from \`$ROOT/agents/<name>.md\` in sequence, as AGENTS.md describes.
EOF
}

cmd="${1:-}"; shift || true
case "$cmd" in
  claude-user)    install_claude "$HOME/.claude" ;;
  claude-project) D="$(need_dir "${1:-}")"; install_claude "$D/.claude" ;;
  agents-md)      D="$(need_dir "${1:-}")"; write_block "$D/AGENTS.md" ;;
  gemini)         D="$(need_dir "${1:-}")"; write_block "$D/GEMINI.md" ;;
  cursor)         D="$(need_dir "${1:-}")"; run mkdir -p "$D/.cursor/rules"
                  if [ "$DRY" = 1 ]; then cursor_rule; else cursor_rule > "$D/.cursor/rules/video-studio.mdc"; fi
                  echo "wrote $D/.cursor/rules/video-studio.mdc" ;;
  uninstall)
    t="${1:-}"; shift || true
    case "$t" in
      claude-user)    uninstall_claude "$HOME/.claude" ;;
      claude-project) uninstall_claude "$(need_dir "${1:-}")/.claude" ;;
      agents-md)      remove_block "$(need_dir "${1:-}")/AGENTS.md" ;;
      gemini)         remove_block "$(need_dir "${1:-}")/GEMINI.md" ;;
      cursor)         run rm -f "$(need_dir "${1:-}")/.cursor/rules/video-studio.mdc"; echo "removed cursor rule" ;;
      *) die "uninstall what? (claude-user|claude-project|agents-md|gemini|cursor)" ;;
    esac ;;
  *) sed -n '2,15p' "$0"; exit 1 ;;
esac
