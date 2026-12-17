# say-less

A prose style for every word you and your agents write. That covers docs, comments, commits, PRs, tickets, Slack and chat. This plugin holds the rules, and a repo needs no copy of them.

## Parts

| Part | Name | What it does |
| --- | --- | --- |
| Skill | `say-less:prose` | The rules. Claude loads it before it writes prose |
| Agent | `say-less:prose-review` | Reads a finished file with fresh eyes and reports faults |
| Output style | `say-less:say-less` | Puts the rules on chat replies. Pick it with `/output-style` |
| Hooks | `hooks/hooks.json` | Check each file after a write, and block where you ask for it |
| Vale | `vale/.vale.ini` | A stricter lint, with the styles vendored here |

The output style is opt-in. The plugin never forces it on.

## Install

```
/plugin install say-less@my-agent-skills
```

Set the values below with `/plugin configure say-less@my-agent-skills`, or in the plugin rows of `/config`. Claude Code writes them to `~/.claude/settings.json` for every install scope.

The hooks need [`uv`](https://docs.astral.sh/uv/) on `PATH`, which starts their Python. Each hook first runs `hooks/gate.sh`, which reads the mode and the call in sh and starts `uv` only where the Python has work to do. Under `off` no hook starts `uv`, and under `advise` only a write to a Markdown or Python file does. Under `enforce` every write and every shell command starts it, and the Python decides what to block. The gate reads a plain `hook_mode` in the repo file itself, and leaves any other shape to the Python. The hooks also need Python 3.12 or later, which `uv` finds but never downloads. Each `uv` call in the hooks skips the venv and the `.python-version` pin of the project it runs in. It skips every `uv` config file too, the user one as well.

The checker reads Markdown with [`markdown-it-py`](https://pypi.org/project/markdown-it-py/), so it finds code the way CommonMark does. Each script pins its packages in the lock file beside it, such as `check_prose.py.lock`, and the hooks run with `--locked`. The hooks run `uv` offline, so they never download. Run the setup command once per machine, which fetches those exact versions and checks each hash:

```bash
sh ~/.claude/plugins/cache/my-agent-skills/say-less/<version>/hooks/setup.sh
```

Until it has run, each hook fails, names the command and lets the write go ahead. Only the guard blocks a call. A fault in `uv` or Python never does. A session that starts before it has run says so once, and Claude offers the command. Where `uv` or that Python is missing, a session in either of those modes says so once at the start, with the install command, and Claude offers it. Each call after that shows a hook error, and the write goes ahead.

The `vale` setting needs Vale on `PATH` as well. Install it with `uv tool install vale==3.31.0 && vale --version`. The PyPI package fetches the Vale binary on its first run, so `vale --version` does that download in the command you approve. The plugin never downloads Vale itself, since a lock file cannot pin a binary by hash. Where Vale is missing, the hook says so and the write goes ahead. The skill then offers the install command, which you approve like any other.

Vale installs once for each user, outside any project. Every repo and every session then finds it. The styles pass their tests on Vale 3.31. The hook warns about any other release. In a devcontainer, add the install command to its setup.

## Settings

| Key | Values | Default |
| --- | --- | --- |
| `hook_mode` | `off`, `advise` or `enforce` | `advise` |
| `vale` | `true` or `false` | `false` |
| `reviewer` | `true` or `false` | `false` |
| `exclude` | Globs from the repo root | none |

- `off` runs no hook.
- `advise` checks a Markdown or Python file after each write. Claude reads what the check found. It never blocks.
- `enforce` adds two blocks. Until the skill has loaded, the Write, Edit and NotebookEdit tools wait. Commands that name git, gh, git-spice or a Markdown or Python file wait as well. That includes `git status`, and a heredoc or `sed -i` that writes a doc. A command that names none of them goes ahead, such as `python -c` writing a `.txt` file. The skill loads once a session. A reply that holds an em or en dash goes back for one rewrite. Code in the reply does not count.
- `vale` adds Vale to the check after a write to a Markdown file. `check_prose.py` runs either way and needs Python and its locked packages alone. It reads Python files too, for their comments and the strings that hold a space. Vale leaves out its SayLess word lists there, since the script reports the same words.
- `reviewer` has Claude send a finished file to `prose-review`.

The key reads `hook_mode` because `claude plugin validate` rejects a user setting named `hooks`.

### Set it for one repo

A repo sets its own values in `.claude/say-less.json`, with the same keys. Where both set a key, the value in that file applies.

```json
{
  "hook_mode": "enforce",
  "vale": true,
  "exclude": ["docs/legacy/*"]
}
```

Commit the file. The whole team then gets the same checks in that repo.

## Run the checks by hand

From the root of this repo:

```bash
uv run --no-config --python '>=3.12' --locked --offline --no-python-downloads plugins/writing/say-less/skills/prose/scripts/check_prose.py <path>
vale --config plugins/writing/say-less/vale/.vale.ini <path>
```

Run Vale from the root of the repo. Give the path from there. A `[CLAUDE.md]` section in `.vale.ini` matches only that way.

## Tests

```bash
cd plugins/writing/say-less
uv run --no-project --with pytest --with markdown-it-py==4.2.0 pytest hooks/tests skills/prose/tests vale/tests
bash vale/tests/commas_cases.sh
bash vale/tests/negation_cases.sh
uvx ruff@0.16.0 check --config .ruff.toml .
```

## Change the rules

- **A package.** Add it to the script header, then run `uv lock --script <script>` and commit the lock file. Do the same for every script that loads the checker. A code owner reviews the lock diff.
- **A word or a phrase.** Add it to the table in the right file under `skills/prose/references/`. Then run `uv run plugins/writing/say-less/vale/generate_styles.py`, which writes the same lists into the `SayLess` style for Vale.
- **The level of a Vale rule.** Add the rule to `ERROR` in `vale/generate_styles.py` to fail a build. Add it to `OFF` to switch it off, and give the reason in a comment. Then run the generator. A level edited in `.vale.ini` goes on the next run.
- **A rule that fits no reference.** Add a reference file, and a row for it in the References table in `SKILL.md`.
- **An example.** Add a real before and after pair to `examples.md`. Real pairs beat made-up ones.
- **A rule a reply needs.** Change `output-styles/say-less.md` in the same commit. It restates the rules on purpose, because a reply gets no checker and no review.

## Precedence between skills

`say-less:prose` is the one source for voice and style. Another skill points at it and never copies a rule from it. That skill adds the rules of its domain, such as a glossary.

Where the two conflict, follow `say-less:prose` on voice, shape and banned words. Follow the other skill on what the document holds.

## Sources and attribution

The rules, hooks, checker and the `SayLess` Vale style are original. The plugin keeps the other Vale styles under `vale/styles/` unchanged. Their versions sit in the `Packages` line of `vale/.vale.ini`:

| Style | Source | Licence |
| --- | --- | --- |
| Google | [vale-cli/Google](https://github.com/vale-cli/Google) | MIT |
| proselint | [vale-cli/proselint](https://github.com/vale-cli/proselint) | BSD-3-Clause |
| write-good | [vale-cli/write-good](https://github.com/vale-cli/write-good) | MIT |
| alex | [vale-cli/alex](https://github.com/vale-cli/alex) | MIT |
| ai-tells | [tbhb/vale-ai-tells](https://github.com/tbhb/vale-ai-tells) | MIT |
| AiTells | [krishnasunkam/vale-ai-tells](https://github.com/krishnasunkam/vale-ai-tells) | MIT |

`vale/generate_styles.py` sets each rule to error, warning or off. Those levels are this plugin's own.
