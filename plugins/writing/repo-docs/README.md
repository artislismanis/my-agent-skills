# `repo-docs`

A skill for the `docs/` folder of a repo. It lays pages out by [Diátaxis](https://diataxis.fr/). It writes them as an [Open Knowledge Format](https://github.com/open-knowledge-format/open-knowledge-format) (OKF) v0.3 bundle. People and agents then read the same pages. They can tell how far to trust each one.

## The three jobs of the skill

The `repo-docs:docs` skill has three jobs:

- **Read.** Use the docs as context during code work. Start from `docs/index.md`. Report how far you can trust each page.
- **Write.** Pick the page type and folder. Write the frontmatter and lay the page out point first. Add the page to the index and the log.
- **Keep.** Fix a page in the change that makes it wrong. Never record the check of a person unless they ask. Sweep the folder for pages that need a person.

It also writes the decision records (ADRs) in `docs/explanation/adr/`. It keeps `docs/GLOSSARY.md` up to date as well.

## The standard in short

- **Folders:** `tutorials/`, `how-to/`, `reference/`, `explanation/` and `explanation/adr/`. Each has an `index.md`.
- **Frontmatter:** `type`, `title`, `description`, `status` and `generated` on every page. `verified` and `stale_after` need the word of a person.
- **Trust:** a rewrite by an agent after a review leaves the page unverified. The OKF spec says so. A person must check the page again before it counts as verified.
- **Modes:** a page holds one Diátaxis mode. The skill proposes a split when a page drifts into a second.

The full rules are in `skills/docs/references/standards.md`.

## Use cases

- "Write a how-to for rotating the signing key."
- "Where should the notes on the cache design go?"
- "Record the decision to keep timestamps in UTC as a decision record."
- "Sweep the docs folder and list the pages that need attention."

## Install

```text
/plugin marketplace add artislismanis/my-agent-skills
/plugin install repo-docs@my-agent-skills
```

The checks need [`uv`](https://docs.astral.sh/uv/getting-started/installation/). On the first run `uv` fetches `pyyaml`. It fetches Python 3.12 too where you have none. You run no set-up step.

Claude picks the skill up on its own. Call it directly with `/repo-docs:docs`.

## Works with

- **`say-less`.** With `say-less` installed, its `prose` skill sets the voice of every page. This skill sets what a page holds. Without `say-less`, this skill has a short rule on voice of its own.
- **The skills of OKF.** The `okf-generate` and `okf-consume` skills in the OKF repo check a bundle against the whole spec. This skill works without them.
- **`workshop`.** Its `decisions = true` writes ADRs and glossary lines from design talks. This skill reads them, whichever key prefix they carry.

## Sources and attribution

| Source | Licence | What it gives |
| --- | --- | --- |
| [Open Knowledge Format](https://github.com/open-knowledge-format/open-knowledge-format) v0.3 | Apache-2.0 | The frontmatter, trust, lifecycle, index and log rules. The skill copies none of it. It states the rules it uses and links the spec |
| [Diátaxis](https://diataxis.fr/) by Daniele Procida | CC-BY-SA 4.0 | The four page modes. The skill adds Decision, Update and Glossary types on top |
| [Smart Brevity](https://axioshq.com/smart-brevity) by Axios | n/a | The point-first page shape, as an idea |
