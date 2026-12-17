# Adopt the standard in a repo that has docs

Most repos already hold Markdown: a `docs/` folder with no frontmatter, a wiki export, notes at the root. Adopting the standard moves those pages into it without losing a word or breaking a link.

Do it in three passes, and get the user's yes between each. Each pass is its own change, so a reviewer reads moves apart from edits.

## 1. Survey and propose a map

Read every Markdown file the docs would cover. Leave the root files below alone. For each file, decide:

- **Its type**, by the decision tree in `standards.md`, with the reason in a few words.
- **Its new path**, in the folder for that type.
- **Whether it mixes modes**, by the signs in `single-concern.md`. Propose the split, but make it in pass 3.
- **Whether it is still true.** A page about code that is gone is a candidate for `deprecated`. Say so; never drop it on your own.

Write the map to a file the user can review, such as `docs-map.md` in your scratch space:

```markdown
| Now | Type | New path | Note |
| --- | --- | --- | --- |
| docs/deploy.md | How-to | docs/how-to/deploy.md | |
| docs/architecture.md | Explanation | docs/explanation/architecture.md | Holds a settings table: split to reference in pass 3 |
| NOTES.md | Explanation | docs/explanation/notes-on-caching.md | Title from its first heading |
```

Wait for the user's yes on the map. They will move rows.

## 2. Move, add frontmatter, fix links

In one change:

1. Move each file with `git mv`, so history follows it.
2. Add frontmatter. `type` and `title` from the map. A `description` from the page's first paragraph. `status: draft`, unless the user says a page is trusted. `generated` names whoever last wrote the content: the last git author, as `human:<id>`, only where the user gives you their ids. Otherwise leave `generated` out. Never add `verified`.
3. Fix every link to a moved page, in the docs and in the rest of the repo. Search for the old path and the old file name.
4. Write `docs/index.md` with the bundle frontmatter, an `index.md` in each folder, and a `docs/log.md` entry for the move.
5. Change no other word. The diff is moves, frontmatter, links and indexes.

Where the repo has the lint script, run it before you finish. It must pass.

## 3. Split and fix

Now make the splits and the content fixes the map named, one page or one split per commit. These are real edits, so each new page starts as `draft`.

## Files that stay where they are

These stay at the repo root, with no frontmatter. OKF skips a Markdown file without `type`, so they sit outside the bundle on purpose:

- `README.md`: the front door. Its last section links to `docs/index.md`.
- `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`: GitHub looks for them there.
- `CHANGELOG.md`: a release log, kept by its own tooling.
- `CLAUDE.md` and `AGENTS.md`: agent context. Point them at `docs/index.md` rather than copy from it.

`docs/index.md` may link back to any of them.
