---
name: <name>
<disable-model-invocation: true  -- only if the real skill has it>
description: <the real skill's description, copied verbatim>
---

# <name> (placeholder)

This file only points to the real skill, so every run uses its latest version. Do not follow any older copy.

1. Fetch the latest source outside this project:
   ```bash
   D="$HOME/.cache/claude-skills"
   if [ -d "$D/.git" ]; then git -C "$D" pull -q --ff-only; else git clone -q --depth 1 https://github.com/TrumanGao/claude-skills "$D"; fi
   ```
2. Read `$HOME/.cache/claude-skills/plugins/<name>/skills/<name>/SKILL.md` and follow it as the skill for this request. Its `<skill-dir>` is that folder; the project it works on is the current repository. Request: $ARGUMENTS
3. If the fetch fails, say so and stop; do not run from memory or from an older copy.

To change this skill, edit it in https://github.com/TrumanGao/claude-skills after reading that repository's `CLAUDE.md` (what a skill may contain, how projects install it). Never edit this file or paste the skill's text into this project.
