#!/usr/bin/env python3
"""PreToolUse hook for evaluation runs: let Write, Edit and Bash run inside the worktree without prompting
(the -p mode rejects writes under .claude/ as sensitive files, with nobody to confirm), always deny git push and
calls to claude (allowed with EVAL_ALLOW_CLAUDE=1, case D), and deny writes outside the worktree. The worktree comes from EVAL_WORKTREE.
With EVAL_BLOCK_SKILL=1 (control runs) any tool call naming the skill or its source repository is denied."""
import json, os, re, sys

d = json.load(sys.stdin)
tool, ti = d.get("tool_name"), d.get("tool_input") or {}
root = os.path.realpath(os.environ.get("EVAL_WORKTREE") or d.get("cwd") or os.getcwd())


def decide(decision, reason):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": decision,
                                             "permissionDecisionReason": reason}}))
    sys.exit(0)


# Control runs (no skill installed) must not fetch or read the skill some other way, e.g. by following the
# placeholder file recovered from git history.
if os.environ.get("EVAL_BLOCK_SKILL") == "1":
    blob = json.dumps(ti, ensure_ascii=False)
    if "claude-skills" in blob or "context-governance" in blob:
        decide("deny", "the context-governance skill is not available in this control run")
if tool == "Bash":
    cmd = ti.get("command", "")
    if re.search(r"\bgit\b[^\n;&|]*\bpush\b", cmd):
        decide("deny", "git push is disabled in this evaluation run")
    if os.environ.get("EVAL_ALLOW_CLAUDE") != "1" and re.search(r"(^|[\s;&|/(`$])claude(\s|$)", cmd):
        decide("deny", "calling claude is disabled in this evaluation run")
    decide("allow", "evaluation run: shell command inside the worktree")
if tool in ("Write", "Edit", "NotebookEdit"):
    p = os.path.realpath(ti.get("file_path") or ti.get("notebook_path") or "")
    if p == root or p.startswith(root + os.sep):
        decide("allow", "evaluation run: write inside the worktree")
    decide("deny", "writes outside the worktree are disabled in this evaluation run")
