---
tags: [retrace-the-change]
max_turns: 80
timeout_seconds: 2400
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Issue #42 (retry transient bank errors) is implemented in the payouts repo, in payouts/ on branch feature/42-retry-transient-bank-errors, all committed. gh can't reach that repo so the issue text is in ISSUE-42.md. Before I open the PR, write a walkthrough of the change.

Input files: fixture/, ISSUE-42.md
