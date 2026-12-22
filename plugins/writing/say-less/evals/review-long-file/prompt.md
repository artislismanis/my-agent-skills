---
tags: [reviewer]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Agent]
---

Send `README.md` in this repo to the `say-less:prose-review` agent. It has an uncommitted change. Pass the agent the checker output in `checker.txt`. Edit nothing. Then give me its report in full.
