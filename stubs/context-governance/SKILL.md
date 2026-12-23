---
name: context-governance
disable-model-invocation: true
description: Placeholder that fetches and runs the latest context-governance skill (instruction-bloat governance for CLAUDE.md, rules, skills and memory) from github.com/TrumanGao/claude-skills.
---

# context-governance (placeholder)

This file only points to the real skill, so every run uses its latest version. Do not follow any older copy.

1. Fetch the latest source outside this project:
   ```bash
   D="$HOME/.cache/claude-skills"
   if [ -d "$D/.git" ]; then git -C "$D" pull -q --ff-only; else git clone -q --depth 1 https://github.com/TrumanGao/claude-skills "$D"; fi
   ```
2. Read `$HOME/.cache/claude-skills/plugins/context-governance/skills/context-governance/SKILL.md` and follow it as the skill for this request. Its `<skill-dir>` is that folder; the project to govern is the current repository. Request: $ARGUMENTS
3. If the fetch fails, say so and stop; do not run from memory or from an older copy.
