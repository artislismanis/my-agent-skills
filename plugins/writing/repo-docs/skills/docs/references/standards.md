# The docs standard

The docs folder is an Open Knowledge Format (OKF) v0.3 bundle, laid out by Diátaxis. OKF sets the file format. Diátaxis sets what each page is for. The full OKF spec is [`SPEC.md`](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md). Where the `okf-generate` and `okf-consume` skills are installed, they check a bundle against the whole spec.

## Principles

1. **Secrets live in a vault.** A page says where, never what.
2. **Agents draft, people verify.** A `human:` entry in `verified` is the only sign a person checked the page.
3. **One topic, one home, one mode.** Each page does one job, says what it is, and sits in one folder. Other pages link to it.
4. **Keep pages true.** Link to the code for what the code holds. Fix a page in the change that makes it wrong.
5. **Start small.** A handful of types and five keys cover most pages.

## Folders

```text
docs/
  index.md          the entry point, with the bundle frontmatter
  log.md            what changed in the docs, newest first
  GLOSSARY.md       one Glossary page for the terms of the repo
  tutorials/        learning by doing
  how-to/           a task, for a reader who knows the basics
  reference/        facts to look up
  explanation/      why it works this way
    adr/            decision records
```

Each folder has an `index.md`. A small repo may skip a folder it has no pages for.

## Choose the type

Ask in order. The first yes decides.

1. A dated report: progress, a release note, a demo? **Update**, in `explanation/`.
2. A decision that will outlive the change that made it? **Decision**, in `explanation/adr/`. See `decisions.md`.
3. The reader follows steps to do or fix something? **How-to**.
4. A guided walk for someone learning? **Tutorial**. Ask: is the reader trying to learn, or to get a thing done? Unsure means how-to.
5. Why or how something works or is built, an incident write-up or a design note? **Explanation**.
6. Facts to look up: settings, commands, an API, a list of fields? **Reference**.
7. A term and what it means? A line in `GLOSSARY.md`, not a page.

None of these? Check the page is needed. If it is, ask the user before you add a type.

## Frontmatter

Every page but `index.md` and `log.md` starts with YAML frontmatter:

```yaml
---
type: How-to
title: "Rotate the API signing key"
description: "Steps to rotate the signing key without dropping live sessions."
status: draft
tags: [auth, ops]
generated: { by: claude-code/opus-5.5, at: "2026-12-17T09:00:00Z" }
---
```

| Key | Rule | Values |
| --- | --- | --- |
| `type` | Required | `Tutorial`, `How-to`, `Reference`, `Explanation`, `Decision`, `Update`, `Glossary` |
| `title` | Required here | The page title in double quotes. The body has no `#` heading that repeats it |
| `description` | Required here | One sentence in double quotes. The index shows it |
| `status` | Required here | `draft`, `stable` or `deprecated`. A new page is `draft` |
| `generated` | Required here | `{ by, at }`: who last made the content, and when its meaning last changed |
| `tags` | Optional | Up to five lower-case, hyphenated words. Never the type or the status |
| `sources` | Optional | Where the facts came from. Each entry needs `resource`, a URL or a path |
| `verified` | Person only | A list of `{ by: "human:<id>", at }` entries. Keep old ones as history |
| `stale_after` | Person only, with `verified` | `verified.at` plus the review period for the type. See Review periods. None for a decision, an update or the glossary |
| `superseded_by` | With `status: deprecated` | The path of the page that replaces this one |

OKF needs only `type`. This standard asks for five keys, so every page says what it is and how far to trust it.

Timestamps are RFC 3339 in UTC, quoted: `"2026-12-17T09:00:00Z"`. Wrap `title` and `description` in double quotes, so a colon cannot break the YAML.

An actor is `<tool>/<model>` for an agent, such as `claude-code/opus-5.5`, or `human:<id>` for a person. Only a `human:` entry counts as a person's check.

Keys of your own start with `x-<producer>-`, such as `x-workshop-paths`. Keep any key you do not know.

## Review periods

By default a how-to or a reference page is due for review six months after its check. An explanation or a tutorial is due after twelve. A repo sets its own periods in the bundle frontmatter of `docs/index.md`, in months:

```yaml
x-repo-docs-review-months: { How-to: 3, Reference: 6, Explanation: 12, Tutorial: 12 }
```

A type it leaves out keeps the default.

## Trust

A `verified` entry is current when its `at` is the same as or later than `generated.at`. So a rewrite after a review leaves the page unverified until a person checks it again. That is the point: they did not read the new text.

| The page shows | It means |
| --- | --- |
| `status: draft` | Not yet trusted |
| No current `human:` entry | Unverified. Check it against the code |
| `stale_after` in the past | Due for review. Not false, but check it |
| `status: deprecated` | Replaced. Follow `superseded_by` |

## Index files

`docs/index.md` is the way in. It carries the bundle frontmatter, then a section for each folder:

```markdown
---
okf_version: "0.3"
title: "<repo> docs"
description: "<What the docs cover, and when to read them, in one sentence.>"
license: MIT
---

# How-to guides

* [Rotate the API signing key](how-to/rotate-signing-key.md) - Steps to rotate the signing key without dropping live sessions.
```

A folder `index.md` has no frontmatter. It starts with a `#` heading, then lists each page as `* [title](path) - description`. Write the entry from the page frontmatter. A page missing from its index is hard to find, so add it when you write the page.

## Log

`docs/log.md` has no frontmatter. Group entries under `## YYYY-MM-DD` headings, newest first:

```markdown
# Docs log

## 2026-12-17
* **Creation**: [Rotate the API signing key](how-to/rotate-signing-key.md).
* **Deprecation**: [Old key rotation](how-to/old-rotation.md), replaced by the page above.
```

## Generated pages

A script may write a page, such as a list of events read from the code. Set `generated.by` to `process:<script path>`, and add `x-repo-docs-generator` with the command that rebuilds it. Never edit such a page by hand: change the script and run it. A sweep checks it against the code by running the command, not by asking a person.

## One repo, many packages

Keep one bundle at the root `docs/`. Give a package its own folder under each type where it has pages, such as `docs/how-to/billing/`. A package with its own readers and its own release, such as a library published apart, gets its own `docs/` bundle beside its code. The root `docs/index.md` then links to that bundle's `index.md`.

## Files outside the bundle

`README.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `SECURITY.md`, `CLAUDE.md` and `AGENTS.md` stay where tools look for them, with no frontmatter. The README links to `docs/index.md`. `adopt.md` has the full list.

## Point-in-time pages

A decision, an incident write-up or an update records one moment. Its title may carry a date: `"2026-11 Login outage: root cause"`. Mark it `deprecated` once something replaces it. An incident write-up ends with the changes made, and links to the pages it updated.

## Living pages

A register that people add to all the time, such as a list of open questions, would lose its check at every entry. It stays `status: stable` with no `verified` or `stale_after`. A note at the top says it is a living page. A sweep does not flag it as unverified.

## Links

Link with plain Markdown, `[text](path)`, relative to the page or from the docs root with a leading `/`. OKF reads no `[[wikilinks]]`. A broken link is a gap to fill, not an error in the format.
