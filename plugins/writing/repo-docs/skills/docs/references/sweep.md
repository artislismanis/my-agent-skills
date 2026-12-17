# The docs sweep

A sweep finds the pages that need a person, and says why. It reads and reports. It changes no page. The owners act on the report.

## 1. Walk the folder

List every `.md` file under `docs/`. Read the frontmatter of each, and the body where you judge mode drift. `index.md` and `log.md` have no page frontmatter. A file with no `type` is not a page: report it only under `docs/`, where every file should be one.

Use `git log -1 --format=%cI -- <file>` for when a file last changed.

## 2. Find the pages that need action

| Finding | Test |
| --- | --- |
| Stable, unverified | `status: stable`, no `human:` entry in `verified`, and not a living page, a decision, a generated page or the glossary |
| Past review | `stale_after` is before today |
| Changed since verified | The latest `verified` entry is older than `generated.at` |
| Stale draft | `status: draft`, and the file last changed more than 30 days ago |
| Broken frontmatter | No frontmatter, YAML that does not parse, a key given twice, a required key missing, a value outside the allowed set, more than five tags, `verified` with no `stale_after` on a type that takes one, or `superseded_by` without `status: deprecated` |
| Missing from the index | The page has no entry in its folder `index.md`, or the entry text differs from its `description` |
| Broken link | A relative link whose target file does not exist. Report it as a gap, since OKF allows it |
| Decision without paths | A `Decision` page with no `x-…-paths` key |
| Duplicate ADR number | Two files in `docs/explanation/adr/` share a number |
| Generated page out of date | Its `x-repo-docs-generator` command, run, gives a different page |
| Suspected mixed modes | A second Diátaxis mode, by the signs in `single-concern.md`. A judgement, so say so, and name the split |

The first three rows ask one question: does a person still stand behind the page? A page goes under the first of them it matches. The other rows can stack.

## 3. Report

Group the findings by finding, worst first: broken frontmatter, then trust, then the rest. Give each page by path, with the fix in one line. Count each finding at the top.

Where the repo has a CODEOWNERS file, name the owner of each path. Where it has none, leave owners out.

Post or file nothing until the user approves the report.
