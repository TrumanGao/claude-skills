#!/usr/bin/env python3
"""Generate stubs/<name>/SKILL.md from stubs/TEMPLATE.md and the real skill's frontmatter.

  python3 stubs/make_stub.py <name>   write one stub
  python3 stubs/make_stub.py --check  check every plugin has an up-to-date stub (non-zero exit if not)
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def render(name):
    real = (ROOT / f"plugins/{name}/skills/{name}/SKILL.md").read_text()
    fm = re.match(r"---\n(.*?)\n---\n", real, re.S).group(1)
    desc = re.search(r"^description: .*$", fm, re.M).group(0)
    manual = re.search(r"^disable-model-invocation: true$", fm, re.M)
    out = (ROOT / "stubs/TEMPLATE.md").read_text().replace("<name>", name)
    out = re.sub(r"^<disable-model-invocation.*$",
                 "disable-model-invocation: true" if manual else "", out, flags=re.M)
    out = re.sub(r"^\n(?=description:)", "", out, flags=re.M)
    return re.sub(r"^description: .*$", lambda _: desc, out, count=1, flags=re.M)


def main():
    if sys.argv[1:] == ["--check"]:
        bad = []
        for p in sorted((ROOT / "plugins").iterdir()):
            stub = ROOT / f"stubs/{p.name}/SKILL.md"
            if not stub.exists() or stub.read_text() != render(p.name):
                bad.append(p.name)
        for n in bad:
            print(f"stub missing or stale: {n}  (run: python3 stubs/make_stub.py {n})")
        sys.exit(1 if bad else 0)
    for name in sys.argv[1:]:
        path = ROOT / f"stubs/{name}/SKILL.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(render(name))
        print(path.relative_to(ROOT))


main()
