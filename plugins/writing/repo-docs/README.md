# repo-docs

A skill for the `docs/` folder of a repo. It lays pages out by [Diátaxis](https://diataxis.fr/) and writes them as an [Open Knowledge Format](https://github.com/open-knowledge-format/open-knowledge-format) (OKF) v0.3 bundle, so people and agents read the same pages and can tell how far to trust each one.

## What it does

The `repo-docs:docs` skill has three jobs:

- **Read.** Use the docs as context during code work, starting from `docs/index.md`, and report how far each page can be trusted.
- **Write.** Pick the page type and folder, write the frontmatter, lay the page out point first, and add it to the index and the log.
- **Keep.** Fix a page in the change that makes it wrong, record a person's check only when they ask, and sweep the folder for pages that need a person.

It also writes decision records (ADRs) under `docs/explanation/adr/` and keeps `docs/GLOSSARY.md`.

## The standard in short

- **Folders:** `tutorials/`, `how-to/`, `reference/`, `explanation/` and `explanation/adr/`, each with an `index.md`.
- **Frontmatter:** `type`, `title`, `description`, `status` and `generated` on every page. `verified` and `stale_after` only on a person's word.
- **Trust:** an agent rewrite after a review leaves the page unverified until a person checks it again, as OKF defines.
- **One page, one mode:** the skill proposes a split when a page drifts into a second Diátaxis mode.

The full rules are in `skills/docs/references/standards.md`.

## Use cases

- "Write a how-to for rotating the signing key."
- "Where should the notes on the cache design go?"
- "Record the decision to keep timestamps in UTC as an ADR."
- "Sweep the docs folder and tell me what needs attention."

## Install

```text
/plugin marketplace add artislismanis/my-agent-skills
/plugin install repo-docs@my-agent-skills
```

Claude picks the skill up on its own. Call it directly with `/repo-docs:docs`.

## Works with

- **say-less.** Where it is installed, its `prose` skill sets the voice of every page, and this skill sets what a page holds. Without it, the skill keeps a short voice rule of its own.
- **OKF's own skills.** `okf-generate` and `okf-consume`, from the OKF repo, check a bundle against the whole spec. This skill needs neither.
- **workshop.** Its `decisions = true` writes ADRs and glossary lines from design talks. This skill reads them, whichever key prefix they carry.

## Sources and attribution

| Source | Licence | What it gives |
| --- | --- | --- |
| [Open Knowledge Format](https://github.com/open-knowledge-format/open-knowledge-format) v0.3 | Apache-2.0 | The frontmatter, trust, lifecycle, index and log rules. Nothing is copied: the skill states the rules it uses and links the spec |
| [Diátaxis](https://diataxis.fr/) by Daniele Procida | CC-BY-SA 4.0 | The four page modes. The skill adds Decision, Update and Glossary types on top |
| [Smart Brevity](https://axioshq.com/smart-brevity) by Axios | n/a | The point-first page shape, as an idea |
