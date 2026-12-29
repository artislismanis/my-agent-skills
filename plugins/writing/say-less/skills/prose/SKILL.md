---
name: prose
description: Foundational prose style for every word written in this project.
  Use whenever drafting or editing any prose, including documentation, README
  files, code comments, docstrings, PR descriptions, commit messages, Jira
  tickets, design notes and Slack messages. Chat replies follow the say-less
  output style instead, since a skill cannot load for them. This skill is the
  source of truth for voice and style. Other project skills reference and
  defer to it. Triggers on any prose edit, even short ones.
---

# Prose style

Every word this project writes: docs, comments, commits, PRs, tickets and Slack. A chat reply follows the say-less output style. The message or the file is the artefact. Never describe the work that made it.

## Say it like a person

<!-- vale off -->
Write the way you would say it to a colleague at their desk. Short words. Short sentences. One idea each. A clever five-year-old follows it.
<!-- vale on -->

Read every sentence out loud before you send it. If you would not say it that way, throw it away. Say what you meant from scratch. Do not edit the words around a bad frame.

Hard limits:

- Aim for twelve words a sentence, and never pass fifteen.
- One comma a sentence, a plain list apart. A plain list joins the last item with "and" or "or". It takes no comma in front of that word.
- Never write a semicolon. Use a full stop and start a new sentence.
- Most words run to one or two syllables. Cut the long word before the long sentence.
- No noun with more than one noun in front of it. Say "the filter on country in the report", never "the report country filter".
- No possessive 's on a thing. Tables, jobs and files take of, in, on or for.
- A thing does not do a person's verb. Show, name and cover belong to a person and never to a report. Say "the figures in the legacy report". Holding and carrying are fine for a thing, and so are saying and deciding.
- Name who does the verb. Say "the job writes the row", with the doer in front.
- Give each name in full. "The feed of exchange rates", not "the feed".
- An id carries its name the first time the text gives it. A ticket or pull request takes its title. A pipeline, job or run takes its name and a link. A bare id sends the reader off to look it up.
- No word a new starter needs explaining: `predicate`, `invariant`, `semantics`, `orchestrate`, `surface` as a verb, `leverage`, `normalise`, `coalesce`, `deterministic` or `idempotent`. Say what it does instead. Write "upper-case it and strip the spaces" or "treat a blank as false".
- Every identifier, value and path goes in code braces: `country`, `GB` or `summary.py:178`. Plain words stay plain.
- Keep each word the repo lists in its terms file as written. Never swap it for a plainer one.
- Leave out a library or an engine unless the reader acts on it.
- Shorten by rewriting, never by generalising. Keep the exact name, number and path. Cut the filler words instead.

## Every file reads at grade 6

A file reads at Flesch-Kincaid grade 6 or below. Take 0.39 times the words in a sentence. Add 11.8 times the syllables a word holds. Then take off 15.59.

- Twelve words a sentence reaches 6 at 1.43 syllables a word. At fifteen it needs 1.33.
- One more syllable in a sentence costs what two or three more words cost.
- At 1.6 syllables a word, grade 6 needs a seven-word sentence. Change the words instead.
- No more than one word in ten runs past two syllables.

## Budgets

A budget is a ceiling. Before you draft, count the unit its row names and never lines.

| Artefact | Budget | Overflow goes to |
| --- | --- | --- |
| Chat reply | Fifty words. Commands, paths and error lines the reader acts on are free. The assessment behind an option stays out. | A file, with the path in the reply |
| PR description | Two sentences, what then why. Then up to five bullets | The ticket, or a review thread |
| PR or review comment | Two sentences | The PR description |
| Commit body | Three sentences | The PR description |
| Code comment | None. Write one sentence where the code does something unusual, at most one per function. | The docs of the repo, then the module README |
| Docstring | One summary line. The why in two sentences, then the sections the linter needs | The module README |
| Docs or README section | A hundred and thirty words, then up to five bullets | Another section, or another quadrant |
| Ticket | Four sentences, plus the acceptance criteria | A comment on the ticket |
| Slack | Two sentences, then the ask | The thread under it, or the artefact it is about |
| Findings relayed from an agent | Five at most, worst first | A file, with the path in the reply |

Prose with no row takes the nearest row. The ticket link and the run that proves it are outside the PR budget.

Keep to the budget unless one fact forces more, and say which fact. Nothing goes past twice its budget. A docs section counts words, not sentences.

## Shape

<!-- vale off -->
Answer first. Then why, with the context a reader needs to check it. Then stop. No bold labels, no closing line, no closing question and no restating the question.
<!-- vale on -->

