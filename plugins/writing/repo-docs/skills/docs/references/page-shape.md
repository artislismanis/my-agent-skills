# Page shape

A page leads with its point, after [Smart Brevity](https://axioshq.com/smart-brevity). The reader gets what they came for first, and stops when they have it.

## One page, one job

Each page does one job for one reader: steps to follow, facts to look up, the reasons behind something, or a walk for learning. Find yourself writing a second job, and start a linked page. The signs of drift are in `single-concern.md`.

## The order

1. **What:** one sentence, the point of the page. What it is, what it does, or what happened.
2. **Why it matters:** one sentence on the effect. Name how it makes the difference, not only the goal. "A retry with backoff keeps a blip at the API from failing the nightly load" beats "improves reliability".
3. **Detail:** only what the reader needs to act. Bullets for separate items, one idea each.
4. **Useful resources:** each a link with a line on what it holds and why it matters here. The source of truth comes first, such as the code, the schema or the ticket. Related pages follow.

Under the frontmatter, start with content. The title already says what the page is, so no "This page describes…".

A how-to, a tutorial and a reference page may drop "Why it matters" where one line in "What" covers it. A decision record has its own shape, in `decisions.md`.

## Headings

- Give each part a `##` heading so the page scans. Keep the parts balanced: a sentence or a short list each, none a wall.
- Short labels are fine for the standard parts, such as "Why it matters". Elsewhere a heading that states the fact beats a topic. "Counts are rolled up nightly" beats "Aggregation".
- **Map pages:** an index or a hub sends readers on. Name each list of links for where it leads, such as "Where to go next". Keep "Useful resources" for links out from a page about one topic.

## Link, don't copy

- Where another system holds the detail, such as a schema, a config file or a ticket, sum it up in a line and link to it.
- Keep pages evergreen. Record detail that changes only for a stated reason.
- Say which source wins where they differ.

## Example: a hub for one piece of work

```markdown
## What we are building
A daily check that compares row counts between the source and the warehouse, and flags a drop of more than five per cent.

## Why it matters
A silent drop in rows reaches the reports before anyone sees it. The check stops the load and names the table.

## What it needs
- **Row counts at source:** a read-only query per table.
- **A threshold per table:** five per cent unless the owner sets another.

## Useful resources
- The ticket: scope and owner. It wins where this page differs.
- `checks/row_counts.py`: the check itself.
```
