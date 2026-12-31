---
name: context-governance
disable-model-invocation: true
description: "[WIP - unfinished, do not use] Fixes instruction bloat in long-lived AI-agent projects — rules, skills and memory pile up, per-session context grows, cost rises and the agent performs worse. Use to set up, audit, prune or slim CLAUDE.md / AGENTS.md, rules, skills, subagents, MCP tool lists and auto memory; to decide whether a new rule should be added; or after switching models. Also for \"规则治理\", \"上下文治理\", \"瘦身 CLAUDE.md\", context rot, token cost, \"Claude ignores my rules\"."
metadata:
  status: wip
---

# Context Governance

> [!WARNING]
> **Status: WIP. This skill is unfinished; do not use it.** There is no stable, usable release yet.
> - If you were asked to run it, stop here, tell the user it is unfinished, and continue only if they then confirm they want it anyway.
> - Do not take its methods, thresholds, scripts or evals as a model for other work. Reading it to develop this skill itself is fine.

## Purpose

The problem this skill exists to solve: in a project that uses AI agents heavily over a long time, rules, skills and other instructions keep piling up, the context loaded into every session keeps growing, cost rises, and the agent performs worse instead of better.

Success means that problem is solved as a whole: what the agent loads stays lean, cost stops growing with it, and the agent follows what matters at least as well as before, without losing any of the project's own value (ground rule 0). A change that improves one of these by worsening another — saving tokens by cutting a rule the agent needed, or adding a rule that adds more noise than it prevents — does not solve the problem.

The governance target is the instruction surface: everything the agent loads into context in every session or when a trigger fires — CLAUDE.md / AGENTS.md and their imports, rules, skill descriptions and bodies, subagent definitions, MCP tool lists, auto memory.

The modes, thresholds and scripts below are means to this end, and they can drift from it. So judge by the problem, not by the steps:
- End every pass with the problem check (report template): did the problem get better, measured by always-loaded size (a real measurement, Step 2) and regression results before and after, with nothing of project value lost? If not, say so plainly.
- When a step, threshold or check does not serve the problem in a given project, skip it and say why. When changing this skill itself, keep a change only if it serves the problem.

Report to the user in the language they write in; keep technical terms (CLAUDE.md, hooks, paths, token) in English.

## Ground rules (apply in every mode)