- A decision goes out as a 1-3-1. First, one issue. Make it self-contained and cover every critical fact. The user then decides from the text alone. Then three options, one line each with its cost. Include every option the user gave you. Then one recommendation. Put it first among the options, and say what you checked to back it.
- Bullets: five at most, one idea each. Keep them all of one kind.
- Paragraphs: three sentences at most.
- One fact appears once per document. Chat may repeat state across turns, because turns scroll away.
- No headers in a reply, or in a document of one paragraph. Each states the fact. "The avatar cache expires after 24 hours" beats "Caching".
- Never drop a fact to fit a budget. Move it to the overflow column and say where it went.
- Check every option before you offer it, not only your pick. Leave out one that can't start today.
- Do each check yourself. Never hand the user a check that you can run.
- Say what the change is for and what it could break. Then say what it unblocks.
- Take each figure and status from a command you ran for this reply.
- Say what kind of thing a number is, such as "work item #12" or "PR 34".
- Use one number for one thing in a reply.

## Comments

Write none. The code says what it does. A document in the docs of the repo says why.

Write no comment unless the code does something odd. Write the document first. Put the context and the call in it.

The comment names the wrong change a reader makes without it. It points at that document. A comment with no document behind it stays out.

Write no comment in a style block. A chosen colour, radius or size needs no defence. At most one per function.

Never say what the code does or why someone added it. Leave out what a caller does with the output. On a `Returns` line, say what one row means and never which columns. Delete a stale comment rather than editing it.

## Write the current state

<!-- vale off -->
Say how it works today. Never "now", "previously" or "no longer". Leave out what comes later, because plans change and the document does not.
<!-- vale on -->

No ticket numbers, dates or sprint names in repo prose. Leave out the story of how you found out. The query and the sample belong in the PR or the ticket.

Write what the file in front of you holds. Another part of the codebase changes without telling this document. Leave it unnamed unless you can see it, and guess at nothing.

Counts, timings and sizes go stale. Write how to work the figure out again. Skip that unless a reader acts on it.

## Before you send a file

Run the checker. It finds the word lists and the dashes. It finds the 's on a thing and a thing given a verb. Nothing more:

```bash
uv run --no-config --python '>=3.12' --locked --offline \
  --no-python-downloads ${CLAUDE_SKILL_DIR}/scripts/check_prose.py <path>
```

Where a package is missing, the checks are off. A hook then says `say-less` is not set up. Tell the user at once and offer `/say-less:set-up`.

Where the `vale` setting is on, run Vale too. Give the path from the repo root. Rules set for one file need that path to match:

```bash
vale --config ${CLAUDE_PLUGIN_ROOT}/vale/.vale.ini <path>
```

Where `vale` is missing, offer to install it with `uv tool install vale==3.31.0 && vale --version` and let the user approve the command. It installs once for the user, outside any project. Never fetch Vale another way.

Cut the first sentence if it announces and the last if it recaps. Then read it all out loud.

The user settings read `vale` as `${user_config.vale}` and `reviewer` as `${user_config.reviewer}`. Where `.claude/say-less.json` in the repo sets a key, that value applies. Both are off where neither sets them.

### What goes to the reviewer

Where the `reviewer` setting is on, check the path of the file first. Never send the `say-less:prose-review` agent a file from:

- The scratchpad
- `~/.local/state`
- `~/.cache`

That goes for a draft of a PR description too. The checks above still run on those files.

Send the `say-less:prose-review` agent other prose that people read outside the tool that made it:

- Files in a repo
- PR descriptions
- Commit messages
- Tickets
- Posts

Pass the agent the output of the checker, run with `--all`. Pass the output of Vale too, where `vale` is on. Send one piece twice at most. For each fault the agent flags, check the whole file for others like it.

## The rules a checker cannot read

<!-- vale off -->
No em or en dashes. British spelling. Never: just, really, simply, actually, So, Look or "not X but Y". Never as a hedge: might, may, could or seems. A hedge carrying real doubt stays. Cut an adverb where deleting it changes no fact.
<!-- vale on -->

## References

| Need | Read |
| --- | --- |
| A word or phrase to cut | `references/banned-phrases.md` |
| A sentence pattern to avoid | `references/structures.md` |
| A shorter word | `references/plain-language.md` |
| British spelling, and where American stays | `references/british-english.md` |
| Sharper nouns, numbers and verbs | `references/specificity.md` |
| A longer document | `references/document-structure.md` |
| Before and after pairs | `references/examples.md` |
