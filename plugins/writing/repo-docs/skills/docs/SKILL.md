---
name: docs
description: Read, write, adopt and keep true the docs folder of a repo, laid out by Diátaxis and written as an Open Knowledge Format (OKF) v0.3 bundle. Use it whenever someone asks how something in the repo works, wants a page, guide, runbook, design note, decision record (ADR) or glossary entry written or changed, asks where a doc should go, or asks for a docs sweep or health check. Use it during code work too, to read the matching page for context and to fix it in the same change when the change makes it wrong.
---

# Repo docs

A repo keeps its docs in `docs/`. People, other teams and agents all read the same pages. So each page must be easy to find, do one job, and say how far it can be trusted.

Three jobs: **read** (use the docs as context), **write** (a new page), **keep** (update pages and sweep the folder).

The standard is in `references/standards.md`. Read it before you add or move a page.

## Rules that always hold

- **Agents draft, people verify.** A `verified` entry records that a person checked the page. Add one only when that person asks, in so many words. Use the id they give, or `${user_config.verifier_id}` where it is set and they are the user of this session. Never infer an id from git or the machine.
- **Secrets never go on a page.** Say where a secret lives, never what it is. Leave a secret out of the source material and tell the user.
- **Code wins on facts it holds.** A page links to a schema, a config or a model rather than copying it. Where they differ, trust the code and fix the page.
- **One topic, one home.** Search before you write. Update the page that covers the topic, or link to it.
- **One page, one mode.** Each page is one Diátaxis mode. Spot a second mode while drafting, editing or sweeping, and propose a split. `references/single-concern.md` has the signs and the pushback.
- **Fix the page in the change.** A code change that makes a page wrong fixes it in the same change.
- **Keep what you do not own.** Keep unknown frontmatter keys, the `verified` history and text a person wrote.
- **Ask before** you deprecate, move or delete a page. Write and edit the rest directly.

## Voice

Plain words and short sentences. Lead with the point. British English. One fact once per page. Where the `say-less` plugin is installed, its `prose` skill sets the voice in full, and this skill sets what a page holds.

## Who wrote it

`generated.by` names whoever last made the content. Write `claude-code/<model>` for your own work, such as `claude-code/opus-5.5`. Leave `generated` alone where a person wrote the page and you only fixed the format.

`generated.at` is now, in UTC: `date -u +%Y-%m-%dT%H:%M:%SZ`. Change both only when the meaning changes, never for a typo or a link.

## Read: docs as context

1. Start at `docs/index.md`, then the `index.md` of the folder you need. Search with `grep -ri` where the index has no entry.
2. Read the frontmatter before you trust a page. Tell the user what it says where it matters:
   - `status: draft`: not yet trusted.
   - `status: deprecated`: replaced. Follow `superseded_by`.
   - No current `verified` entry by a `human:` actor: unverified. Treat it as a lead and check it against the code. An entry older than `generated.at` is not current.
   - `stale_after` in the past: due for review.
3. Cite the pages you used by path.
4. Where a page and the code disagree, say so, and fix it in the change.

Where the docs hold nothing on the topic, say so. Never fill the gap from general knowledge as if the repo said it.

## Write: a new page

1. **Check it does not exist.** Search the index and the folder.
2. **Choose the type, and so the folder,** with the decision tree in `references/standards.md`. State the type and the reason in one line. Where the source material mixes modes, propose linked pages before you write.
3. **Write the frontmatter first.** `type`, `title`, `description`, `status: draft` and `generated`. Add `tags` and `sources` where they help.
4. **Lay out the page** as `references/page-shape.md` says: the point, why it matters, then detail.
5. **Fill only what you know.** Mark a missing fact as `**To confirm:** owner`. List the gaps for the user.
6. **Add the page to its folder `index.md`,** with its `description`. Add a line to `docs/log.md` under today.
7. **Report** the path, the type and the gaps. A person must verify the page before it is `stable`.

A decision record or a glossary entry follows `references/decisions.md`.

## Keep: update a page

1. Make the change. Fix anything else plainly wrong while you are there, and say what.
2. **If the meaning changed,** set `generated` in the same edit. Leave `verified` as it is. An entry older than `generated.at` then shows the page needs a new check.
3. **If only words or format changed,** leave `generated` alone.
4. Where the change adds a second mode, say so first and offer a linked page.
5. A page you think is replaced: propose `status: deprecated` with `superseded_by`, and ask first. A moved page keeps a short deprecated page at the old path.
6. A page with no frontmatter, or the wrong keys, gets correct frontmatter when you edit it. Infer `type` from the decision tree. A missing `status` is `draft` unless the user says the page is trusted. That fix alone leaves `generated` alone.

## Verify on request

Only when the person who checked the page asks. Use the id they give. With none given, use `${user_config.verifier_id}` where it is set. Where it is empty, ask.

1. Make any content edits first, with their `generated` change.
2. Add `{ by: "human:<id>", at: <now, UTC> }` to `verified`. Keep earlier entries.
3. Set `stale_after` from the review period for the type, as `standards.md` says. None for a decision, an update or a glossary.
4. Set `status: stable` if they ask.

## Adopt the standard

A repo whose docs predate the standard follows `references/adopt.md`: survey and map, then move with frontmatter, then split. Each pass waits for the user's yes.

## Sweep the folder

When asked for a sweep or a health check, follow `references/sweep.md`. A sweep reads and reports. It changes no page.

## References

| Need | Read |
| --- | --- |
| Folders, types, frontmatter, index and log | `references/standards.md` |
| Bring existing docs into the standard | `references/adopt.md` |
| How a page is laid out | `references/page-shape.md` |
| One page, one mode | `references/single-concern.md` |
| Decision records and the glossary | `references/decisions.md` |
| The sweep | `references/sweep.md` |
