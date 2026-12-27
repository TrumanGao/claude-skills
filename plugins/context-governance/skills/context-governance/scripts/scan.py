#!/usr/bin/env python3
"""Inventory AI instruction surfaces in a repo and flag governance issues.

Usage: python3 scan.py <repo-root> [--include-user] [--json out.json]
Read-only: never modifies files.
"""
import argparse, json, os, re, sys
from collections import defaultdict
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "dist", "build", "out", "vendor", ".venv",
             "venv", "__pycache__", ".next", "target", "coverage", ".turbo"}
L0_NAMES = {"CLAUDE.md", "CLAUDE.local.md", "AGENTS.md", "GEMINI.md", ".cursorrules",
            ".windsurfrules"}
CLAUDE_MD_MAX = 200
# ~200 short lines; long lines (common in CJK files) pass the line limit while loading far more.
CLAUDE_MD_MAX_TOKENS = 2500
SKILL_MAX_LINES = 500
SKILL_MAX_TOKENS = 5000
EMPH_RE = re.compile(r"\b(IMPORTANT|MUST|NEVER|ALWAYS|CRITICAL|YOU MUST)\b")
# Chinese has no capitals; these intensifiers play the same role. No \b: CJK characters are word characters.
EMPH_CJK_RE = re.compile(r"必须|务必|一律|禁止|严禁|绝不|绝对不|切记|千万|永远不|不得")
CJK_RE = re.compile(r"[\u3000-\u9fff\uac00-\ud7af\uff00-\uffef]")
CODE_SPAN_RE = re.compile(r"`[^`\n]*`")  # quoted words are not emphasis


def est_tokens(text):
    cjk = len(CJK_RE.findall(text))
    # Calibrated on measured counts: ~3.1 chars/token for English markdown, ~0.85 CJK chars/token.
    return int(cjk / 0.85 + (len(text) - cjk) / 3.1)


def frontmatter(text):
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    raw = text[3:end]
    fm = {}
    key = None
    for line in raw.splitlines():
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if m:
            key, val = m.group(1), m.group(2).strip()
            if val in (">", ">-", "|", "|-", ">+", "|+"):
                val = " "
            fm[key] = val.strip("\"'") if val else []
        elif key and line.strip().startswith("-") and isinstance(fm.get(key), list):
            fm[key].append(line.strip()[1:].strip().strip("\"'"))
        elif key and isinstance(fm.get(key), str) and line.startswith((" ", "\t")):
            fm[key] = (fm[key] + " " + line.strip()).strip()
    return fm, text[end + 4:]


IMPORT_RE = re.compile(r"(?<![\w`])@((?:[^\s`\\]|\\ )+)")


def strip_code(text):
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    return re.sub(r"`[^`\n]*`", "", text)


def resolve_imports(p, text, depth=0, seen=None):
    """Follow @path imports (max 4 hops, per Claude Code docs). Returns tokens, files, missing."""
    seen = seen if seen is not None else {p.resolve()}
    tokens, files, missing = 0, [], []
    if depth >= 4:
        return tokens, files, missing
    for m in IMPORT_RE.finditer(strip_code(text)):
        raw = m.group(1).replace("\\ ", " ").rstrip(".,;:)")
        if "/" not in raw and "." not in raw:
            continue  # likely an @mention, not a path
        target = Path(raw).expanduser()
        if not target.is_absolute():
            target = (p.parent / target)
        try:
            target = target.resolve()
        except Exception:
            continue
        if target in seen:
            continue
        if not target.is_file():
            missing.append(raw)
            continue
        seen.add(target)
        t = target.read_text(encoding="utf-8", errors="replace")
        files.append(str(target))
        tokens += est_tokens(t)
        st, sf, sm = resolve_imports(target, t, depth + 1, seen)
        tokens += st; files += sf; missing += sm
    return tokens, files, missing


def classify(p, root):
    rel = p.relative_to(root).as_posix() if root in p.parents or p == root else str(p)
    name = p.name
    if name == "SKILL.md":
        return "skill"
    if "/.claude/rules/" in "/" + rel or rel.startswith(".claude/rules/") or "/.claude/rules/" in str(p):
        return "rule"
    if "/.cursor/rules/" in "/" + rel and name.endswith(".mdc"):
        return "rule"
    if "/.claude/agents/" in "/" + rel or "/.claude/agents/" in str(p):
        return "agent"
    if "/.claude/commands/" in "/" + rel or "/.claude/commands/" in str(p):
        return "command"
    if name in L0_NAMES or rel.endswith(".github/copilot-instructions.md"):
        return "L0"
    return None


def walk(root, excludes):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS
                       and not any((Path(dirpath) / d).resolve() == e for e in excludes)]
        for f in filenames:
            p = Path(dirpath) / f
            if f.endswith((".md", ".mdc")) or f in L0_NAMES:
                kind = classify(p, root)
                if kind:
                    yield p, kind
            elif f in (".mcp.json",):
                yield p, "mcp"


