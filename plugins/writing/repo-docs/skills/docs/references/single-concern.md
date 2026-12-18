# Each page holds one mode

Each page serves one Diátaxis mode for one need. A page that mixes modes serves none of them well. The person fixing an outage wades through history. The person learning the design hits steps. An agent quoting a mixed page picks up the wrong type of answer.

## Signs a page has drifted

| Type | Drift you'll see | Where it belongs |
| --- | --- | --- |
| How-to | A section on why the system works this way, its history or options turned down | A linked explanation, or a decision record |
| How-to | Long tables of settings, fields or codes to look up | A linked reference |
| How-to | Teaching from first principles: "first, you need to understand…" | A tutorial, or a link to one |
| Reference | Steps to follow or "if X, do Y" | A linked how-to |
| Reference | The reasons and trade-offs behind the facts | A linked explanation |
| Explanation | Numbered steps or commands to run | A linked how-to |
| Explanation | Full lists of fields or values | A linked reference |
| Tutorial | Options and edge cases for real work, off the one learning path | A linked how-to |
| Update | Facts still true after the date, such as a design or a definition | The page that holds that fact, linked from the update |
| Any | How it works today, mixed with work still in flight | Today's state on its page. The work in flight on its ticket or an update |

A short sentence of context is fine. A one-line link to the other mode is fine too. Drift is a whole section or a pattern across the page.

## When to check

- **Drafting:** sort the source material by mode before you write. Draft the page in its one mode. Propose the other parts as linked pages. Give each a name and its type.
- **Editing:** a change may add a second mode. Say so before you write and offer the linked page.
- **Reading for context:** mention in one line any page you rely on that mixes modes.
- **Sweep:** report suspected drift from what you read. Say it is your judgement. No rule check produced it.

## Pushing back, and overrides

Be a critical friend. Recommend the split. Say in one line what the reader loses with a mixed page. Name the pages you would create. If the person still wants one page, write it their way. Then:

- Keep the modes in separate `##` sections. A later split is then a cut with no rewrite.
- Report the drift once, as a known trade-off. Do not raise it again unless the page grows.

Reasons people give, and the answer:

- **"It's easier to have it all in one place."** A hub page with links gives that. Search still finds each linked page fast.
- **"The why is short."** Then it is one sentence of context, which is fine. A section of it is not.
- **"Nobody reads two pages."** A person reading a runbook wants the steps. Someone learning the design looks for the reasons. Each reads one page.
