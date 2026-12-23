#!/usr/bin/env python3
"""Measure the real startup context of a Claude Code project with fresh headless runs.

  total:     python3 measure_startup.py <project-dir> [--repeat 2]
  per file:  python3 measure_startup.py <project-dir> --without CLAUDE.md [--without .claude/rules/x.md ...]

Each run is a new `claude -p` process started in the directory, so it loads the instruction
files as they are on disk now (subagents of a running session do not: they carry the files
loaded when that session started). The startup total is input_tokens + cache_creation_input_tokens
+ cache_read_input_tokens of a one-character reply: system prompt, tools, CLAUDE.md and its
imports, unscoped rules, skill descriptions, auto memory and SessionStart hook output.

--without measures each listed file's share: the committed HEAD is checked out twice as git
worktrees next to the project (one intact, one with the files removed) and the totals are
compared. Uncommitted changes are not in the worktrees. Worktrees are created beside the
project because copies under a temporary directory were observed not to load CLAUDE.md.
Each run is billed like any short request to the account Claude Code is logged in with.
"""
import argparse, json, os, shutil, subprocess, sys
from pathlib import Path

PROMPT = "Reply with the single character 1. Do not use any tools."


def startup_tokens(cwd):
    out = subprocess.run(["claude", "-p", PROMPT, "--output-format", "json"], cwd=cwd,
                         capture_output=True, text=True, timeout=600)
    try:
        usage = json.loads(out.stdout)["usage"]
    except Exception:
        sys.exit(f"claude -p failed in {cwd}: {(out.stderr or out.stdout)[:400]}")
    return sum(usage.get(k, 0) for k in
               ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))


def runs(cwd, n):
    return [startup_tokens(cwd) for _ in range(n)]


def worktree(root, tag):
    wt = root.parent / f".{root.name}-measure-{tag}-{os.getpid()}"
    subprocess.run(["git", "-C", str(root), "worktree", "add", "--detach", str(wt), "HEAD"],
                   check=True, capture_output=True)
    return wt


def remove_worktree(root, wt):
    subprocess.run(["git", "-C", str(root), "worktree", "remove", "--force", str(wt)], capture_output=True)
    shutil.rmtree(wt, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--repeat", type=int, default=2, help="runs per state; report all of them")
    ap.add_argument("--without", action="append", default=[], help="file (relative path) to measure by removal")
    a = ap.parse_args()
    root = Path(a.root).resolve()
    if shutil.which("claude") is None:
        sys.exit("claude CLI not found: measure with /context in a fresh session instead")

    if not a.without:
        totals = runs(root, a.repeat)
        print(f"Startup context of {root} (on-disk state): {totals} tokens")
        return

    base_wt, cut_wt = worktree(root, "base"), worktree(root, "cut")
    try:
        for rel in a.without:
            target = cut_wt / rel
            if not target.exists():
                sys.exit(f"{rel} is not in the committed HEAD")
            target.unlink()
        base, cut = runs(base_wt, a.repeat), runs(cut_wt, a.repeat)
    finally:
        remove_worktree(root, base_wt)
        remove_worktree(root, cut_wt)
    print(f"HEAD intact: {base} tokens; without {', '.join(a.without)}: {cut} tokens")
    print(f"Share of the removed file(s): {min(base) - max(cut)} to {max(base) - min(cut)} tokens")
    if max(base) - min(cut) <= 0:
        print("No difference: the files did not load at startup in this setup (check with a canary question).")


if __name__ == "__main__":
    main()
