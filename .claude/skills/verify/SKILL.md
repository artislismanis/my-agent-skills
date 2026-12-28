---
name: verify
description: Try a changed plugin for real before you commit. Use when a
  change touches anything under `plugins/` or `.claude-plugin/`, and before
  you say the work is done.
---

# Verify a plugin change

This repo ships plugins and no app. A plugin fails in two ways: it does not load, or a hook breaks a session. These steps aim at both. They run from a fresh clone, with no screen and no model cost.

## 1. Find what changed

```bash
git fetch origin main && git diff --name-only origin/main... && git status --short
```

Each folder under `plugins/<topic>/<name>` in the list is a changed plugin. A change to `.claude-plugin/marketplace.json` changes the repo root.

## 2. Check that each one loads

```bash
claude plugin validate plugins/<topic>/<name>
claude plugin validate .
```

Exit `0` means it loads. Read the warnings too. Run the same command on `origin/main` in a scratch copy, made with `git worktree add "$(mktemp -d)" origin/main`. A warning that is only on your branch is yours to fix. `my-claude/hooks/hooks.json` has an old warning about an unquoted `${CLAUDE_PLUGIN_ROOT}`. Leave it alone.

## 3. Run the tests, if the plugin has them

`say-less`, `my-claude` and `repo-docs` have tests. Run this from the repo root when a file under `plugins/writing/repo-docs` changed:

```bash
uv run --no-project --with pytest --with pyyaml==6.0.3 pytest plugins/writing/repo-docs/skills/docs/tests
```

Run this from the repo root when a file under `plugins/setup/my-claude` changed:

```bash
sh plugins/setup/my-claude/tests/list_cases.sh
```

Run these when a file under `plugins/writing/say-less` changed:

```bash
cd plugins/writing/say-less
uv run --no-project --with pytest --with markdown-it-py==4.2.0 \
  pytest hooks/tests skills/prose/tests vale/tests
bash vale/tests/commas_cases.sh
bash vale/tests/negation_cases.sh
uvx ruff@0.16.0 check --config .ruff.toml .
```

The first run needs the network to fetch the packages. Without it, say the tests did not run.

## 4. Run one case that must fail

Break a copy of a changed plugin, never the committed files. The check must say no:

```bash
D=$(mktemp -d) && cp -r plugins/<topic>/<name> "$D/p"
echo '{bad' > "$D/p/.claude-plugin/plugin.json"
claude plugin validate "$D/p"; echo "exit $?"
rm -r "$D"
```

Expect `Validation failed` and `exit 1`. If it passes, the check proves nothing. Stop and say so.

## 5. Say what you did not prove

These steps prove that a plugin loads. They also prove the logic that the tests of `say-less`, `my-claude` and `repo-docs` check. They do not prove that a skill gives good answers or that a hook behaves in a live session. Other plugins have no tests, so validation is their only check.

Hand these to the person:

- a skill that changed in what it tells Claude to do
- a hook that changed
- any check that needs `claude plugin eval` or a live session, as they cost model usage

State each step as `pass`, `fail` or `not run`, with the command.
