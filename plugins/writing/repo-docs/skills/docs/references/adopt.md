# Adopt the standard in a repo that has docs

Most repos hold some Markdown before they adopt the standard, in forms like these:

- A `docs/` folder with no frontmatter.
- A wiki export.
- Notes at the root.

To adopt the standard, move those pages into it. Lose no word on the way. Break no link.

Do it in three passes. Get a yes from the user between each pass. Each pass is its own change. A reviewer then reads moves apart from edits.

## 1. Survey and propose a map

Read every Markdown file the docs would cover. Leave the root files below alone. For each file, decide:

- **Its type**, by the decision tree in `standards.md`. Give the reason in a short phrase.
- **Its new path**, in the folder for that type.
- **Whether it mixes modes**, by the signs in `single-concern.md`. Propose the split now. Do the split in pass 3.
- **Whether it is still true.** A page about removed code is a candidate for `deprecated`. Say so, and never drop the page on your own.

Write the map to a file the user can review. One choice is `docs-map.md` in your scratch space:

```markdown
| Now | Type | New path | Note |
| --- | --- | --- | --- |
| docs/deploy.md | How-to | docs/how-to/deploy.md | |
| docs/architecture.md | Explanation | docs/explanation/architecture.md | Holds a settings table: split to reference in pass 3 |
| NOTES.md | Explanation | docs/explanation/notes-on-caching.md | Title from its first heading |
```

Wait for the user's yes on the map. Expect them to move rows.

## 2. Move files, add frontmatter and fix links

In one change:

1. Move each file with `git mv`, so history follows it.
2. Add frontmatter. Take `type` and `title` from the map. Take a `description` from the first paragraph of the page. Set `status: draft` unless the user says they trust a page. `generated` names whoever last wrote the content. That is the last git author, as `human:<id>`. Set it when the user gives you their ids. Otherwise leave `generated` out. Never add `verified`.
3. Fix every link to a moved page. Fix them in the docs and in the rest of the repo. Search for the old path and the old file name.
4. Write `docs/index.md` with the bundle frontmatter. Write an `index.md` in each folder. Add a `docs/log.md` entry for the move.
5. Change no other word. The diff is moves, frontmatter, links and indexes.

Where the repo has the lint script, run it before you finish. It must pass.

## 3. Split and fix

Make the splits and the fixes to content that the map named. Make one commit per page or per split. These are real edits. Each new page starts as `draft`.

## Files that stay where they are

These stay at the root of the repo with no frontmatter. The Open Knowledge Format (OKF) skips a Markdown file without `type`. These files are outside the bundle on purpose:

- `README.md`: the front door. Its last section links to `docs/index.md`.
- `CONTRIBUTING.md`, `SECURITY.md` and `CODE_OF_CONDUCT.md`: GitHub looks for them there.
- `CHANGELOG.md`: a release log, kept by its own tooling.
- `CLAUDE.md` and `AGENTS.md`: agent context. Point them at `docs/index.md` rather than copy from it.

`docs/index.md` may link back to any of them.
