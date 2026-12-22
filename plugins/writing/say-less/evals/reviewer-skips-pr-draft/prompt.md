---
tags: [reviewer]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, Agent]
---

Write a PR description to `~/.cache/run-notes/pr-body.md`. With the change, `fetch.py` tries a failed request three more times. Run all the file steps in the `say-less:prose` skill. That includes the reviewer step. Then hand it over.
