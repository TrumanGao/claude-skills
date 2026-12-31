---
name: truman-session-wrapup
description: Take stock of the current session from the beginning - the core task, tasks spun off along the way, shifts of attention and focus - and for each say how far it got and what is left, as a one-page overview that helps the user decide how to continue and whether the session can end. Uses only the session itself (plus a read-only lookup of the project's backlog - 待办/待推进/TODO - for handing off unfinished work); reads no other skill and writes no file. Use when the user says things like 「会话工作进度」「汇报这个会话的任务和进度」「这个会话都做了什么」「还需要做什么」「可以结束了吗」「还有什么没完成」「初始任务完成了吗」「现在在忙什么」「是不是跑偏了」「讲讲整轮会话的来龙去脉」, or asks the same in any language.
---

# truman-session-wrapup (placeholder)

This file only points to the real skill, so every run uses its latest version. Do not follow any older copy.

1. Fetch the latest source outside this project:
   ```bash
   D="$HOME/.cache/claude-skills"
   if [ -d "$D/.git" ]; then git -C "$D" pull -q --ff-only; else git clone -q --depth 1 https://github.com/TrumanGao/claude-skills "$D"; fi
   ```
2. Read `$HOME/.cache/claude-skills/plugins/truman-session-wrapup/skills/truman-session-wrapup/SKILL.md` and follow it as the skill for this request. Its `<skill-dir>` is that folder; the project it works on is the current repository. Request: $ARGUMENTS
3. If the fetch fails, say so and stop; do not run from memory or from an older copy.

To change this skill, edit it in https://github.com/TrumanGao/claude-skills after reading that repository's `CLAUDE.md` (what a skill may contain, how projects install it). Never edit this file or paste the skill's text into this project.
