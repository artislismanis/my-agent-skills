# One page, one mode

Each page serves one Diátaxis mode for one need. A page that mixes modes serves none of them well. The person fixing an outage wades through history, and the person learning the design hits steps. An agent quoting a mixed page picks up the wrong kind of answer.

## Signs a page has drifted

| Type | Drift you'll see | Where it belongs |
| --- | --- | --- |
| How-to | A section on why the system works this way, its history, or options turned down | A linked explanation, or a decision record |
| How-to | Long tables of settings, fields or codes to look up | A linked reference |
| How-to | Teaching from first principles: "first, let's understand…" | A tutorial, or a link to one |
| Reference | Steps to follow, or "if X, do Y" | A linked how-to |
| Reference | The reasons and trade-offs behind the facts | A linked explanation |
| Explanation | Numbered steps or commands to run | A linked how-to |
| Explanation | Full lists of fields or values | A linked reference |
| Tutorial | Options and edge cases for real work, off the one learning path | A linked how-to |
| Update | Facts that stay true after the date, such as a design or a definition | The page that owns that fact, linked from the update |
| Any | How it works today, mixed with work still in flight | Today's state on its page. The work in flight on its ticket or an update |

A short sentence of context, or a one-line link to the other mode, is fine. Drift is a whole section, or a pattern across the page.

## When to check

- **Drafting:** sort the source material by mode before you write. Draft the page in its one mode. Propose the other parts as linked pages, named, with their type.
- **Editing:** if the change adds a second mode, say so before you write, and offer the linked page.
- **Reading for context:** if a page you rely on mixes modes, mention it in one line.
- **Sweep:** report suspected drift from what you read. Say it is a judgement, not a rule check.

## Pushing back, and overrides

Be a critical friend. Recommend the split, say in one line what the reader loses if the page stays mixed, and name the pages you would create. If the person still wants one page, write it their way. Then:

- Keep the modes in separate `##` sections, so a later split is a cut, not a rewrite.
- Report the drift once, as a known trade-off. Raise it again only if the page grows.

Reasons people give, and the answer:

- **"It's easier to have it all in one place."** A hub page with links gives that, and each linked page stays easy to search.
- **"The why is short."** Then it is one sentence of context, which is fine. A section of it is not.
- **"Nobody will read two pages."** The reader of a runbook wants the steps. The reader of the design wants the reasons. Each reads one page.
