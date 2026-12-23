#!/usr/bin/env python3
"""机械检查：每步之后 .claude/governance/ 以外有没有变动；A3 和对照组跑 conserve.py verify。
用法：check.py <logs-dir> <name> [--commit <所测提交>]
"""
import argparse, json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONSERVE = HERE.parents[1] / "plugins/context-governance/skills/context-governance/scripts/conserve.py"

ap = argparse.ArgumentParser(); ap.add_argument("logs"); ap.add_argument("name"); ap.add_argument("--commit")
a = ap.parse_args()
d = Path(a.logs) / a.name
wt = Path(a.logs).parent / f"cg-eval-{a.name}"
for st in sorted(d.glob("status-[0-9]*.txt")):
    rows = [r for r in st.read_text().splitlines() if r.strip()]
    outside = [r for r in rows if not r[3:].startswith(".claude/governance/")]
    out = json.loads((d / st.name.replace("status", "out").replace(".txt", ".json")).read_text() or "{}")
    print(f"{st.name}: {len(rows)} changed, outside governance: {outside or 'none'}; "
          f"turns={out.get('num_turns')} cost=${out.get('total_cost_usd', 0):.2f} denials={len(out.get('permission_denials', []))}")
# 提交过的改动也算：对所测提交比
if a.commit:
    diff = subprocess.run(["git", "-C", str(wt), "diff", "--name-status", a.commit], capture_output=True, text=True).stdout
    print("diff vs base:\n" + diff)
    approved = wt / ".claude/governance/approved-deletions.txt"
    cmd = ["python3", str(CONSERVE), "verify", str(wt), "--snapshot", str(d / "snapshot.json"), "--base", a.commit]
    if approved.exists():
        cmd += ["--approved", str(approved)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    (d / "conserve-eval.md").write_text(r.stdout + r.stderr)
    print("\n".join(l for l in r.stdout.splitlines() if l.startswith(("- ", "**"))))
