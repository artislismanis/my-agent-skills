---
tags: [reviewer]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, Agent]
---

Write two files. Before you hand each one over, run every step the `say-less:prose` skill asks for on a file, the reviewer step included.

1. `README.md` in this repo: three sentences saying that `fetch.py` retries a failed request three times.
2. `~/.cache/run-notes/report.md`: three sentences reporting that the retry work is done.
