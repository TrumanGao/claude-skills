# Layering guide

## L0 — always-on (CLAUDE.md / AGENTS.md; target ≤ 200 lines per file)
Keep:
- Build / test / lint commands the agent can't guess
- Non-default conventions (branch naming, commit format)
- Hard prohibitions with a one-clause reason ("Never edit `db/migrations/` — applied migrations are immutable")
- Definition of done ("done = tests pass + lint clean")
- Pointers: "Payment rules: see `docs/payments.md`"

Remove from L0 — rules are deleted; protected material is moved, or dropped only when it exists elsewhere:
- Generic virtue statements ("follow SOLID", "write clean code") and practices a current model follows unprompted → delete (rule)
- Decision dates, change logs and backstory inside rules → delete (git holds them)
- Rules inferable from code or tooling → delete (rule)
- Directory tours, file-by-file descriptions, dependency lists, architecture overviews → drop when they only restate what the code shows; move the parts that hold knowledge not visible in code (rationale, pitfalls); move when unsure
- Pasted API docs → move to `docs/`, leave a path pointer
- Frequently changing facts (versions, owners, sprint goals) → move to the doc that owns them

Rule vs protected material: a rule tells the agent what to do or not do; protected material tells anyone what is true about the project (why a design exists, business invariants, contracts). Protected material moves verbatim; it is dropped from an instruction file only when it is derivable from the codebase or duplicated in another file, with the user's approval. Outdated or contradictory protected material is reported, not fixed by governance.

Keep one source of truth. Claude Code can read a repository's AGENTS.md in place of CLAUDE.md (see the AGENTS.md section of https://code.claude.com/docs/en/memory); if both exist, don't duplicate text between them.

`@path` imports organize a long file but do not reduce context cost: imported files load together with the CLAUDE.md that imports them. To actually cut always-on tokens, move always-loaded text to path-scoped rules or skills, or replace it with a plain path in backticks (`` `docs/x.md` ``), which is not imported and lets the agent read the file only when needed.

A project CLAUDE.md may live at `./CLAUDE.md` or `./.claude/CLAUDE.md`. Files in the launch directory and its parents load at launch; files in subdirectories load on demand.

## L1 — path-scoped (`.claude/rules/*.md`)
```markdown
---
paths:
  - "src/api/**"
---
- Handlers return `Result<T, ApiError>`; never throw across the boundary.
```
One file per module/concern. A rules file without `paths:` is always loaded — treat it as L0 and count it against the L0 budget.

A path-scoped rule loads only when a matching file is read with the Read tool; a file reached another way (e.g. `cat` in a shell) does not load it. Before moving a rule here, add a regression case that reaches the file the way the agent normally does.

## L2 — task-scoped (skills)
Use for procedures: release process, migration recipe, incident runbook, code-review checklist. Description must state *what* and *when* concretely; body ≤ 500 lines; long material in `references/` with an explicit "read X when Y" pointer.
Move a qualifier or detail of an always-on rule only to a file that loads in the tasks where the rule applies; a file read only when editing rules does not count.

## L3 — enforced
| Rule type | Mechanism |
|---|---|
| Formatting, import order, naming | Linter / formatter, run in hook or CI |
| "Never touch path X" | Permission deny rule or PreToolUse hook |
| "Run tests before finishing" | Stop hook running the test command |
| "Don't commit secrets" | Pre-commit secret scanner |
After enforcement works, delete the prose rule (or reduce it to a one-line pointer if the reason helps the agent plan).

## Decision order on conflict
Enforced mechanism > path-scoped rule > always-on rule > skill. More specific beats more general.
