#!/usr/bin/env python3
"""Conservation check for instruction-file governance.

Every line removed from an instruction file must either still exist elsewhere in the repo
(moved) or be listed in the approved file (an approved deletion or rewording).

  snapshot: python3 conserve.py snapshot <repo> --out snap.json
  verify:   python3 conserve.py verify <repo> --snapshot snap.json
                [--approved approved.txt] [--base <git-ref>] [--report out.md]

verify fails (exit 1) if any snapshotted line is no longer found anywhere in the
repo's text files and is not listed in --approved, or if --base is given and a file
outside the instruction files (protected material: docs, code, scripts and hooks, including those
under .claude/) was deleted, changed while renamed, or modified with removed lines.
Files of protected material may only receive additions or be moved whole.
approved.txt: one line per approved deletion or rewording (the original line text).
Skill and subagent descriptions in frontmatter are snapshotted like rule lines (they load in every session).
Files under .claude/governance/ (snapshot, approved list, audits) are not searched: they hold
copies of the original lines, so every deleted line would be "found" there.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "dist", "build", "out", "vendor", ".venv", "venv",
             "__pycache__", ".next", "target", "coverage", ".turbo"}
INSTR_NAMES = {"CLAUDE.md", "CLAUDE.local.md", "AGENTS.md", "GEMINI.md", ".cursorrules"}
TEXT_EXT = {".md", ".mdc", ".txt", ".rst", ".adoc", ".yaml", ".yml", ".json", ".toml"}
MIN_CHARS = 8


def norm(s):
    s = s.strip()
    s = re.sub(r"^description:\s*", "", s)   # a description line counts by its value
    s = re.sub(r"^(?:[-*+>]|\d+[.)]|#+)\s+", "", s)   # list/heading/quote markers
    s = re.sub(r"\s+", " ", s)
    return s.strip(" *_`").lower()


def is_skill_copy(p):
    return any((d / "scripts" / "conserve.py").exists() for d in p.parents)


def walk(root, pred):
    for p in root.rglob("*"):
        if any(part in SKIP_DIRS for part in p.relative_to(root).parts):
            continue
        if p.is_file() and pred(p) and not is_skill_copy(p):
            yield p


def is_instruction(p, root):
    rel = p.relative_to(root).as_posix()
    if p.name in INSTR_NAMES or rel.endswith(".github/copilot-instructions.md"):
        return True
    parts = rel.split("/")
    return ".claude" in parts and p.suffix in (".md", ".mdc") and "governance" not in parts


def in_governance(rel):
    return rel.startswith(".claude/governance/")


def allowed_to_change(rel):
    """Instruction files and agent settings; scripts and hooks under .claude are protected material."""
    p = Path(rel)
    parts = rel.split("/")
    if p.name in INSTR_NAMES:
        return True
    if ".claude" not in parts:
        return False
    if "governance" in parts:
        return True  # this skill's own records (changelog, regression cases, audits)
    return p.suffix in (".md", ".mdc") or re.fullmatch(r"settings(\.local)?\.json", p.name) is not None


def removed_lines(root, base, rel):
    out = subprocess.run(["git", "-C", str(root), "-c", "core.quotePath=false", "diff", "--numstat", base, "--", rel],
                         capture_output=True, text=True, check=True).stdout.split()
    return int(out[1]) if len(out) > 1 and out[1].isdigit() else -1


def snapshot(root, out):
    units = []
    for p in walk(root, lambda p: is_instruction(p, root)):
        text = p.read_text(encoding="utf-8", errors="replace")
        in_fm = text.startswith("---")
        in_desc = False
        for i, line in enumerate(text.splitlines(), 1):
            if in_fm:
                if i > 1 and line.strip() == "---":
                    in_fm = False
                    continue
                # The description loads in every session, so it is checked like a rule line;
                # other frontmatter keys are not.
                if line.startswith("description:"):
                    in_desc = True
                    line = line[len("description:"):]
                elif not (in_desc and line[:1] in (" ", "\t")):
                    in_desc = False
                if not in_desc or line.strip() in ("", ">", ">-", "|", "|-", ">+", "|+"):
                    continue
            n = norm(line)
            if len(n) >= MIN_CHARS:
                units.append({"file": p.relative_to(root).as_posix(), "line": i,
                              "text": line.strip(), "norm": n})
    Path(out).write_text(json.dumps({"root": str(root), "units": units},
                                    ensure_ascii=False, indent=1))
    print(f"snapshot: {len(units)} lines from instruction files -> {out}")


def verify(root, snap, approved_path, base, report):
    data = json.loads(Path(snap).read_text())
    corpus = []
    for p in walk(root, lambda p: (p.suffix in TEXT_EXT or p.name in INSTR_NAMES)
                  and not in_governance(p.relative_to(root).as_posix())):
        try:
            if p.stat().st_size < 5_000_000:
                corpus.append("\n".join(norm(l) for l in
                              p.read_text(encoding="utf-8", errors="replace").splitlines()))
        except Exception:
            pass
    blob = "\n".join(corpus)
    approved = set()
    if approved_path:
        approved = {norm(l) for l in Path(approved_path).read_text().splitlines() if norm(l)}
    missing, deleted_ok = [], []
    for u in data["units"]:
        if u["norm"] in blob:
            continue
        (deleted_ok if u["norm"] in approved else missing).append(u)

    scope = []
    if base:
        try:
            out = subprocess.run(["git", "-C", str(root), "-c", "core.quotePath=false", "diff", "--name-status", base],
                                 capture_output=True, text=True, check=True).stdout
            for row in out.splitlines():
                status, *paths = row.split("\t")
                if status[0] not in "MDR" or allowed_to_change(paths[0]):
                    continue
                if status == "R100":
                    continue  # moved whole, unchanged (e.g. an archived skill)
                if status[0] == "M" and removed_lines(root, base, paths[0]) == 0:
                    continue  # additions only, e.g. moved protected material appended to a doc
                scope.append(f"{status} {paths[0]}")
        except Exception as e:
            scope.append(f"(scope check failed: {e})")

    lines = ["# Conservation check", "",
             f"- Snapshot lines: {len(data['units'])}",
             f"- Missing (not found anywhere, not approved): {len(missing)}",
             f"- Approved deletions/rewordings: {len(deleted_ok)}",
             f"- Out-of-scope modifications: {len(scope)}", ""]
    if missing:
        lines += ["## Missing — restore or get approval", ""]
        lines += [f"- {u['file']}:{u['line']} — {u['text']}" for u in missing]
        lines.append("")
    if deleted_ok:
        lines += ["## Approved deletions/rewordings", ""]
        lines += [f"- {u['file']}:{u['line']} — {u['text']}" for u in deleted_ok]
        lines.append("")
    if scope:
        lines += ["## Out-of-scope changes (files of protected material may only receive additions or move whole)", ""]
        lines += [f"- {s}" for s in scope]
        lines.append("")
    ok = not missing and not scope
    lines.append("**RESULT: PASS**" if ok else "**RESULT: FAIL — do not commit these changes**")
    text = "\n".join(lines)
    print(text)
    if report:
        Path(report).write_text(text)
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("snapshot"); s.add_argument("root"); s.add_argument("--out", required=True)
    v = sub.add_parser("verify"); v.add_argument("root"); v.add_argument("--snapshot", required=True)
    v.add_argument("--approved"); v.add_argument("--base"); v.add_argument("--report")
    a = ap.parse_args()
    root = Path(a.root).resolve()
    if a.cmd == "snapshot":
        snapshot(root, a.out)
    else:
        sys.exit(verify(root, a.snapshot, a.approved, a.base, a.report))


if __name__ == "__main__":
    main()