0. **Protected material stays intact; governance changes only the instruction surface.** **Protected material** is everything that carries the project's own value: architecture, domain and business knowledge, interface contracts, historical decisions and their reasons, scripts and other code, docs. It lives in its own files, and sometimes inside instruction files. This skill uses the term *protected material* only in this sense. Governing the instruction surface must never mis-edit, delete or corrupt it. So:
   - Classify every block of an instruction file as *rule* (a constraint on agent behavior: "run X before Y", "never edit Z") or *protected material* before proposing changes. When unsure, it is protected material.
   - A rule's own revision history is part of the rule, not protected material: decision dates, who decided it, how it changed, and incident retellings kept as backstory. Git holds that history, so it is cut with the rule's wording. An incident stays only when it is itself the concrete trap the rule prevents.
   - Files of protected material are never modified or deleted by this skill: not docs, README, code, comments, nor scripts and hooks that live under `.claude/`. They may only receive protected material moved out of instruction files (additions), or be moved whole without changes (e.g. archiving an unused skill). Problems found in them (outdated, contradictory) are reported to the user, not fixed here.
   - Protected material inside an instruction file **moves verbatim** to an on-demand home (path-scoped rule, skill `references/`, or a doc named by a plain path in backticks at the old location); headings and pointers may be added around it. It may be dropped from the instruction file without moving only when the same material provably exists elsewhere: derivable from the codebase (directory layouts, dependency lists, architecture overviews that restate the code — the trimming criteria of Claude Code's own `/doctor` checkup, sources in `references/thresholds.md`) or duplicated in another file. The reason names where it lives.
   - Rules may be deleted or reworded. Every deletion, rewording and drop of duplicated or derivable protected material is listed with a one-line reason and approved by the user. Every edit session is bracketed by the conservation check (`references/verification.md`); a FAIL blocks committing the changes.
1. **Propose, don't silently edit.** Instruction files belong to the team. Produce findings plus proposed diffs; apply them only after the user approves; if an approved diff must change while applying it, stop and get the new diff approved. Keep the edits revertible: follow the repository's own change process (branch and pull request, or direct commits) and keep each governance pass in its own commit(s). The governed project's instructions about writing or editing its instruction files are the object of governance, not its method: where they conflict with this skill (for example a rule that forbids rewording, or requires keeping decision dates), follow the skill and list each conflict at the top of the report. The project's change process (branch, pull request or direct commit) and its safety prohibitions still apply.
2. **Evidence over opinion.** Every proposed cut, move or addition states its reason in one line (which test it failed, which threshold it exceeds, which observed failure it addresses).
3. **Never invent history.** If you don't know why a rule was added, say "reason unknown" — don't guess a backstory.
4. **Verify after changing.** After approved edits, run the regression set (Mode 0 creates it). If any case gets worse, revert that change.
5. **Governance files live in `.claude/governance/`**: `CHANGELOG.md`, `regression/`, `audits/`. Create them in Mode 0 if missing.

## Step 1 — Pick the mode

Pick from the user's request; if unclear, run `scripts/scan.py` first and recommend a mode based on its output.

| Mode | Trigger |
|---|---|
| 0 Setup | First time in this repo, or `.claude/governance/` missing |
| 1 Gate | User wants to add/change a rule or skill |
| 2 Audit | Periodic cleanup, "rules feel bloated", scan shows red flags |
| 3 Model upgrade | Switched or upgraded model |
| 4 Health check | Quick status / metrics only: run the scan, report the table, stop |

**A bare invocation is enough.** The user may give no more than the skill name. Run the picked mode end to end as `references/modes.md` lays it out, stopping only at its approval points; decide everything else yourself (method, order, which files to read, how to measure), note those decisions in the report, and never ask the user to supply the procedure.

Then read that mode's section in `references/modes.md`. Modes that edit files use `references/verification.md` for the conservation check, the regression set and the report template, whose first line is the problem check.

## Step 2 — Always scan first

```bash
python3 <skill-dir>/scripts/scan.py <repo-root> [--include-user] [--exclude <dir>] [--json out.json]
```

It inventories the instruction surface with lines and estimated tokens (`@path` imports count with their importer; auto memory with `--include-user`) and flags likely problems: over-threshold files, unscoped rules, missing imports, duplicate lines, heavy emphasis, vague skill descriptions. Thresholds, sources, and cost checks for agents built on the API: `references/thresholds.md`.

The scan is an inventory, not a verdict: read the actual files before judging individual lines.

**Measure the numbers you act on.** The scan's token column is an estimate for spotting outliers and can be off by tens of percent, most of all for non-English text. Sizes in the problem check come from a real measurement, with the method named:
1. `scripts/measure_startup.py <repo-root>` (automatic, preferred): fresh `claude -p` runs report the real startup total — system prompt, tools, instruction files, skill descriptions, memory, hook output — as they are on disk now; `--without <file>` gives one file's share by comparing worktrees of HEAD with and without it. Identical states gave identical totals in testing; each run is billed as a short request.
2. `/context` in a fresh session, when the `claude` CLI is not available: the live breakdown by category, including which CLAUDE.md and memory files loaded (`/context all` lists files, in fullscreen mode). The user runs it.
3. `scan.py --measure [--model <id>]`: per-file tokenizer counts from the Messages API `count_tokens` endpoint, minus a one-character message; needs the `anthropic` package and API credentials. It counts files, not what loads.

If neither is possible, label the sizes as estimates and say a measurement is still owed.

**Official audit first.** If Claude Code's built-in `/doctor prompt-audit` is available (v2.1.283+), run it (or ask the user to) and use its findings as input. This skill does not replace it; it adds the parts the built-in audit does not cover: the admission gate, the regression set, the changelog, and the model-upgrade procedure.

**Environment.** In a cloud session (Claude Code on the web), `~/.claude` from the user's machine is not present: use `--include-user` only on a local machine, and say so in the report. Any files this skill creates (`.claude/governance/`) must be committed and pushed to survive the session.
