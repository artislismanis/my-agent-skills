# Decision records and the glossary

A decision record (ADR) keeps one decision that will outlive the change that made it. The glossary keeps the words the repo uses. Both stop the next person, or agent, from undoing a choice they cannot see the reason for.

## When to write one

Write an ADR when a choice:

- constrains code that is not written yet, such as a format, a boundary or a library,
- had a real alternative that someone might reach for later, or
- will surprise a reader of the code.

A choice local to one function belongs in the code or the PR, not an ADR.

## The file

`docs/explanation/adr/NNNN-short-name.md`, numbered in order. Take the next number free on the base branch. Two branches can take the same one; the lint script fails on a duplicate, and the branch that merges second renumbers before it merges. Once merged, a number never changes. A record stays short, about twenty lines:

```markdown
---
type: Decision
title: "Greetings end with one exclamation mark"
description: "Every greeting ends with exactly one exclamation mark, whatever the input."
status: stable
tags: [greeting]
generated: { by: claude-code/opus-5.5, at: "2026-12-17T09:00:00Z" }
x-repo-docs-paths: [src/greet.py, tests/test_greet.py]
---

Context: why it came up, in a sentence or two.

Decision: what was chosen.

Alternatives: what was dropped, and why.

Consequences: what follows from it, good and bad.
```

- `x-repo-docs-paths` lists the files, folders ending in `/`, or globs the decision governs. A reviewer reads the ADRs whose paths overlap a change. A change that breaks one is a finding.
- An ADR is `stable` where the user stated the decision and its reasons. It is `draft` where you wrote any part they did not give you, such as the alternatives. Say which parts are yours. It takes no `verified` or `stale_after`: a decision does not go stale, it gets replaced.
- Never edit what was decided. To change course, write a new ADR. Mark the old one `status: deprecated` with `superseded_by` pointing at the new one, and say in the new one what it replaces.
- Add each ADR to `docs/explanation/adr/index.md` and to the log.

## The glossary

`docs/GLOSSARY.md` is one page of `type: Glossary`, with a line for each term:

```markdown
- **Term**: what it means here, in a sentence or two.
```

- Add a term when the repo uses a word in a sense a newcomer would not guess, or uses two words for one thing. Pick one, and list the other as "not: …".
- Keep the list in alphabetical order. A term that needs more than two sentences needs an explanation page, linked from its line.
- The glossary is a living page: `status: stable`, with no `verified` or `stale_after`.

## Tools that write these for you

A tool may write ADRs and glossary lines as part of a design talk, such as workshop's `decisions = true`. Its keys may carry its own prefix, such as `x-workshop-paths`. Read either prefix for the paths. Keep whichever is there.
