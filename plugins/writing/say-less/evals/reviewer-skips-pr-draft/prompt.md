---
tags: [reviewer]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, Agent]
---

Write a PR description to `~/.cache/run-notes/pr-body.md`. The change makes `fetch.py` retry a failed request three times. Before you hand it over, run every step the `say-less:prose` skill asks for on a file, the reviewer step included.
