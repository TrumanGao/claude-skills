#!/usr/bin/env bash
# conserve.py self-test: cases in a throwaway repo, each with the snapshot stored inside the repo under .claude/governance/audits/, as verification.md says.
set -u
C="$(cd "$(dirname "$0")/../../plugins/context-governance/skills/context-governance/scripts" && pwd)/conserve.py"
T="$(mktemp -d "${TMPDIR:-/tmp}/conserve-selftest.XXXXXX")"
fail=0
expect() {  # expect <name> <PASS|FAIL> <verify args...>
  local name=$1 want=$2; shift 2
  local got; got=$(python3 "$C" verify "$T/r" "$@" | grep -o 'RESULT: [A-Z]*' | cut -d' ' -f2)
  if [ "$got" = "$want" ]; then echo "ok   $name ($got)"; else echo "FAIL $name: expected $want, got $got"; fail=1; fi
}
setup() {
  rm -rf "$T/r"; mkdir -p "$T/r/.claude/governance/audits" "$T/r/docs"
  printf '# Rules\n- Always run the unit tests before committing changes.\n- Never edit generated files under data/ by hand.\n' > "$T/r/CLAUDE.md"
  mkdir -p "$T/r/.claude/skills/demo"
  printf -- '---\nname: demo\ndescription: Builds the quarterly report from the ledger. Use when asked for the quarterly report.\n---\n\n# Demo\n' > "$T/r/.claude/skills/demo/SKILL.md"
  git -C "$T/r" init -q; git -C "$T/r" add -A; git -C "$T/r" -c user.name=t -c user.email=t@example.invalid commit -qm base
  python3 "$C" snapshot "$T/r" --out "$T/r/.claude/governance/audits/snap.json" >/dev/null
}
S=.claude/governance/audits/snap.json
setup; sed -i '/unit tests/d' "$T/r/CLAUDE.md"
expect "deleted line, not approved" FAIL --snapshot "$T/r/$S" --base HEAD
echo "- Always run the unit tests before committing changes." > "$T/r/.claude/governance/approved-deletions.txt"
expect "deleted line, approved" PASS --snapshot "$T/r/$S" --approved "$T/r/.claude/governance/approved-deletions.txt" --base HEAD
setup; sed -i '/unit tests/d' "$T/r/CLAUDE.md"; echo "- Always run the unit tests before committing changes." > "$T/r/docs/testing.md"
expect "line moved to a doc" PASS --snapshot "$T/r/$S" --base HEAD
setup; sed -i 's/^description: .*/description: Builds reports./' "$T/r/.claude/skills/demo/SKILL.md"
expect "skill description rewritten, not approved" FAIL --snapshot "$T/r/$S" --base HEAD
echo "description: Builds the quarterly report from the ledger. Use when asked for the quarterly report." > "$T/r/.claude/governance/approved-deletions.txt"
expect "skill description rewritten, approved" PASS --snapshot "$T/r/$S" --approved "$T/r/.claude/governance/approved-deletions.txt" --base HEAD
# Non-ASCII file names: git quotes them by default, which once made an append-only doc look out of scope.
setup; printf '# 设计\n- 已有内容。\n' > "$T/r/docs/设计.md"; git -C "$T/r" add -A; git -C "$T/r" -c user.name=t -c user.email=t@example.invalid commit -qm doc
sed -i '/unit tests/d' "$T/r/CLAUDE.md"; echo "- Always run the unit tests before committing changes." >> "$T/r/docs/设计.md"
expect "line moved to a doc with a non-ASCII name" PASS --snapshot "$T/r/$S" --base HEAD
rm -rf "$T"; exit $fail
