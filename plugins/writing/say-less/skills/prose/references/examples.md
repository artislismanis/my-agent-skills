<!-- vale off -->

# Examples

Before/after pairs. Find the closest context for the type of prose you are writing.

Each bad example fails one or two rules in otherwise serviceable prose, because that is how real drafts fail. Prose stacking eight faults is easy to spot and teaches nothing. The fault is named under each pair.

## Documentation

### Bad
>
> The auth system issues OAuth tokens rather than session cookies, which
> means downstream services need to accept a new credential format.

### Good
>
> The auth system issues OAuth tokens. Downstream services must accept a
> bearer token.
>
> - All endpoints validate `Authorization: Bearer <token>`.
> - Access tokens expire after 24 hours.
> - Refresh tokens last 30 days.

The fault is the trailing "which means": the consequence is the point, so it gets its own sentence rather than trailing off the first. The Good also carries the docs shape, a short lead then bullets.

---

## PR description

### Bad
>
> Handles `null` user IDs in the avatar resolver. Logged-out users were
> previously triggering a 500 on every profile page load, which is no longer
> the case.

### Good
>
> Handles `null` user IDs in the avatar resolver. Logged-out users hit a `500`
> on every profile page, 200 reports a week in Sentry.
>
> - Returns the placeholder avatar when `userId` is null.
> - Test added in `avatar.test.ts`.
> - Same fix needed in three other resolvers; tracked in PROJ-1234.

The fault is transitional language. "Previously" and "no longer" describe the diff, which the reader already has. State the problem and the number.

### Bad (right facts, three times the words)
>
> - A blank event date takes the request month end rather than failing the
>   row, which is what lets `event_ts` be NOT NULL. `event_ts_defaulted`
>   records where that happened.
> - Blankness is read off the raw cell: coercion turns an empty cell and
>   unparseable text alike into NaT, and defaulting the latter would widen
>   that row's look-back window to the whole month without saying so.

The fault is bulk: two bullets, five sentences, and the reasoning a reviewer can read in the diff. Unwrapped in a PR body each is still "one line", so the shape passes while the prose does not.

### Good
>
> - A blank event date takes the request month end, marked by
>   `event_ts_defaulted`. Text that fails to parse is rejected.

The rule the reviewer checks survives. The rationale belongs in the PR description.

---

## JIRA ticket

### Bad
>
> Title: Avatar caching needs investigation
>
> Avatar images do not refresh until the user clears their browser cache.
> This might be a caching layer issue. Worth looking into.

### Good
>
> Title: Logged-in users see stale avatar after profile update
>
> Avatar images do not refresh until the user clears their browser cache.
> 5-10 support tickets a week, P2 customer impact.
>
> Reproduction:
>
> - Log in as any user.
> - Upload a new avatar via Settings.
> - Reload the profile page. Old avatar persists.
>
> Acceptance:
>
> - New avatar visible within one page reload.
> - No regression in CDN cache hit rate.

The faults are a hedge ("might be") and a title naming the activity rather than the symptom. A title should say what is wrong, not what someone will do. The Good also carries the ticket shape, the symptom then reproduction and acceptance.

---

## Code comment

### Bad

```js
// Regression for the 2026-05-23 capability sweep (S9.3): wrong-type args
// must surface a schema-validation error, not the generic "File not found".
// Without this guard, callers can't tell whether they sent a typed-wrong
// argument or genuinely asked for a missing file.
it("rejects wrong-type path with Invalid arguments", ...)
```

### Good (no comment; the name says it)

```js
it("rejects wrong-type path with Invalid arguments", ...)
```

The faults are a sweep name and date the next reader of the file cannot use, and three sentences where the budget is none. The test name carries the rule.

---

## Inline comment

### Bad (commit-message style)

```js
// Now retries 3 times instead of 1 to handle flaky upstream.
await retry(call, { attempts: 3 });
```

### Good (shape, not change, pointing at the document)

```js
// Upstream is flaky under load; see docs/upstream-retries.md.
await retry(call, { attempts: 3 });
```

The fault is commit-message voice. "Now" and "instead of 1" compare against a previous state the next reader of the file never saw. The Good ships only where the document it names holds the context and the decision.

---

## Docstring

### Bad

```python
def resolve_accounts(request_id: str) -> DataFrame:
    """Resolve the accounts for a request.

    This function is called by the processing job after intake validation
    has completed, and its output feeds the matching step downstream. It
    was added to support account groups.

    Returns:
        The resolved accounts.
    """
```

### Good

```python
def resolve_accounts(request_id: str) -> DataFrame:
    """Look up every account named in the request for access.

    The parent of a group is one account row. Naming it covers the
    parent alone, and none of the accounts under it.

    Returns:
        One row per account looked up.
    """
```

The faults are scope and history. A file knows what it imports, reads and writes, so the caller and the downstream step are out of bounds, and why the function was added belongs in the commit. The Returns section stays because `DOC201` requires it.

---

## Commit message

### Bad
>
> Update the auth middleware
>
> Added a token check to the cached-route branch and removed the early
> return that skipped it.

### Good
>
> Validate OAuth tokens on every request
>
> An expired token reached the handler on any cached route. Validation
> runs before the cache lookup.
>
> Fixes PROJ-1234.

The faults are a title naming the file touched and a body walking the diff. A commit body says what was wrong; the diff already says what changed.

---

## Slack message

### Bad
>
> Avatar bug: the caching layer probably needs a look. Worth 15 minutes this
> sprint?

### Good
>
> Avatar bug: caching layer needs review. Worth a 15-minute look this
> sprint? @alice can you take it?

The faults are a hedge ("probably") and a missing owner. A message asking for work names who is being asked.

---

## Design doc section

### Bad
>
> ## Auth layer capacity
>
> The auth layer fails open above 2,000 RPS, and the marketing campaign on
> 15 June projects 5,000 RPS, which means unauthenticated requests would get
> through.

### Good
>
> ## The auth layer fails open under load above 2,000 RPS
>
> The marketing team expects 5,000 RPS during the campaign, so unauthenticated
> requests will get through. Three options follow, each with cost, risk and
> timeline.

The faults are a topic header where the finding would fit, and one sentence carrying three ideas. The Good also carries what follows a finding header, the options and what each costs, risks and takes.

---

## Review comment

### Bad
>
> The docstring budget is wrong: ruff does not enforce docstring sections,
> so "the sections the linter requires" should say it is a convention.

### Good
>
> Keeping the docstring row: `pyproject.toml` selects `DOC` with
> `preview = true`. `DOC201` then fails a returning function with no Returns
> section.

The fault is a confident claim about configuration nobody opened. Naming the setting turns an opinion into a fact the reader can check.

---

## When to add an example

Add a context here when:

- You have an actual before/after pair from this project, AND
- It illustrates a rule that the SKILL.md or a reference covers, AND
- The transformation teaches something the existing examples do not.

Real examples beat invented ones. Invented examples are fine when no real one exists yet. Keep the bad version failing one or two rules: a bad example that fails everything teaches nothing about the marginal case.
