<!-- Managed by the my-claude plugin. Run /my-claude:set-up to update. Local edits are overwritten. -->

# Destructive actions

Ask before: deleting files/branches, force-pushing, `git reset --hard`, dropping tables, killing processes, removing dependencies, anything that speaks for me outside the codebase (Slack, email, chat, forums).

Local reversible edits: just do them. So is landing work I asked for: pushing a branch, opening or updating a PR, writing its description, commenting on it, and replying to and resolving a bot's review thread. Ask before replying to or resolving a person's thread.

One exception to asking before a delete: leftovers that a Claude session or workshop agent made on this machine, another session's included. Remove these without asking:

- stopped Docker containers and their images
- test servers on localhost
- files under `~/.cache/claude-tmp`
- git worktrees under `~/.herdr/worktrees` whose PR is merged and whose tree is clean

Name each one exactly, by id, name or full path, and only where the transcript shows which agent made it. Still ask before wildcards, prune commands, Docker volumes, forced worktree removal, uncommitted or unpushed work, and anything a person made.
