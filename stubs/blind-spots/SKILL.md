---
name: blind-spots
description: Finds things the user has not mentioned and would lose by missing - a window about to close, a duty that starts silently, a party nobody told, a step that must come first - by combining the conversation, the material in the working environment and live sources, then reports only the ones that matter to this user. Works in any domain (health, insurance, moving, jobs, study, contracts, money, projects). Use when the user asks 「我还漏了什么」「有什么没想到的」「还有什么要注意的」「有什么坑」「第一次做 X 要注意什么」「盲点」「查漏补缺」, "what am I missing", "anything I should watch out for", or asks the same in any language; and when the user is settling a plan, a contract or a change of circumstances (moving, changing job or insurance, surgery, travel) and wants it checked for gaps. Not for listing tasks already recorded, and not for how-to questions where the user already knows what to ask.
---

# blind-spots (placeholder)

This file only points to the real skill, so every run uses its latest version. Do not follow any older copy.

1. Fetch the latest source outside this project:
   ```bash
   D="$HOME/.cache/claude-skills"
   if [ -d "$D/.git" ]; then git -C "$D" pull -q --ff-only; else git clone -q --depth 1 https://github.com/TrumanGao/claude-skills "$D"; fi
   ```
2. Read `$HOME/.cache/claude-skills/plugins/blind-spots/skills/blind-spots/SKILL.md` and follow it as the skill for this request. Its `<skill-dir>` is that folder; the project it works on is the current repository. Request: $ARGUMENTS
3. If the fetch fails, say so and stop; do not run from memory or from an older copy.

To change this skill, edit it in https://github.com/TrumanGao/claude-skills after reading that repository's `CLAUDE.md` (what a skill may contain, how projects install it). Never edit this file or paste the skill's text into this project.
