# The docs sweep

A sweep finds the pages that need a person, and says why. It reads and reports. It changes no page. The owners act on the report.

The script does the rule checks. Run it from the repo root:

```bash
uv run ${CLAUDE_SKILL_DIR}/scripts/docs_tool.py sweep
```

Then add what takes judgement. That means mixed modes, pages that no longer match the code and owners.

## 1. Walk the folder

List every `.md` file under `docs/`. Read the frontmatter of each, and the body where you judge mode drift. `index.md` and `log.md` have no page frontmatter. A file that lacks `type` is not a page. Report it when it is under `docs/`. Every file there should be a page. Leave it out of the report elsewhere.

Use `git log -1 --format=%cI -- <file>` for when a file last changed.

## 2. Find the pages that need action

| Finding | Test |
| --- | --- |
| Stable, unverified | `status: stable` and no `human:` entry in `verified`. The page is not a living page, a decision, a generated page or the glossary |
| Past review | `stale_after` is before today |
| Changed since verified | The most recent `verified` entry is older than `generated.at` |
| Stale draft | `status: draft`, and the file last changed more than 30 days ago |
| Broken frontmatter | One of these holds. The frontmatter is missing. Its YAML fails to parse, or a key appears twice. It lacks a needed key. A value is outside the allowed set, or the page carries over five tags. `verified` has no `stale_after` on a type that takes one. `superseded_by` appears without `status: deprecated` |
| Missing from the index | The page has no entry in its folder `index.md`, or the entry text differs from its `description` |
| Broken link | A relative link whose target file does not exist. Report it as a gap, since the Open Knowledge Format allows it |
| Decision without paths | A `Decision` page with no `x-…-paths` key |
| Duplicate number on a decision record | Two files in `docs/explanation/adr/` share a number |
| Generated page out of date | Running its `x-repo-docs-generator` command gives a different page |
| Suspected mixed modes | A second Diátaxis mode, by the signs in `single-concern.md`. Say this is a judgement and name the split |

The first three rows ask one question: does a person still vouch for the page? A page goes under the first of them it matches. The other rows can stack.

## 3. Report

Group the findings by finding, worst first. Broken frontmatter comes first, then trust and then the rest. Give each page by path, with the fix in one line. Count each finding at the top.

Where the repo has a CODEOWNERS file, name the owner of each path. Where it has none, leave owners out.

Post or file nothing until the user approves the report.
