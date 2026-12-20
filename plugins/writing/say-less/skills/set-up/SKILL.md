---
name: set-up
description: Set up say-less on this machine. Checks for uv and Python, fetches
  the packages the hooks need, sets the options, installs Vale where it is
  wanted and proves the hooks run. Use straight after installing or updating
  say-less, when a say-less hook fails or says it is not set up, or to change
  its options.
---

# Set up say-less

Installing the plugin does not finish the job. The hooks need packages that no install step fetches. The set-up works once step 5 passes.

## 1. See what is missing

```bash
sh "${CLAUDE_PLUGIN_ROOT}/hooks/setup.sh" --check
claude plugin configure say-less@my-agent-skills --json
```

The first command installs nothing. The second lists the options, with the values in use under `inputs`. Those under `unconfigured` still hold their defaults.

Where `uv` or Python is missing, give the user the link or the command it prints, then wait. Neither is yours to install unasked. Run the check again after each one, since it stops at the first thing missing.

## 2. Ask for the options

Where the user came to change an option, ask about that one. Give its value from `inputs`. Otherwise ask about each option under `unconfigured`, in one go. Skip `exclude` unless the user brings it up.

| Option | Choices | Suggest |
| --- | --- | --- |
| `hook_mode` | `advise` reports faults. `enforce` blocks too. `off` runs no hook | `advise` |
| `vale` | `true` adds a stricter lint, and installs Vale | `false` |
| `reviewer` | `true` sends each finished file to a second agent, which costs tokens | `false` |

Save the answers. An option left out keeps its value:

```bash
echo '{"hook_mode": "advise", "vale": "false", "reviewer": "false"}' |
  claude plugin configure say-less@my-agent-skills --values-stdin
```

## 3. Fetch the packages

Tell the user this downloads from PyPI, then run it. Add `--vale` where `vale` is `true`:

```bash
sh "${CLAUDE_PLUGIN_ROOT}/hooks/setup.sh"
```

## 4. Offer the output style

Chat replies follow the rules once the output style is on. Where the user wants that, ask them to pick `say-less:say-less` with `/output-style`.

## 5. Prove it works

Run the check again, with `--vale` too where `vale` is `true`. It hands the hook script a bad file from a temporary folder, and the script has to report the fault:

```bash
sh "${CLAUDE_PLUGIN_ROOT}/hooks/setup.sh" --check
```

It has to exit 0. Never say the set-up is done on anything less.

## 6. Report

Give one line for each part: the packages, each option, Vale and the output style. Name any step the user skipped. Then give the user these two last steps:

1. Restart Claude Code, since options load when a session starts.
2. Ask Claude to write `check.md` with the line `It is really important.` Claude gets a report on the filler word. That proves Claude Code runs the hook, which step 5 cannot.
