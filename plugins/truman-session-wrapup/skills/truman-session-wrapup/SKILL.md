---
name: truman-session-wrapup
description: Take stock of the current session from the beginning - the core task, tasks spun off along the way, shifts of attention and focus - and for each say how far it got and what is left, as a one-page overview that helps the user decide how to continue and whether the session can end. Uses only the session itself (plus a read-only lookup of the project's backlog - 待办/待推进/TODO - for handing off unfinished work); reads no other skill and writes no file. Use when the user says things like 「会话工作进度」「汇报这个会话的任务和进度」「这个会话都做了什么」「还需要做什么」「可以结束了吗」「还有什么没完成」「初始任务完成了吗」「现在在忙什么」「是不是跑偏了」「讲讲整轮会话的来龙去脉」, or asks the same in any language.
---

# Session wrap-up: what this session did, where it stands, what is left

The goal is one overview of the whole session, so the user can decide how to continue or whether to stop. Use only what is in this session, except for locating the project's backlog (see Unfinished items), which is read-only. Do not call other skills and do not write any file.

Answer in the user's language.

If the same message carries another request ("commit first", "you do this one"), do it first, then take stock. Answer any follow-up question at the matching place in the stock-take.

## Step 1: read the whole session

A compaction summary drops the user's own words and the decisions made along the way; use it only as an index. Read from the start of the session to now:

- If the session was compacted and the summary gives the path of the full transcript (Claude Code writes "read the full transcript at ..."), read every user message in that file, and the replies where needed.
- If it was never compacted, the context is the whole conversation; read it from the top.
- If it was compacted and the transcript cannot be read, open the stock-take with: "Only the compacted context was available; earlier parts may be missing."

## Step 2: trace the thread

Identify:

- **Core task**: what the user set out to do at the start, quoted in their words. If the goal or the bar changed later, the latest one counts.
- **Derived tasks**: newly asked for along the way, or needed first to finish the core task.
- **Shifts of attention**: things unrelated to the core task that cut in.
- **Course changes**: where the approach changed, at which step, and why.

First tell the story in three to six plain sentences: where it started, where it turned and why, where it stands now.

## Step 3: take stock by task

List by task, not as a timeline. The core task comes first; order the rest by how they relate to it. For each task give:

- what it is, and whether it is core, derived, a shift, or a course change;
- why it was done (which thing the user said, or what was found);
- status: done / half done / parked / dropped; for anything not done, what is missing;
- what it produced, and the evidence that it worked;
- who does what next.

Leave out what does not apply; do not fill boxes for their own sake. Check state that changes over time (merged or not, released or not, replied or not) right now before writing it; if it cannot be checked, write "not re-checked".

When the recent work drifts further from the core task, or keeps growing, say so in one separate sentence: what it does for the core task, whether it is worth continuing, and whether it broke anything that worked before.

## Unfinished items

For each: where it stopped, what is left, whether the user must decide anything, who picks it up.

- "I will continue" is only for things done before this session wraps up. Nobody follows up once the session ends, so cross-session work must be handed off: if a session is responsible for tracking pending work, send it a message; if not, draft entries for the project's backlog. Say in the answer whom it was handed to and whether they replied.
- To find the backlog, first follow what the project's instruction files (CLAUDE.md, AGENTS.md and the files they import) say about pending work. If they name none, look for files or folders whose name or top heading is one of 待办, 待推进, 待处理, 未完成, 遗留, TODO, todo, backlog, pending, open items, follow-ups. Use the one the project actually keeps up to date, and give its path with the drafted entries; match its existing format, numbering and fields. If several match, say which one you chose and why; if none exists, say so and give the entries in the answer only.
- For anything waiting on someone else or an outside condition, say what it waits for and when work can resume.
- For anything that belongs to another session, name that session.
- Anything that can be done right now with no reason not to, do it now and leave it off the list. Do not stop and wait idly.

## Conclusion (required)

1. **What is lost if the session stops now**: uncommitted changes, unsent messages, conclusions that exist only in this session, items marked as followed by this session but not handed off.
2. **Can it end**: "Can end" (core task done, or its gap clearly explained, and nothing half done), or "Continue" plus the first step to take.
