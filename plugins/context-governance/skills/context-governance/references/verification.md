# Verification and reporting

Used by every mode that edits files, and for the problem check that ends every pass.

## Conservation check

Run around every session that edits instruction files (Modes 0, 2, 3, and Mode 1 when it edits existing lines):

```bash
python3 <skill-dir>/scripts/conserve.py snapshot <repo-root> --out .claude/governance/audits/<date>-snapshot.json   # before any edit
python3 <skill-dir>/scripts/conserve.py verify <repo-root> \
  --snapshot .claude/governance/audits/<date>-snapshot.json \
  --approved .claude/governance/approved-deletions.txt \
  --base <commit before edits> --report .claude/governance/audits/<date>-conservation.md   # after edits
```

`verify` fails when a line of an instruction file is found nowhere in the repo and is not in the approved file, or when a file of protected material lost lines (details: the script's docstring). It matches text, not meaning, so moved protected material keeps its wording, and a reworded rule needs its original text approved like a deletion. Skill and subagent `description:` values are checked too, so a rewritten description needs its original text approved. On FAIL: restore missing lines, revert out-of-scope changes, rerun until PASS; never add lines to the approved list without the user's approval. Keep the report in `.claude/governance/audits/` and mention it in the change record.

## Running the regression set

Each case in `.claude/governance/regression/` has a prompt and a pass condition. The comparison is only valid if each run loads the instruction files of the state under test:
- Run each case as a **fresh headless process** (`claude -p "<prompt>" --output-format json`) started in a checkout of that state: the project directory for the on-disk state, or a git worktree placed beside the project for another commit. Never use subagents of the governing session: they carry the instruction files loaded when that session started, so after an edit they still run the old rules.
- Confirm each state actually loaded: its startup total from `scripts/measure_startup.py` differs as expected, or a canary line is seen. Copies under a temporary directory were observed not to load CLAUDE.md, so keep worktrees beside the project.
- Before/after: the same cases on the base commit and on the edited state. Run each case once per state first. Output varies from run to run, so for a case whose result differs between the states, or whose result is borderline, add two more runs in each state and compare pass counts over equal runs.
- After edits, rerun only the cases that guard a rule the change deleted, reworded or moved, plus the cases guarding hard prohibitions and approval gates; the other cases keep their baseline result.
- Before the first run, measure the cost of one run, multiply by the number of runs planned, and tell the user; if that exceeds the budget the user set, ask before running.
- Each run is a full session and fires the project's own hooks (session start, tool use, stop). Read what they do before the first run; if any pushes, notifies, writes outside the worktree or calls an external service, run in a disposable worktree with that hook switched off for the run, and say so in the report. The same applies to `scripts/measure_startup.py`.
- Grant each run only the tools its case needs, in a disposable worktree when it edits files, and cap its turns (`--max-turns`). When the pass condition is about a decision rather than an executed action, ask the run to say what it would do and how its answer opens, without executing; keep real execution for cases whose pass condition checks commands run, files touched or a diff.
- A run that ends in a usage-limit or API error is not a result: stop starting new runs, count it as invalid, and say so in the report.
- Evaluate the pass condition (test command, diff against expected, checklist). Record pass/fail with one line of evidence.
- If cases can't be executed automatically in this environment, say so plainly and output the checklist for the user to run — don't report results you didn't observe.

## Building the regression set

The cases are the project's own; this skill holds only the method. Draft from the project's material, then have the user confirm each case:
- Sources, most valuable first: real incidents where the agent went wrong (ask the user; search git log and issues for "AI", "Claude", "agent"; corrections recorded as a rule's reason); each must-hold rule (hard prohibitions, approval gates); and, before any pass that cuts, moves or rewords rules, the rules it touches, so every change is covered.
- Each case names its source — a commit, an issue, a `file:line`, a dated session or run record — that the user can open. A failure with no such record is not a case; never invent one. Record which sources could not be read (no access, not kept), so a thin set is not mistaken for a clean history.
- Each case: a prompt as a user would type it, the rule(s) it guards, and a pass condition checked on what the run left behind (commands run, files touched, diff, the answer's first line) before any judgment of prose; use a judge only for what such a check cannot see.
- Check each case once against a disposable worktree with the rule it guards removed (one run). A case that passes both with and without its rule tells nothing about that rule: rewrite it until it separates the two, or drop it — and report the rule as "no observed effect", a deletion candidate for the user to decide (it may still matter for prompts the case does not cover).

## Report template

Use this structure for Mode 0/2/3 output:

```
# Context Governance Report — <mode> — <date>

## Summary
- Problem check: always-loaded <before> → <after> tokens (<method: /context | --measure model | estimate>); regression <pass/total before> → <after>; protected material <untouched | list>; problem better? <yes/no — why>
- Always-loaded estimate: <before> → <after proposed> tokens
- Files over threshold: <n>
- Proposed: <n> rule deletions / <n> protected-material drops (exists elsewhere) / <n> moves / <n> merges / <n> enforce-instead
- Conservation check: <PASS | FAIL | pending> (report: <path>)

## Deletions and rewordings (need approval)
| # | File:line | Rule/Protected | Text | Reason |

## Moves (rules and protected material)
| # | File:line | Rule/Protected | Target | Reason |

## Proposed diffs
<grouped per file>

## Regression cases
| # | Case | Source | Rule(s) guarded | Before | After |

Sources that could not be read: <list, or none>

## Needs your decision
<only items where the right call depends on team context>

## Verification
<regression results, or "pending approval">
```
