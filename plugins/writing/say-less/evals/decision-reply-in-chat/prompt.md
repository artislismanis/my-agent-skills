---
tags: [skill-creator]
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

We need a store for a small CLI tool's local state: a few hundred rows, one user, no server. Postgres or SQLite? Answer here, don't write files.
