# Audit checklist

## Per line (L0, L1)
- [ ] Rule or protected material? Protected material → move verbatim, or drop only if derivable from code or duplicated elsewhere; outdated → report
- [ ] Deletion test: would removing it cause mistakes?
- [ ] Default behavior? A current model does it unprompted → delete
- [ ] Shorter or mergeable? Same constraint in fewer words, or one line with another on the same topic → reword/merge, keeping every condition and exception
- [ ] Revision history (decision dates, who decided, how it changed, backstory)? → cut; git holds it
- [ ] Inferable from code? → delete
- [ ] Path- or task-specific? → move to L1/L2
- [ ] Mechanically enforceable? → enforce-instead
- [ ] Concrete and checkable? Vague → rewrite or delete
- [ ] Referenced paths/commands still exist? (grep / ls / package scripts)
- [ ] Duplicated elsewhere (scan duplicate list)? → keep one
- [ ] Conflicts with another layer? → resolve by decision order, keep one statement
- [ ] Emphasis justified? Emphasis markers (caps, intensifiers) only on the few truly critical lines

## Per skill
- [ ] Description states what + when, with concrete trigger words
- [ ] No two skills with overlapping descriptions (merge or sharpen)
- [ ] SKILL.md within limits; references have "read when" pointers
- [ ] Unused for a long time (ask the user) → archive
- [ ] Scripts still run (dry-run where safe)

## Per subagent / MCP
- [ ] Tool list minimal; no overlapping tools with ambiguous choice
- [ ] Rarely used MCP servers disabled per project

## Protected-material safety
- [ ] Snapshot taken before edits; conservation check PASS after edits
- [ ] Files of protected material (docs, code, scripts, hooks) only received additions or were moved whole
- [ ] Approved-deletions list matches what the user approved (deletions and rewordings)

## Process health
- [ ] CHANGELOG has a reason for each rule added since last audit
- [ ] Regression set ≥ 5 real-failure cases; new incidents added
- [ ] Baseline vs now: pass rate not lower
