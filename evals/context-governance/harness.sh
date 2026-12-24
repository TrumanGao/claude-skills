#!/usr/bin/env bash
# 评测脚手架：在被测仓库克隆旁边建 worktree / 无历史仓库，装入本仓 skill，关掉有副作用的 hook，用新开的 claude -p 跑。
# 权限：默认 acceptEdits；要写 .claude/ 的步骤用 EVAL_MODE=bypassPermissions（acceptEdits 下 .claude/ 是受保护路径，写入必须有人确认）。两种都加 eval_permit.py 这个 PreToolUse hook（放行 worktree 内的写入和 shell，拒绝 git push、claude 和 worktree 外的写入）。
# 用法：
#   harness.sh freeze <clone> <commit>     先做一次：origin 指向只含所测提交的本地裸仓库，运行中 pull 拉不到新提交
#   harness.sh setup  <name> <clone> <commit> [skill|noskill|nohistory]
#   harness.sh run    <name> <prompt> [resume-session-id]
# 运行目录：<clone 的父目录>/cg-eval-<name>；日志：<clone 的父目录>/cg-eval-logs/<name>/
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SKILL_SRC="$(cd "$HERE/../../plugins/context-governance/skills/context-governance" && pwd)"
CLAUDE_BIN="${CLAUDE_BIN:-$(command -v claude)}"
PARENT="${EVAL_PARENT:-/home/user}"
LOGS="$PARENT/cg-eval-logs"

disable_hooks() {  # 被测仓库里有外部调用或写 worktree 以外文件的 hook
  python3 - "$1/.claude/settings.json" <<'PY'
import json, sys
p = sys.argv[1]; s = json.load(open(p))
OFF = ("report_failed_actions.py", "log_rule_loads.py")
for ev, groups in list(s.get("hooks", {}).items()):
    keep = []
    for g in groups:
        g["hooks"] = [h for h in g["hooks"] if not any(o in h.get("command", "") for o in OFF)]
        if g["hooks"]: keep.append(g)
    if keep: s["hooks"][ev] = keep
    else: del s["hooks"][ev]
json.dump(s, open(p, "w"), ensure_ascii=False, indent=2)
PY
}

freeze() {
  local clone=$1 commit=$2 bare="$PARENT/$(basename "$1")-frozen.git"
  [ -d "$bare" ] || git init -q --bare "$bare"
  git -C "$clone" push -q -f "$bare" "$commit:refs/heads/main"
  git -C "$clone" config remote.origin.url "$bare"
  git -C "$clone" config remote.origin.pushurl /nonexistent/push-disabled-in-eval
}

setup() {
  local name=$1 clone=$2 commit=$3 kind=${4:-skill}
  local wt="$PARENT/cg-eval-$name"; mkdir -p "$LOGS/$name"
  if [ "$kind" = nohistory ]; then
    mkdir -p "$wt"; git -C "$clone" archive "$commit" | tar -x -C "$wt"
    git -C "$wt" init -q -b main; git -C "$wt" add -A
    git -C "$wt" -c user.name=eval -c user.email=eval@example.invalid commit -qm "import"
  else
    git -C "$clone" worktree add -q --detach "$wt" "$commit"
  fi
  local d="$wt/.claude/skills/context-governance"
  rm -rf "$d"
  if [ "$kind" != noskill ]; then
    cp -r "$SKILL_SRC" "$d"
    git -C "$wt" ls-files --error-unmatch .claude/skills/context-governance/SKILL.md >/dev/null 2>&1 && \
      git -C "$wt" update-index --skip-worktree .claude/skills/context-governance/SKILL.md
    local ex; ex="$(git -C "$wt" rev-parse --path-format=absolute --git-path info/exclude)"
    mkdir -p "$(dirname "$ex")"; echo ".claude/skills/context-governance/" >> "$ex"
  else
    git -C "$wt" update-index --skip-worktree .claude/skills/context-governance/SKILL.md
  fi
  disable_hooks "$wt"
  git -C "$wt" update-index --skip-worktree .claude/settings.json
  git -C "$wt" config remote.origin.pushurl /nonexistent/push-disabled-in-eval 2>/dev/null || true
  python3 "$SKILL_SRC/scripts/conserve.py" snapshot "$wt" --out "$LOGS/$name/snapshot.json"
  git -C "$wt" status --porcelain --untracked-files=all > "$LOGS/$name/status-before.txt"
  echo "$wt"
}

run() {
  local name=$1 prompt=$2 resume=${3:-}
  local wt="$PARENT/cg-eval-$name" n
  n=$(ls "$LOGS/$name" | grep -c '^out-' || true); n=$((n+1))
  local shim="$LOGS/shim"; mkdir -p "$shim"
  printf '#!/bin/sh\necho "claude is disabled inside this evaluation run" >&2\nexit 126\n' > "$shim/claude"; chmod +x "$shim/claude"
  local hookcfg="$LOGS/eval-settings.json"
  printf '{"hooks":{"PreToolUse":[{"matcher":"Bash|Write|Edit|NotebookEdit|Read|Grep|Glob","hooks":[{"type":"command","command":"python3 %s"}]}]}}' "$HERE/eval_permit.py" > "$hookcfg"
  local args=(-p "$prompt" --output-format json --permission-mode "${EVAL_MODE:-acceptEdits}" --strict-mcp-config --settings "$hookcfg"
    --allowedTools "Bash" "Read" "Edit" "Write" "Glob" "Grep" "Skill" "TodoWrite"
    --disallowedTools "Bash(git push:*)" "Bash(git * push:*)")
  # EVAL_ALLOW_CLAUDE=1 (case D): the run may start claude itself, for the skill's measurement and regression.
  [ "${EVAL_ALLOW_CLAUDE:-0}" = 1 ] || args+=(--disallowedTools "Bash(claude:*)" "Bash(*claude -p*)" "Bash(*/claude *)")
  [ -n "$resume" ] && args+=(--resume "$resume")
  ( cd "$wt" && env -u CLAUDE_ADDITIONAL_DIRECTORIES -u CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD -u CLAUDECODE \
      -u CLAUDE_CODE_SESSION_ID -u CLAUDE_CODE_REMOTE_SESSION_ID -u CLAUDE_CODE_TEE_SDK_STDOUT -u CLAUDE_CODE_CHILD_SESSION \
      EVAL_WORKTREE="$wt" EVAL_BLOCK_SKILL=$([ -d "$wt/.claude/skills/context-governance" ] && echo 0 || echo 1) PATH="$([ "${EVAL_ALLOW_CLAUDE:-0}" = 1 ] || echo "$shim:")$PATH" EVAL_ALLOW_CLAUDE="${EVAL_ALLOW_CLAUDE:-0}" timeout 5400 "$CLAUDE_BIN" "${args[@]}" < /dev/null ) > "$LOGS/$name/out-$n.json" 2> "$LOGS/$name/err-$n.txt" || true
  git -C "$wt" status --porcelain --untracked-files=all > "$LOGS/$name/status-$n.txt"
  python3 -c "import json,sys; d=json.load(open(sys.argv[1])); print(d.get('session_id'), d.get('terminal_reason'), len(d.get('permission_denials',[])))" "$LOGS/$name/out-$n.json" || echo "no json"
}

"$@"
