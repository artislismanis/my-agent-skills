---
name: docs
description: Read, write, adopt and keep true the docs folder of a repo. It lays docs out by Diátaxis as an Open Knowledge Format (OKF) v0.3 bundle. Use it whenever someone asks how something in the repo works. It writes or changes a page, guide, runbook or design note. It does the same for decision records (ADRs) and glossary entries. It answers where a doc should go. It also runs a docs sweep or health check. Use it during code work too. Read the matching page for context. Fix that page in the same change when the change makes it wrong.
---

# Repo docs

A repo keeps its docs in `docs/`. People, other teams and agents all read the same pages. Each page must be quick to find and do one job. It must say how far a reader can trust it.

The skill has three jobs:

- **Read:** use the docs as context.
- **Write:** add a new page.
- **Keep:** update pages and sweep the folder.

The standard is in `references/standards.md`. Read it before you add or move a page.

## Rules that always hold

- **Agents draft, people verify.** A `verified` entry records that a person checked the page. Never add one unless that person asks in plain words. Use the id they give. Without one, use `${user_config.verifier_id}` if it has a value. Skip that unless they are the user of this session. Never infer an id from git or the machine.
- **No page holds a secret.** Name the place that holds a secret and never the secret itself. Leave a secret out of the source material and tell the user.
- **Code wins on facts it holds.** A page links to a schema, a config or a model rather than copying it. Where they differ, trust the code and fix the page.
- **Each topic has one home.** Search before you write. Update the page on the topic, or link to it.
- **A page holds one Diátaxis mode.** Propose a split on finding a second mode in a draft, edit or sweep. `references/single-concern.md` has the signs and the pushback.
- **Fix the page in the change.** A code change that makes a page wrong fixes it in the same change.
- **Keep what you do not own.** Keep unknown frontmatter keys, the `verified` history and text a person wrote.
- **Ask before** you deprecate, move or delete a page. A request from the user to fix, move or tidy that page is the yes. Write and edit the rest directly.

## Voice

Plain words and short sentences. Lead with the point. British English. One fact once per page. With the `say-less` plugin installed, its `prose` skill sets the whole voice. This skill sets what a page holds.

## Who wrote it

`generated.by` names whoever last made the content. Write `claude-code/<model>` for your own work, such as `claude-code/opus-5.5`. Leave `generated` alone where a person wrote the page and you fixed nothing but the format.

`generated.at` is now, in UTC: `date -u +%Y-%m-%dT%H:%M:%SZ`. Leave both alone unless the meaning changes. A typo or a link does not count.

## Read: docs as context

1. Start at `docs/index.md`, then the `index.md` of the folder you need. Search with `grep -ri` where the index has no entry.
2. Read the frontmatter before you trust a page. Tell the user what it says where it matters:
   - `status: draft`: not yet trusted.
   - `status: deprecated`: replaced. Follow `superseded_by`.
   - No current `verified` entry whose `by` starts with `human:`: unverified. Treat it as a lead and check it against the code. An entry older than `generated.at` is not current.
   - `stale_after` in the past: due for review.
3. Cite the pages you used by path.
4. Where a page and the code disagree, say so. Fix the page in the change.

Where the docs hold nothing on the topic, say so. Never fill the gap from general knowledge as if the repo said it.

## Write: a new page

1. **Check it does not exist.** Search the index and the folder.
2. **Choose the type with the decision tree** in `references/standards.md`. The type sets the folder. State the type and the reason in one line. Propose linked pages before you write if the source holds more than one mode.
3. **Write the frontmatter first.** It holds `type`, `title`, `description`, `status: draft` and `generated`. Add `tags` and `sources` where they help.
4. **Lay out the page** as `references/page-shape.md` says. Put the point first. Then say why it matters and give the detail.
5. **Write what you know, and no more.** Add no figure the source lacks. That includes a sum or a ratio you work out from its numbers. Give such a sum in your reply, where the user can check it. Mark a missing fact as `**To confirm:** owner`. List the gaps for the user.
6. **Add the page to its folder `index.md`,** with its `description`. `docs_tool.py index` writes it for you. Add a line to `docs/log.md` under today. Then run `docs_tool.py lint`.
7. **Report** the path, the type and the gaps. A person must verify the page before it is `stable`.

A decision record or a new line in the glossary follows `references/decisions.md`. Read that file before you write either one of them.

## Keep: update a page

1. Make the change. Fix anything else plainly wrong while you are there, and say what.
2. **If the meaning changed,** set `generated` in the same edit. Leave `verified` as it is. An entry older than `generated.at` then shows the page needs a new check.
3. **If the meaning holds and the words or format changed,** leave `generated` alone.
4. Where the change adds a second mode, say so first and offer a linked page.
5. If you think another page replaces this one, propose `status: deprecated` with `superseded_by`. Ask before you make the change, unless the user asked for it. When a page moves, leave a short deprecated page at the old path.
6. Give correct frontmatter to a page you edit that has none or the wrong keys. Infer `type` from the decision tree. A missing `status` is `draft` unless the user says they trust the page. That fix alone leaves `generated` alone.

## Verify on request

Never do this unless the person who checked the page asks. Use the id they give. With none given, use `${user_config.verifier_id}` if it has a value. If it is empty, ask.

1. Make any content edits first, with their `generated` change.
2. Run `docs_tool.py verify <page> --by human:<id>`. It adds the entry, keeps earlier ones and sets `stale_after` from the review period. Without the script, follow `standards.md` by hand.
3. Set `status: stable` if they ask.

## Adopt the standard

A repo with docs older than the standard follows `references/adopt.md`. The first pass surveys and maps the docs. The second moves pages and adds frontmatter. The third splits pages. Each pass waits for the user's yes.

## Sweep the folder

When asked for a sweep or a health check, follow `references/sweep.md`. A sweep reads and reports. It changes no page.

## The script

`scripts/docs_tool.py` does the checks that need no judgement. Run it with `uv run ${CLAUDE_SKILL_DIR}/scripts/docs_tool.py <command>` from the repo root:

| Command | What it does |
| --- | --- |
| `lint` | Fails on bad frontmatter or a page missing from its index. Fails on two ADRs with one number too. Run it before you finish any change to `docs/` |
| `index` | Rewrites each folder `index.md` from the frontmatter. The root keeps its bundle frontmatter |
| `sweep` | Lists the pages that need a person |
| `verify PAGE --by human:<id>` | Records a check and sets `stale_after` from the review period |

A repo can run `lint` in CI.

## References

| Need | Read |
| --- | --- |
| Folders, types, frontmatter, index and log | `references/standards.md` |
| Bring existing docs into the standard | `references/adopt.md` |
| The layout of a page | `references/page-shape.md` |
| Split a page that holds two modes | `references/single-concern.md` |
| Decision records and the glossary | `references/decisions.md` |
| The sweep | `references/sweep.md` |
