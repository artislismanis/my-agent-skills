<!-- vale off -->

# Structures to avoid

Patterns that read as AI even when individual words are fine.

## Binary contrasts

Telegraphed reversals. State the conclusion directly.

| Pattern | Problem |
| --- | --- |
| "Not because X. Because Y." | Telegraphed reversal |
| "[X] isn't the problem. [Y] is." | Formulaic reframe |
| "The answer isn't X. It's Y." | Predictable pivot |
| "It feels like X. It's actually Y." | Setup/reveal cliché |
| "The question isn't X. It's Y." | Rhetorical misdirection |
| "Not X. But Y." | Mechanical contrast |
| "stops being X and starts being Y" | False transformation |
| "doesn't mean X, but actually Y" | Negation crutch |
| "not just X but also Y" | Additive hedge |

**Fix:** State Y directly. Drop the negation entirely.

## Negative listings

Listing what something is *not* before revealing what it *is*. Rhetorical striptease.

| Pattern |
| --- |
| "Not a X. Not a Y. A Z." |
| "It wasn't X. It wasn't Y. It was Z." |

**Fix:** State Z. The reader does not need the runway.

## Dramatic fragmentation

Sentence fragments for emphasis read as manufactured profundity.

| Pattern |
| --- |
| "[Noun]. That's it. That's the [thing]." |
| "X. And Y. And Z." |
| "This unlocks something. [Word]." |

**Fix:** Complete sentences. Trust the content.

## Rhetorical setups

These announce insight instead of delivering it.

| Pattern |
| --- |
| "What if [reframe]?" |
| "Here's what I mean:" |
| "Think about it:" |
| "And that's okay." |

**Fix:** Make the point. Let the reader draw the conclusion.

## False agency

Inanimate things doing human verbs. AI loves this because it avoids naming the actor.

| Pattern | Fix |
| --- | --- |
| "a complaint becomes a fix" | "the team fixed the issue" |
| "a bet lives or dies in days" | "we kill or ship in days" |
| "the decision emerges" | "the lead engineer decides" |
| "the culture shifts" | "people change their behaviour" |
| "the data tells us" | "we read the data as..." |
| "the market rewards" | "buyers pay for" |

**Fix:** Name the human. If no specific person fits, use "we" or "you".

## Stacked nouns

Nouns piled in front of a head noun make the reader hold every word until the noun they modify arrives.

| Pattern | Fix |
| --- | --- |
| "request state machine transition rules" | "the rules for transitioning a request" |
| "event log file upload validation" | "validation of an uploaded event log file" |

**Fix:** name the thing, then attach qualifiers with a preposition or a relative clause.

## Possessive on a thing

The possessive `'s` belongs to people and teams. A thing takes of, in, on or for.

| Pattern | Fix |
| --- | --- |
| "One upstream feed's matched events" | "Events matched to a single upstream feed" |
| "the job's failure reason" | "the reason the job failed" |
| "the table's partition column" | "the partition column on the table" |

## Passive voice

Every sentence needs a subject doing something. Passive voice hides the actor and drains energy.

| Pattern | Fix |
| --- | --- |
| "X was created" | Name who created it |
| "It is believed that" | Name who believes it |
| "Mistakes were made" | Name who made them |
| "The decision was reached" | Name who decided |

Where no actor exists, recast the sentence. Never invent one.

## Sentence openers

Two openers to avoid. The delayed-subject one, where a question word stands in for the subject until the verb arrives:

- "What makes this hard is...", "Why this matters is...", "How this works is..." (restructure)

The throat-clearing one, which stalls before the sentence starts:

- So, Look, Now, Well (cut)

"What makes this hard is..." → "The constraint is..." → best: name the specific constraint.

A plain subordinate clause is not this pattern and is fine: "When the cache expires, avatars go stale."

## Three-item lists

Padding a list to three for rhythm is a writing cliché. Three is fine when three is the count; the fault is inventing a third item to round the phrase out.

| Pattern | Fix |
| --- | --- |
| "fast, cheap, and reliable" | Pick the two that matter |
| "X, Y, and Z" (when X and Y suffice) | Cut Z |

If you have four or more items, use bullets.

## Rhythm patterns

| Pattern | Fix |
| --- | --- |
| Questions answered immediately | Cut the question. Lead with the answer. |
| Every paragraph ends punchily | Vary endings. |
| Em dashes and en dashes | Use commas, colons, or full stops. Write a range with "to". |
| Staccato fragmentation | Vary sentence length. |
| Metronomic same-length sentences | Mix lengths. |

## When to add to this list

A pattern belongs here when:

- It sounds formulaic across multiple examples, AND
- Substituting direct prose improves the result, AND
- You can name the fix (not just the problem).

Document the pattern, the problem, and the fix in a table row.
