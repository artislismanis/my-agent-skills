# Decision records and the glossary

An Architecture Decision Record (ADR) holds one choice that outlasts the change behind it. The glossary holds the words the repo uses and what they mean. Both stop a later person or agent from undoing a choice with an unseen reason.

## When to write one

Write an ADR when a choice does one of these:

- It constrains code that nobody has written yet. Examples are a format, a boundary or a library.
- It had a real alternative that someone might pick later.
- It surprises a reader of the code.

A choice local to one function goes in the code or the PR. It needs no ADR.

## The file

The file is `docs/explanation/adr/NNNN-short-name.md`, numbered in order. Take the next free number on the base branch. Two branches can take the same number. The lint script fails on a duplicate. The branch that merges second renumbers before it merges. Once merged, a number never changes. A record is short, about twenty lines:

```markdown
---
type: Decision
title: "Greetings end with one exclamation mark"
description: "Every greeting ends with exactly one exclamation mark,
  whatever the input."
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

- `x-repo-docs-paths` lists the files, folders or globs that the decision governs. Each folder ends in `/`. A reviewer reads each ADR whose paths overlap a change. Any change that breaks one counts as a finding.
- An ADR is `stable` where the user stated the decision and its reasons. It is `draft` if you wrote any part the user left out, such as the alternatives. Say which parts are yours. It takes no `verified` or `stale_after`. Decisions never go stale. A newer one replaces it.
- Never edit the decision itself. To change course, write a new ADR. Mark the old one `status: deprecated` with `superseded_by` pointing at the new one. In the new one, say what it replaces.
- Add each ADR to `docs/explanation/adr/index.md` and to the log.

## The glossary

`docs/GLOSSARY.md` is one page of `type: Glossary`, with a line for each term:

```markdown
- **Term**: what it means here, in a sentence or two.
```

- Add a term when a newcomer would not guess what a word means here. Add one too when the repo uses two words for one thing. Pick one, and list the other as "not: …".
- Keep the list in alphabetical order. A term that needs more than two sentences needs its own explanation page. Link that page from its line.
- The glossary is a living page: `status: stable`, with no `verified` or `stale_after`.

## Tools that write these for you

A tool may write ADRs and glossary lines during a design talk. One example is the `decisions = true` setting of `workshop`. Its keys may carry its own prefix, such as `x-workshop-paths`. Read either prefix for the paths. Keep whichever is there.