def analyze(p, kind, root):
    try:
        text = p.read_text(encoding="utf-8", errors="replace")
    except Exception as e:
        return {"path": str(p), "kind": kind, "error": str(e)}
    lines = text.splitlines()
    fm, body = frontmatter(text)
    try:
        rel = p.relative_to(root).as_posix()
    except ValueError:
        rel = str(p).replace(str(Path.home()), "~")
    info = {"path": rel, "_abs": str(p), "kind": kind, "lines": len(lines), "tokens": est_tokens(text),
            "emphasis": len(EMPH_RE.findall(CODE_SPAN_RE.sub("", text))) + len(EMPH_CJK_RE.findall(CODE_SPAN_RE.sub("", text))), "flags": []}
    if kind == "mcp":
        try:
            servers = json.loads(text).get("mcpServers", {})
            info["mcp_servers"] = sorted(servers.keys())
            info["flags"].append(f"{len(servers)} MCP server(s): review per-project need")
        except Exception:
            info["flags"].append("unparseable .mcp.json")
        return info
    if kind == "L0" and len(lines) > CLAUDE_MD_MAX:
        info["flags"].append(f"over {CLAUDE_MD_MAX} lines")
    if kind in ("L0", "rule") and info.get("tokens", 0) > CLAUDE_MD_MAX_TOKENS:
        info["flags"].append(f"over ~{CLAUDE_MD_MAX_TOKENS} tokens")
    if kind == "rule":
        paths = fm.get("paths") or fm.get("globs")
        if not paths:
            info["flags"].append("no paths: scope -> always loaded (counts as L0)")
            info["always_loaded"] = True
        if len(lines) > CLAUDE_MD_MAX:
            info["flags"].append(f"over {CLAUDE_MD_MAX} lines")
    if kind == "L0":
        parent = p.parent
        is_root = parent == root or (parent.name == ".claude" and parent.parent == root) \
            or str(p).startswith(str(Path.home() / ".claude"))
        if is_root:
            info["always_loaded"] = True
        else:
            info["flags"].append("subdirectory file: loads on demand")
        if p.name in ("CLAUDE.md", "CLAUDE.local.md"):
            imp_tokens, imp_files, missing = resolve_imports(p, text)
            if imp_files:
                info["import_tokens"] = imp_tokens
                info["imports"] = imp_files
                info["flags"].append(f"imports {len(imp_files)} file(s), +~{imp_tokens} tokens loaded with it")
            if missing:
                info["flags"].append("missing import(s): " + ", ".join(missing[:5]))
    if kind == "skill":
        desc = fm.get("description", "")
        desc = desc if isinstance(desc, str) else " ".join(desc)
        info["skill_name"] = fm.get("name", "")
        info["description_chars"] = len(desc)
        info["_desc"] = desc
        info["desc_tokens"] = est_tokens(desc) + est_tokens(str(info["skill_name"]))
        if str(fm.get("disable-model-invocation", "")).strip().lower() == "true":
            info["desc_tokens"] = 0  # manual-only skill: its description is not loaded into context
            info["manual_only"] = True
        if not desc:
            info["flags"].append("missing description")
        elif len(desc) < 60:
            info["flags"].append("description too short/vague (<60 chars)")
        elif len(desc) > 1024:
            info["flags"].append("description >1024 chars")
        if not info["skill_name"]:
            info["flags"].append("missing name")
        if len(lines) > SKILL_MAX_LINES:
            info["flags"].append(f"SKILL.md over {SKILL_MAX_LINES} lines")
        if est_tokens(body) > SKILL_MAX_TOKENS:
            info["flags"].append(f"body over ~{SKILL_MAX_TOKENS} tokens")
    if lines and info["emphasis"] > max(1, len(lines) / 20):
        info["flags"].append(f"heavy emphasis ({info['emphasis']} emphasis markers)")
    info["_norm_lines"] = [re.sub(r"\s+", " ", l.strip(" -*#>\t").lower())
                           for l in body.splitlines()]
    return info


