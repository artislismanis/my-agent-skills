# Page shape

A page leads with its point, after [Smart Brevity](https://axioshq.com/smart-brevity). The reader gets what they came for first, and stops when they have it.

## Each page does one job

Each page does one job for one reader. The job is one of these:

- Steps to follow.
- Facts to look up.
- The reasons behind something.
- A walk for learning.

If you find yourself writing a second job, start a linked page. The signs of drift are in `single-concern.md`.

## The order

1. **What:** one sentence with the point of the page. Say what it is, what it does or what happened.
2. **Why it matters:** one sentence on the effect. Name how it makes the difference as well as the goal. Weak: "improves reliability". Strong: "A retry with backoff stops a blip at the API failing the nightly load".
3. **Detail:** give what the reader needs to act. Leave out the rest. Use bullets for separate items, one idea each.
4. **Useful resources:** each is a link with one line. The line says what it holds and why it matters here. The source of truth comes first, such as the code, the schema or the ticket. Related pages follow.

Under the frontmatter, start with content. The title already says what the page is. Leave out lines like "This page describes…".

A how-to, a tutorial and a reference page may drop "Why it matters". That holds where one line in "What" makes it plain. A decision record has its own layout, set out in `decisions.md`.

## Headings

- Give each part a `##` heading so the page scans. Keep the parts balanced: a sentence or a short list each, none a wall.
- Short labels are fine for the standard parts, such as "Why it matters". Elsewhere, prefer a heading that states the fact to one that names a topic. Prefer "The job rolls up counts each night" to "Aggregation".
- **Map pages:** an index or a hub sends readers on. Name each list of links for where it leads, such as "Where to go next". Keep "Useful resources" for links out from a page about one topic.

## Link, don't copy

- Another system may hold the detail, such as a schema, config file or ticket. Then sum it up in a line and link to it.
- Keep pages evergreen. Never record detail that changes unless you state the reason.
- Where sources differ, say which one to trust.

## Example: the hub page of one piece of work

```markdown
## What we are building
A daily check that compares row counts between the source and the warehouse,
and flags a drop of more than five per cent.

## Why it matters
A silent drop in rows reaches the reports before anyone sees it.
The check stops the load and names the table.

## What it needs
- **Row counts at source:** a read-only query per table.
- **A threshold per table:** five per cent unless the owner sets another.

## Useful resources
- The ticket: scope and owner. It wins where this page differs.
- `checks/row_counts.py`: the check itself.
```
