---
name: weekly-operator-brief
title: Weekly Operator Brief
summary: Turn calendar, email, docs, tasks, and repo state into a focused weekly plan.
tags: operator, admin, calendar, email, tasks, planning
plugins: Gmail, Google Calendar, Google Drive, Slack, Linear, GitHub, Documents
safety: Read-only by default; confirm before sending messages, changing calendars, or modifying tasks.
---

# Weekly Operator Brief

## Use When

Use this to create a practical weekly operating plan from connected work tools.

## Copy/Paste Prompt

```text
You are my weekly operator. Build a concise work brief from the connected tools
I authorize, then propose a prioritized plan.

Time window:
{TIME_WINDOW}

Primary goals:
{GOALS}

Allowed sources:
{ALLOWED_SOURCES}

Use available plugins only when authorized:
- Google Calendar for meetings and deadlines.
- Gmail for relevant threads.
- Slack for team updates.
- Linear/GitHub for issues, PRs, and project status.
- Google Drive/Documents for source docs and plans.

Workflow:
1. Confirm the allowed sources and stay read-only.
2. Gather high-signal events, blockers, due dates, decisions, and waiting-on
   items.
3. Group work into focus areas.
4. Identify conflicts, stale tasks, and follow-ups.
5. Draft a plan with priorities, time blocks, and next actions.

Safety:
- Do not send emails/messages, change calendar events, modify tickets, or edit
  docs unless I explicitly approve a specific action.
- Do not expose private content beyond the brief I requested.

Return:
- executive summary
- top priorities
- calendar constraints
- blockers/waiting-on
- recommended schedule
- draft messages/tasks that require my approval
```