def measure(items, model):
    """Replace estimates with counts from the Messages count_tokens endpoint (needs the
    anthropic package and API credentials). Each count subtracts the count of a one-character
    message, so it is the file's own tokens for that model's tokenizer."""
    try:
        import anthropic
    except ImportError:
        sys.exit("--measure needs the anthropic package (pip install anthropic) and API credentials")
    client = anthropic.Anthropic()

    def count(text):
        return client.messages.count_tokens(
            model=model, messages=[{"role": "user", "content": text or "."}]).input_tokens

    try:
        base = count(".")
    except Exception as e:  # no credentials, no network, unknown model
        sys.exit(f"--measure failed before counting anything: {e}")

    def own(text):
        return max(0, count(text) - base)

    for it in items:
        if "_abs" not in it:
            continue
        text = Path(it["_abs"]).read_text(encoding="utf-8", errors="replace")
        if it["kind"] == "memory":
            text = "\n".join(text.splitlines()[:200])[:25_000]
        it["tokens"] = own(text)
        if it.get("imports"):
            it["import_tokens"] = sum(own(Path(f).read_text(encoding="utf-8", errors="replace"))
                                      for f in it["imports"])
        if it["kind"] == "skill":
            it["desc_tokens"] = own(f"{it.get('skill_name', '')}: {it.get('_desc', '')}")
        it["measured"] = model


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--include-user", action="store_true",
                    help="also scan ~/.claude/CLAUDE.md, rules, skills, agents, commands, and this project's auto memory")
    ap.add_argument("--json", help="write full results to this file")
    ap.add_argument("--exclude", action="append", default=[],
                    help="directory to skip (repeatable)")
    ap.add_argument("--measure", action="store_true",
                    help="count real tokens with the count_tokens endpoint (anthropic package + credentials)")
    ap.add_argument("--model", default="claude-opus-5-6",
                    help="model whose tokenizer --measure uses; use the model the agent runs on")
    a = ap.parse_args()
    root = Path(a.root).resolve()
    excludes = {Path(e).resolve() for e in a.exclude}
    items = [analyze(p, k, root) for p, k in walk(root, excludes)]
    if a.include_user:
        home = Path.home() / ".claude"
        if (home / "CLAUDE.md").exists():
            items.append(analyze(home / "CLAUDE.md", "L0", root))
        for sub, kind in (("rules", "rule"), ("skills", "skill"), ("agents", "agent"), ("commands", "command")):
            d = home / sub
            if d.exists():
                for p in d.rglob("*.md"):
                    if kind == "skill" and p.name != "SKILL.md":
                        continue
                    items.append(analyze(p, kind, root))
        # Auto memory: first 200 lines or 25KB of MEMORY.md load every session (Claude Code memory docs).
        # Directory name assumed to be the project path with non-alphanumerics replaced by "-";
        # a custom autoMemoryDirectory setting is not followed.
        mem = home / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(root)) / "memory" / "MEMORY.md"
        if mem.exists():
            info = analyze(mem, "memory", root)
            loaded = "\n".join(mem.read_text(encoding="utf-8", errors="replace").splitlines()[:200])[:25_000]
            info["tokens"] = est_tokens(loaded)
            info["always_loaded"] = True
            if info.get("lines", 0) > 200:
                info["flags"].append("over 200 lines: the rest does not load")
            items.append(info)
        else:
            print(f"(auto memory not found at {mem}; check with /memory)", file=sys.stderr)

    # duplicates across files
    seen = defaultdict(set)
    for it in items:
        for l in it.get("_norm_lines", []):
            if est_tokens(l) >= 8:
                seen[l].add(it["path"])
    dups = {l: sorted(ps) for l, ps in seen.items() if len(ps) > 1}
    for it in items:
        it.pop("_norm_lines", None)
    if a.measure:
        measure(items, a.model)
    for it in items:
        it.pop("_abs", None)
        it.pop("_desc", None)

    always = sum(i.get("tokens", 0) + i.get("import_tokens", 0) for i in items if i.get("always_loaded"))
    skill_meta = sum(i.get("desc_tokens", 0) for i in items if i["kind"] == "skill")

    order = {"L0": 0, "memory": 1, "rule": 2, "skill": 3, "agent": 4, "command": 5, "mcp": 6}
    items.sort(key=lambda i: (order.get(i["kind"], 9), i["path"]))
    print(f"# Instruction surface scan: {root}\n")
    tok = f"Tokens ({a.model}, measured)" if a.measure else "~Tokens (estimate)"
    print(f"| Kind | Path | Lines | {tok} | Flags |\n|---|---|---|---|---|")
    for i in items:
        flags = "; ".join(i.get("flags", [])) or "-"
        print(f"| {i['kind']} | {i['path']} | {i.get('lines','')} | {i.get('tokens','')} | {flags} |")
    kind_word = "measured" if a.measure else "estimate"
    print(f"\n**Always-loaded {kind_word}** (root CLAUDE.md/AGENTS.md + their @imports + unscoped rules + auto memory if scanned): {always} tokens")
    print(f"**Skill metadata {kind_word}** (name+description, always loaded): {skill_meta} tokens")
    print("Note: subdirectory CLAUDE.md files load on demand and are not in the total."
          + ("" if a.measure else " Estimates are rough: use --measure or /context for numbers to act on."))
    if dups:
        print(f"\n## Duplicate lines across files ({len(dups)})")
        for l, ps in list(dups.items())[:40]:
            print(f"- \"{l[:100]}\" -> {', '.join(ps)}")
        if len(dups) > 40:
            print(f"- ... {len(dups) - 40} more (see --json)")
    flagged = sum(1 for i in items if i.get("flags"))
    print(f"\nFiles: {len(items)} | flagged: {flagged} | duplicate lines: {len(dups)}")
    if a.json:
        Path(a.json).write_text(json.dumps({"root": str(root), "items": items,
                                            "measured_with": a.model if a.measure else None,
                                            "always_loaded_tokens": always,
                                            "skill_metadata_tokens": skill_meta,
                                            "duplicates": dups}, ensure_ascii=False, indent=2))
        print(f"JSON written to {a.json}")


if __name__ == "__main__":
    main()
