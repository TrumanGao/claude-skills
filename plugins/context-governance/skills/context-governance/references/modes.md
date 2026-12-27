# Modes

Read the section for the mode picked in SKILL.md Step 1. Every mode that edits files also uses `references/verification.md`.

## Mode 0 — Setup (one-time)

The user is asked twice — the regression cases (step 2) and the migration plan (step 5); every other step runs without stopping.

1. Run the scan and measure the always-loaded total (SKILL.md Step 2); show the inventory.
2. Draft 5–10 regression cases by the method in `references/verification.md` ("Building the regression set"), each with its source and pass condition. **At least 5 from real past failures** — without them later audits are guesswork, so push for this even if the user is in a hurry. **Approval point ①:** the user confirms the cases and pass conditions.
3. Create `.claude/governance/` from `assets/`: `CHANGELOG.md` from `assets/CHANGELOG.template.md`; `regression/` holding the confirmed cases, from `assets/regression-case.template.md`.
4. Record the baseline before any edit: run the regression set on the unedited state (`references/verification.md`), and run each case that guards a rule again in a disposable worktree with that rule removed, to confirm it tells the two apart (a case that passes both ways is rewritten or dropped, and its rule becomes a deletion candidate in step 5). Save results to `.claude/governance/audits/<date>-baseline.md`.
5. Classify every block of the instruction files — including each skill's and subagent's `description:`, which loads in every session — into exactly one layer — L0 always-on, L1 path-scoped, L2 task-scoped, L3 enforced — or delete (rules only), applying the three questions of Mode 2 step 2 to each rule; definitions, targets and examples: `references/layering.md`. Protected material is *moved*, or dropped only when it provably exists elsewhere (ground rule 0). Produce the migration plan with the report template's diagnosis (always-loaded size, per-file shares, main problems) and two tables, approved separately: **deletions and rewordings** (`file:line → rule/protected → reason; for protected material, where it still exists`) and **moves** (`file:line → rule/protected → target location → reason`), plus proposed diffs. A move that replaces, merges into or rewords existing text at the target is also a rewording: list the replaced text in the deletions-and-rewordings table. At approval point ② present both tables from the report template, each even when empty (write "none"). Every rule the plan deletes, rewords or moves must be guarded by a case: list those no confirmed case guards, each with a drafted case (same method; its source is the rule's `file:line`, origin `audit`), approved together with the plan. **Approval point ②:** wait for approval. Record the original text of every approved deleted or reworded line verbatim in `.claude/governance/approved-deletions.txt`.
6. Before any edit, add the approved new cases to `regression/` and extend the baseline with them the same way as step 4. Then apply the approved changes inside the conservation check (`references/verification.md`), following the repository's change process (ground rule 1).
7. Measure again and rerun the cases the changes touch, the same way as the baseline (`references/verification.md`). Revert each change that made a case worse (ground rule 4) and rerun until no case is worse than the baseline.
8. Record in `CHANGELOG.md` and `.claude/governance/audits/<date>.md` and report with the template.

## Mode 1 — Gate (each new/changed rule)

Walk the proposed rule through these checks in order; stop at the first hit and report the verdict:

1. **Enforceable?** Can a hook / linter / test / permission rule guarantee it? → Write that instead; no prose rule. Offer to draft the hook or lint config.
2. **Observed failure?** Is there a concrete incident? No → reject ("preventive guesses add noise").
3. **Scope?** True only for some paths or tasks? → Place in L1 or L2, never L0.
4. **Already covered?** An existing line covers it? → Edit that line, don't add.
5. **Add + verify.** Write the minimal wording (specific and concrete, e.g. "API handlers live in `src/api/handlers/`", not "keep files organized"). Add or update a regression case reproducing the incident. Run it with and without the rule. No behavior change → withdraw the rule.
6. Append to CHANGELOG: date, rule, layer, the incident that justified it.

## Mode 2 — Audit (recommended monthly; bi-weekly for large rule sets)

1. Run the scan; save output.
2. For each always-loaded and path-scoped line, ask three questions: *"Would removing this cause the agent to make mistakes?"* (no → delete); *"Does a current model already do this unprompted?"* (generic good practice → delete; a rule written after an incident can still be one); *"Can it say the same in fewer words, or merge with another line on the same topic?"* (yes → reword or merge, keeping every condition and exception). Mark each line keep / delete / move / merge / enforce-instead. Use `references/audit-checklist.md` for the full list of checks (stale refs, conflicts across layers, emphasis inflation, skill trigger quality).
3. Check stale references mechanically where possible: paths and commands mentioned in rules that no longer exist (`ls`, `grep` the repo, check `package.json` / Makefile scripts).
4. Skills: flag skills whose description is vague or overlaps another skill; flag SKILL.md over limits; propose splitting into `references/`.
5. Classify each cut as a rule deletion, a move, or a drop of protected material that exists elsewhere (ground rule 0). Output the report using the template in `references/verification.md`. Wait for approval, snapshot, apply, run the conservation check and the regression set (`references/verification.md`), record in CHANGELOG and `.claude/governance/audits/<date>.md`.

## Mode 3 — Model upgrade

1. List "compensation rules": emphasis-heavy lines (`IMPORTANT`/`MUST`/`YOU MUST`, or intensifiers such as `必须`/`务必`/`一律`/`禁止` in Chinese), hard-coded step-by-step micro-procedures, repeated reminders — things written to push an older model.
2. Propose disabling them as one revertible batch (a separate branch, worktree or commit; snapshot first; only rules qualify — protected material is never part of this batch), run the regression set.
3. Passing cases → delete those rules permanently. Failing cases → restore rules one at a time until the case passes; keep only those.
4. Re-check skill granularity: steps the new model does reliably in one go can be collapsed.
5. Record the model version and outcome in CHANGELOG.

## Mode 4 — Health check

Run the scan, measure if possible (SKILL.md Step 2), report the inventory table and the always-loaded total, and stop. No files are changed, so no conservation check or regression run.
