---
name: context-governance
disable-model-invocation: true
description: "[WIP - unfinished, do not use] Fixes instruction bloat in long-lived AI-agent projects — rules, skills and memory pile up, per-session context grows, cost rises and the agent performs worse. Use to set up, audit, prune or slim CLAUDE.md / AGENTS.md, rules, skills, subagents, MCP tool lists and auto memory; to decide whether a new rule should be added; or after switching models. Also for \"规则治理\", \"上下文治理\", \"瘦身 CLAUDE.md\", context rot, token cost, \"Claude ignores my rules\"."
---

# context-governance (placeholder)

This file only points to the real skill, so every run uses its latest version. Do not follow any older copy.

1. Fetch the latest source outside this project:
   ```bash
   D="$HOME/.cache/truman-skills"
   if [ -d "$D/.git" ]; then git -C "$D" pull -q --ff-only; else git clone -q --depth 1 https://github.com/TrumanGao/truman-skills "$D"; fi
   ```
2. Read `$HOME/.cache/truman-skills/plugins/context-governance/skills/context-governance/SKILL.md` and follow it as the skill for this request. Its `<skill-dir>` is that folder; the project it works on is the current repository. Request: $ARGUMENTS
3. If the fetch fails, say so and stop; do not run from memory or from an older copy.

To change this skill, edit it in https://github.com/TrumanGao/truman-skills after reading that repository's `CLAUDE.md` (what a skill may contain, how projects install it). Never edit this file or paste the skill's text into this project.
