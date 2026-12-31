#!/usr/bin/env bash
# Run every case in parallel with a fresh claude process. Usage: run.sh <output dir> [noskill]
set -u
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../.." && pwd); out=$(mkdir -p "$1" && cd "$1" && pwd)
for c in "$here"/cases/*/; do
  n=$(basename "$c"); w="$out/$n"; mkdir -p "$w/.claude/skills"
  cp "$c/notes.md" "$w/"; [ "${2:-}" = noskill ] || cp -r "$root/plugins/blind-spots/skills/blind-spots" "$w/.claude/skills/"
  (cd "$w" && timeout 400 claude -p "$(cat "$c/prompt.txt")" --allowedTools "Read,Glob,Grep,Skill,WebSearch,WebFetch" > "$w/answer.md" 2> "$w/err.txt"; echo "$n exit $?") &
done
wait
