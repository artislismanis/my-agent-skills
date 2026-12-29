# say-less

A prose style for every word you and your agents write. That covers docs, comments, commits, PRs, tickets, Slack and chat. This plugin holds the rules, and a repo needs no copy of them.

## Parts

| Part | Name | What it does |
| --- | --- | --- |
| Skill | `say-less:prose` | The rules. Claude loads it before it writes prose |
| Skill | `say-less:set-up` | Gets a machine ready, changes the options and checks the hooks |
| Agent | `say-less:prose-review` | Reads prose with fresh eyes before people do, and reports faults |
| Output style | `say-less:say-less` | Puts the rules on chat replies. Pick it with `/output-style` |
| Hooks | `hooks/hooks.json` | Check each file after a write, and block where you ask for it |
| Vale | `vale/.vale.ini` | A stricter lint, with the styles vendored here |

The output style is opt-in. The plugin never forces it on.

## What it needs

Installing the plugin fetches none of these. `/say-less:set-up` installs whichever are missing, after one yes from you. It needs `curl` or `wget`.

| Needs | For | Where it comes from |
| --- | --- | --- |
| [`uv`](https://docs.astral.sh/uv/getting-started/installation/) | The hooks and the checker | `astral.sh`, into `~/.local/bin`. Your own copy works too |
| Python 3.12 or later | The hooks and the checker | `uv`, where it finds none |
| `markdown-it-py` 4.2.0 and what it needs | The hooks and the checker | PyPI, and only what the lock files name |
| [Vale](https://vale.sh/) 3.31.0 | The `vale` option alone | PyPI, through `uv tool` |

The hooks run in `sh`, so Windows needs WSL or Git Bash. `uv` finds Python but the hooks never download it.

## Install

Do this once per machine. **The hooks check nothing until step 2 has run.**

1. **Install the plugin:**

   ```text
   /plugin marketplace add artislismanis/my-agent-skills
   /plugin install say-less@my-agent-skills
   ```

2. **Restart Claude Code, then run the set-up:**

   ```text
   /say-less:set-up
   ```

   It sets the options under [Settings](#settings) with you, then installs what is missing. Last, it hands the hook a bad file to check it reports the fault.

3. **Restart Claude Code in a new terminal.** Options load when a session starts.

4. **Check a real write.** Ask Claude to write `check.md` with this line. Claude gets a report on the filler word:

   ```text
   It is really important.
   ```

Run the set-up again after `uv cache clean`. Run it after an update too, if the session warns you as it starts.

### Without a prompt

For a container or a script, set the options as you install. `claude --init-only` then installs all of the above, with Vale where `vale` is on:

```bash
claude plugin marketplace add artislismanis/my-agent-skills
claude plugin install say-less@my-agent-skills \
  --config hook_mode=advise --config vale=true
claude --init-only
```

That last command prints nothing, even where it fails. This one checks the result, and exits 1 where the hooks cannot run. Drop `--vale` where you left Vale off. It needs [`jq`](https://jqlang.org/):

```bash
sh "$(claude plugin list --json |
  jq -r '.[] | select(.id == "say-less@my-agent-skills") | .installPath')/hooks/setup.sh" --check --vale
```

### What fails, and how

- A hook that cannot run lets the write go ahead. It names the fix above the error.
- A session warns as it starts where `uv`, Python or the packages are missing. It warns of a missing Vale where `vale` is on. With `hook_mode` at `off` it says nothing.
- The guard under `enforce` is the one hook that blocks. A fault in `uv` or Python lets the call through.
- With `vale` on and Vale missing, the hook says so. The skill then offers the install line for you to approve.
- Each hook runs `hooks/gate.sh` first. It starts `uv` where there is work. With `advise` set, the work is a Markdown or Python write. A command that sends a message counts too.
- The hooks ignore the venv of the project they run in. They ignore its `.python-version` pin and its `uv` config too.

## Settings

Run `/say-less:set-up` to change these, or `/plugin configure say-less@my-agent-skills`. Claude Code saves them to `~/.claude/settings.json`. Restart it to load them.

| Key | Values | Default |
| --- | --- | --- |
| `hook_mode` | `off`, `advise` or `enforce` | `advise` |
| `vale` | `true` or `false` | `false` |
| `reviewer` | `true` or `false` | `false` |
| `exclude` | Globs from the repo root | none |

- `off` runs no hook.
- `advise` checks each Markdown or Python file after a write, with [some files left out](#files-that-get-no-report-after-a-write). It checks each commit message after the commit. It checks each PR or issue body after the command sends it. Claude reads the report. It never blocks.
- `enforce` adds four blocks:
  - Until the skill loads, the write tools wait. So do some shell commands, listed below. Reads go through, such as `cat a.md`, `git log` or `gh pr view`.
  - A commit message that fails the checker waits for a fix. A PR or issue body waits the same way.
  - A reply that holds an em or en dash goes back for one rewrite. Code in the reply does not count.
  - A reply also goes back for a bare ticket or PR number, such as `#12` or `PR 34`. Its first use needs a title beside it, as in `#12, the title`. A number in code passes. The check reads the words around the number, so it misses some.

  A shell command waits where it names git, gh, git-spice, or a Markdown or Python file. It goes through if each part of it is a read listed in `hooks/reads.py`. A command with none of those names goes ahead, such as `python -c` writing a text file.
- `vale` adds Vale to the check on Markdown and on messages. `check_prose.py` runs either way. It reads Python files too: their comments, and strings that hold a space. Vale skips its SayLess word lists, since the script reports those words.
- `reviewer` has Claude use `prose-review` on repo files, PR text, commit messages, tickets and posts. Claude never sends it files in the scratchpad, `~/.local/state` or `~/.cache`.

The key reads `hook_mode` because `claude plugin validate` rejects a user setting named `hooks`.

### Files that get no report after a write

The hook sends no report for a file under `~/.cache` or `~/.local/state`. Those folders hold scratch files and private reports. For a link, the folder and name of the target count.

A file there still gets its report in two cases:

- Its name is `pr.md` or matches `pr-*.md`, as its text goes into a pull request.
- It is in a Git checkout inside one of those folders.

The rule changes the report after a write and nothing else. Under `enforce`, writes to those folders still wait for the skill. You can still run `check_prose.py` on any file.

### Set it for one repo

A repo sets its own values in `.claude/say-less.json`, with the same keys. Where both set a key, the value in that file applies.

```json
{
  "hook_mode": "enforce",
  "vale": true,
  "exclude": ["docs/legacy/*"],
  "terms": ".claude/say-less-terms.txt"
}
```

The key `terms` is for a repo file alone, with no user setting. It names a file from the repo root. The file holds one word or phrase a line, and blank lines count for nothing. The checks leave those words alone, and the prose skill keeps each one as written. Vale reads each line as a literal word, and matches case as written. A missing file drops the list, and the report says so.

Commit the file. The whole team then gets the same checks in that repo.

## Run the checks by hand

From the root of this repo:

```bash
uv run --no-config --python '>=3.12' --locked --offline \
  --no-python-downloads \
  plugins/writing/say-less/skills/prose/scripts/check_prose.py <path>
vale --config plugins/writing/say-less/vale/.vale.ini <path>
```

Run Vale from the root of the repo, and give the path from there. The `[AGENTS.md]` and `[CLAUDE.md]` sections in `.vale.ini` need that path to match.

## Tests

```bash
cd plugins/writing/say-less
uv run --no-project --with pytest --with markdown-it-py==4.2.0 \
  pytest hooks/tests skills/prose/tests vale/tests
bash vale/tests/commas_cases.sh
bash vale/tests/negation_cases.sh
uvx ruff@0.16.0 check --config .ruff.toml .
```

The reviewer has its own eval cases. They cost model usage, so run them by hand:

```bash
claude plugin eval . --case 'review*' --scaffold --allow-tools Write Edit Bash Read \
  --ablation none --runs 3 --no-publish
```

## Change the rules

- **A package.** Add it to the script header, then run `uv lock --script <script>` and commit the lock file. Do the same for every script that loads the checker. A code owner reviews the lock diff.
- **A word or a phrase.** Add it to the table in the right file under `skills/prose/references/`. Then run `uv run plugins/writing/say-less/vale/generate_styles.py`, which writes the same lists into the `SayLess` style for Vale.
- **The level of a Vale rule.** Add the rule to `ERROR` in `vale/generate_styles.py` to fail a build. Add it to `OFF` to switch it off, and give the reason in a comment. Then run the generator. A level edited in `.vale.ini` goes on the next run.
- **A rule that fits no reference.** Add a reference file, and a row for it in the References table in `SKILL.md`.
- **An example.** Add a real before and after pair to `examples.md`. Real pairs beat made-up ones.
- **A rule a reply needs.** Change `output-styles/say-less.md` in the same commit. It restates the rules on purpose, because an output style cannot load a skill. A test fails where a rule in both files reads differently.

## Precedence between skills

`say-less:prose` is the one source for voice and style. Another skill points at it and never copies a rule from it. That skill adds the rules of its domain, such as a glossary.

Where the two conflict, follow `say-less:prose` on voice, shape and banned words. Follow the other skill on what the document holds.

## Sources and attribution

The rules, hooks, checker and the `SayLess` Vale style are original. The plugin keeps the other Vale styles under `vale/styles/` unchanged. The `Packages` line of `vale/.vale.ini` gives their versions:

| Style | Source | Licence |
| --- | --- | --- |
| Google | [vale-cli/Google](https://github.com/vale-cli/Google) | `MIT` |
| proselint | [vale-cli/proselint](https://github.com/vale-cli/proselint) | `BSD-3-Clause` |
| write-good | [vale-cli/write-good](https://github.com/vale-cli/write-good) | `MIT` |
| alex | [vale-cli/alex](https://github.com/vale-cli/alex) | `MIT` |
| `ai-tells` | [`tbhb/vale-ai-tells`](https://github.com/tbhb/vale-ai-tells) | `MIT` |
| `AiTells` | [`krishnasunkam/vale-ai-tells`](https://github.com/krishnasunkam/vale-ai-tells) | `MIT` |

`vale/generate_styles.py` sets each rule to error, warning or off. Those levels are this plugin's own.
