---
name: blind-spots
description: Finds things the user has not mentioned and would lose by missing - a window about to close, a duty that starts silently, a party nobody told, a step that must come first - by combining the conversation, the material in the working environment and live sources, then reports only the ones that matter to this user. Works in any domain (health, insurance, moving, jobs, study, contracts, money, projects). Use when the user asks 「我还漏了什么」「有什么没想到的」「还有什么要注意的」「有什么坑」「第一次做 X 要注意什么」「盲点」「查漏补缺」, "what am I missing", "anything I should watch out for", or asks the same in any language; and when the user is settling a plan, a contract or a change of circumstances (moving, changing job or insurance, surgery, travel) and wants it checked for gaps. Not for listing tasks already recorded, and not for how-to questions where the user already knows what to ask.
---

# Blind spots

Find what the user does not know to ask about. Something they already raised, planned or recorded is not a blind spot, unless what they recorded is wrong or would fail.

Judge the result by whether each item deserves the user's attention. One item that changes what they do beats a complete list.

Answer in the user's language.

## 1. Establish the situation

What applies to someone is decided by their circumstances, so learn these first, as far as the question needs them:

- where they are and where they will be; dates already fixed
- their status and roles (legal status, student, employee, tenant, patient, policyholder), when each starts and ends
- what they have already decided, signed, paid, cancelled or ruled out
- who is on the other side of each arrangement
- the next step that cannot be undone, and when it happens

Get them from the conversation, then from whatever the environment offers: its instruction files say how material is organised; follow them, search file names and contents, and open the originals. Prefer a source document over a note about it, and the newest over older ones.

If a missing fact would change the result and cannot be found, ask for it. Otherwise state the assumption and go on. Never assume a choice the user has yet to make; an open choice may itself be the blind spot.

## 2. Look for candidates

Read the checklist in `references/` for every domain the situation touches. Checklists are a floor, not the scope. For any domain, with or without one, ask:

- **What ends, and what starts?** At each change of status or place: what lapses, what must overlap, what duty begins without anyone announcing it?
- **Who has not been told?** Which parties still act on the old address, insurer, employer, account or plan?
- **What has to come first?** Queues, approvals, things impossible after access, coverage or presence ends. A notice period or a waiting time is its own item with its own start date, earlier than the event it serves: read every contract in play for one, and leave margin where the wait is an estimate.
- **What does the signed text say?** Read the clauses that bind the next step, and compare them with what the user plans or is about to declare.
- **Which plan rests on an unchecked belief?** Look at recorded plans too: wrong date, wrong party, superseded fact.
- **What collides?** Two plans on one day, or one plan that breaks a condition of another.
- **What does it cost beyond the visible price**, and what is owed to the user that nobody will volunteer?
- **What do people who handle this every week check** that a careful first-timer would not?
- **Is there another route** that removes the problem?

## 3. Filter against this user

Collect widely, report narrowly. Keep a candidate only if all are true:

1. **It applies to them.** Test it against the facts from step 1. An arrangement that has ended, a rule for a status they do not hold, or an option they have used up or ruled out is irrelevant, however important it is in general. When a source of the user's ends, what matters is who must be told and what must be saved, not how that source will change later.
2. **They have not already handled it.** Search their records before saying so.
3. **Missing it has a real cost**: money, health, legal status, a right, a relationship, or a window that does not reopen.
4. **There is something to do**, now or on a known date.

If you cannot tell whether an item applies and the cost would be high, keep it and say what would settle it. Drop the rest. There is no target number: report as many as pass, including none.

## 4. Verify what carries weight

For every item kept, check the facts it rests on: the user's own documents for their situation, official sources for rules, dates, fees and thresholds. Say which it is. A search summary is a lead, not a source; open the page. Do not put personal details into searches. What could not be verified is marked as such, with who can confirm it.

Verification often kills a candidate. Drop it then; it goes in the ruled-out list of the report, not among the findings as a softened warning.

## 5. Report

Order by what is hardest to undo, then by how soon the window closes. For each item:

- the blind spot as a plain statement of fact, not a topic ("the certificate you are about to sign says you hold no company property", not "exit paperwork")
- why it applies to this user, and what happens if missed
- what to do, by when, with the exact place, number or wording
- the source

End with **Checked and ruled out**: each candidate that took real research and was dropped, one line each, with what was dropped and why it does not apply or does not matter here, and what would make it apply again if that could happen. The work is done, and the user can catch a wrong exclusion. Leave out candidates dropped at a glance; omit the section if there are none.

Say in one line what the check covered and what it could not see. If the environment keeps a record of pending work and its rules allow, record the items there.

## 6. Learn from misses

A miss is an item found late, by the user or by events, that this skill should have caught. When one shows up, or a run finds something important that no checklist would have led to:

1. State it as a general check: what to look at and why, without the case it came from.
2. Put it in the checklist of its domain; create `references/<domain>.md` when the domain has none.
3. Merge with an existing line where possible. If the general questions in step 2 already cover it, change nothing.
4. Show the user the wording. After they agree, edit the source repository this skill is maintained in, following its instruction files, never a copy or cache. Without write access, give them the text.

## Standard for this skill's own text

Applies to every edit of this file and of `references/`:

- Anyone in any environment can use it. No personal facts, names, paths, repositories, accounts, configuration files, or references to other skills; say what information is needed and let the model find it where it runs.
- No case, date, price or rule of one place written as if general. Rules that differ by place or change over time are written as something to look up.
- A check says what to look at and what goes wrong otherwise. Leave out what a capable model does anyway.
- The scope of one request belongs to that request and is not written here.
- No numeric limit without a reason.
