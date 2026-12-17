# The docs standard

The docs folder is an Open Knowledge Format (OKF) v0.3 bundle, laid out by Diátaxis. OKF sets the file format. Diátaxis sets what each page is for. The full OKF spec is [`SPEC.md`](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md). Where you have installed the `okf-generate` and `okf-consume` skills, they check a bundle against the whole spec.

## Principles

1. **Secrets live in a vault.** A page says where, never what.
2. **Agents draft, people verify.** Nothing but a `human:` entry in `verified` shows that a person checked the page.
3. **Each topic has one home and one mode.** A page does one job, says what it is and has one folder. Other pages link to it.
4. **Keep pages true.** Link to the code for what the code holds. Fix a page in the change that makes it wrong.
5. **Start small.** Seven types and five keys cover most pages.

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

1. A dated report, such as progress, a release note or a demo? **Update**, in `explanation/`.
2. A decision that outlasts the change behind it? **Decision**, in `explanation/adr/`. See `decisions.md`.
3. The reader follows steps to do or fix something? **How-to**.
4. A guided walk for someone learning? **Tutorial**. Ask: is the reader trying to learn, or to get a thing done? Unsure means how-to.
5. Why or how something works, or how someone built it? An incident write-up or a design note? **Explanation**.
6. Facts to look up, such as settings, commands, an API or a list of fields? **Reference**.
7. A term and what it means? It gets a line in `GLOSSARY.md` instead of a page.

None of these? Check that the repo needs the page. If it is, ask the user before you add a type.

## Frontmatter

Each page starts with YAML frontmatter, apart from `index.md` and `log.md`. It looks like this:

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
| `type` | Must have | `Tutorial`, `How-to`, `Reference`, `Explanation`, `Decision`, `Update` or `Glossary` |
| `title` | Must have here | The page title in double quotes. The body has no `#` heading that repeats it |
| `description` | Must have here | One sentence in double quotes. The index shows it |
| `status` | Must have here | `draft`, `stable` or `deprecated`. A new page is `draft` |
| `generated` | Should have | `{ by, at }`: who last made the content, and when its meaning last changed. Leave it out where nobody knows, such as a page brought in by `adopt.md` |
| `tags` | Optional | Up to five lower-case, hyphenated words. Never the type or the status |
| `sources` | Optional | Where the facts came from. Each entry needs `resource`, a URL or a path. A file in the repo but outside `docs/` takes a path from the page, such as `../../src/load.py`. OKF tools then warn that it is outside the bundle. Expect that warning |
| `verified` | A person sets it | A list of `{ by: "human:<id>", at }` entries. Keep old ones as history |
| `stale_after` | A person sets it, with `verified` | `verified.at` plus the review period for the type. See Review periods. None for a decision, an update or the glossary |
| `superseded_by` | With `status: deprecated` | The path of the page that replaces this one |

OKF needs `type` and no other key. This standard sets five keys. With them, every page says what it is and how far to trust it.

Timestamps are `RFC 3339` in UTC, quoted: `"2026-12-17T09:00:00Z"`. Wrap `title` and `description` in double quotes, so a colon cannot break the YAML.

The `by` value for an agent is `<tool>/<model>`, such as `claude-code/opus-5.5`. For a person, it is `human:<id>`. No entry but a `human:` one counts as the check of a person.

Start keys of your own with `x-<producer>-`, such as `x-workshop-paths`. When you meet a key you do not know, keep it.

## Review periods

By default, a how-to or reference page is due six months after its check. An explanation or a tutorial is due after twelve months. A repo can choose its own. It puts them in the bundle frontmatter of `docs/index.md`, in months:

```yaml
x-repo-docs-review-months:
  { How-to: 3, Reference: 6, Explanation: 12, Tutorial: 12 }
```

A type it leaves out keeps the default.

## Trust

A `verified` entry is current when its `at` is the same as or later than `generated.at`. A rewrite after a review then leaves the page unverified. It needs a new check by a person. This is on purpose, since the person did not read the new text.

| On the page | It means |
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

A folder `index.md` has no frontmatter. It starts with a `#` heading, then lists each page as `* [title](path) - description`. Write the entry from the page frontmatter. A page missing from its index is hard to find. Add it to the index when you write the page.

## Log

`docs/log.md` has no frontmatter. Put the newest first, and group each set of lines under a `## YYYY-MM-DD` heading:

```markdown
# Docs log

## 2026-12-17
* **Creation**: [Rotate the API signing key](how-to/rotate-signing-key.md).
* **Deprecation**: [Old key rotation](how-to/old-rotation.md), replaced by the page above.
```

## Generated pages

A script may write a page, such as a list of events in the code. Set `generated.by` to `process:<script path>`. Add `x-repo-docs-generator` with the command that rebuilds the page. Never edit such a page by hand: change the script and run it. A sweep runs the command to check it against the code. It asks no person.

## One repo with more than one package

Keep one bundle at the root `docs/`. Give a package its own folder under each type where it has pages, such as `docs/how-to/billing/`. Some packages have their own readers and their own release. A library published apart is one example. Such a package gets its own `docs/` bundle beside its code. The root `docs/index.md` then links to the `index.md` of that bundle.

## Files outside the bundle

`README.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `SECURITY.md`, `CLAUDE.md` and `AGENTS.md` stay where tools look for them. They have no frontmatter. The README links to `docs/index.md`. `adopt.md` has the full list.

## Point-in-time pages

A decision, an incident write-up or an update records one moment. Its title may hold a date, as in `"2026-11 Login outage: root cause"`. Mark it `deprecated` once a new page takes its place. An incident write-up ends with the changes made. It links to the pages it changed.

## Living pages

Registers are pages that people add to all the time. One example is a list of open questions. Each new entry would undo a check on it. Give it `status: stable` with no `verified` or `stale_after`. A note at the top says it is a living page. A sweep does not flag it as unverified.

## Links

Link with plain Markdown, as in `[text](path)`. Make the path relative to the page. Or start it from the docs root with a leading `/`. OKF reads no `[[wikilinks]]`. A broken link is a gap to fill. It breaks no rule of the format.
