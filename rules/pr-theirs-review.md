---
audited-by: []
---

# Reviewing Other People's PRs

## Before reading the diff

1. Read the PR's ticket with `/eli--read-ticket`. For an epic or parent, find the child this PR implements. Be able to state the ticket's purpose before touching the diff, and investigate any mismatch between the PR and the ticket's scope.
2. Read the base version of every touched file with `git show development:path/to/file` (never check out another branch), plus callers and usages, until you understand the problem well enough to implement it yourself.
3. Read every existing review comment and bot review, noting which points are valid, already addressed, or worth verifying.

## Reviewing the diff

- Comment only on fundamental bugs or red flags. No nits, no style.
- **Settle what you can, ask what you can't.** The review checks every open question about a finding as far as the code, tests and data allow. A part it can't settle goes in the comment as a question, never as a hedge. Proving the change works is still the PR author's job.
  - Wrong: "This breaks unless the vendor's response includes `X`, which I couldn't confirm."
  - Right: "When the vendor's response leaves out `X`, `Y` keeps the old value. Can it leave out `X`?"
- **The comment carries what the author needs to act on it**: what triggers the problem, the conditions it needs, and what goes wrong. Whatever Eli is told about a finding's reach or impact goes in the comment too.
- **The comment says what is wrong and what is expected.** A description of what the code does reads the same whether the behavior is right or wrong. The comment opens with the defect, states the expected behavior, and names where that expectation comes from, such as the ticket or a documented rule.
  - Wrong: "When the payment fails, the order stays in `Pending`." The author can't tell whether that's a problem.
  - Right: "When the payment fails, the order wrongly stays in `Pending`. The ticket says a failed payment cancels the order."
- A finding about a specific file/line is an inline comment (`pr-review.py comment --inline`). Top-level comments are for feedback with no location.
- A subagent doing any part of the review gets the hard caps in `pre-pr-review.md`.

## Review the PR as it is now

A review covers the PR's current head. Record the head SHA the review read. Before presenting a PR to Eli, and again before posting, compare that SHA with the PR's current `headRefOid`. If the head moved, review the new commits before presenting. Never offer approving unreviewed commits as an option.

## Laurel Nichols's captured-assert updates: verify every change is expected

When a PR by Laurel Nichols (`LaurelNichols`) changes captured-assert expected-result files, the review verifies that the new values are expected. Trace each distinct change to the merged PR whose code produces it, and confirm the new value is that PR's intended output. A change no merged PR explains is a finding. Approval waits until every change is traced, and the presentation names the PR behind each change. Every approval, a plain one included, comes with a top-level comment. The comment says the PR is approved and the new values are correct, and it names the PR behind each change.

## Presenting PRs to Eli

Name the author every time a PR is mentioned: tables (an Author column), groupings ("#20760 (justinswyfft)"), prose, follow-up restatements, standups.

## Posting the review

- All posting goes through `~/.claude/scripts/pr-review.py` (`approve [--inline <json>]` / `comment --inline <json>` / `request-changes --body-file <f>` / `reply <comment-id> --body-file <f>`). Raw `gh pr review`, `gh pr comment` and `gh api ... POST .../reviews|/comments` are blocked; reads are not. A non-zero exit means nothing reliable posted.
- A response to another reviewer's inline comment is a `reply` in that thread, never a top-level comment.
- Approvals carry no body text. Once Eli says approve, run `pr-review.py approve <PR#>`.

## Review actions (least to most severe)

| Action | Meaning | Merge impact |
|---|---|---|
| **Approve** (no body) | Clean, nothing to say | Counts toward required approvals |
| **Approve** + top-level comment | Approved, with an optional observation | Approved; comment is FYI only |
| **Approve** + inline comment | Approved overall, but this specific thing needs to be addressed | Approved, but the inline thread blocks merge until resolved |
| **Comment only** | Not ready to approve; has concerns that need discussion | No approval counted, no hard block |
| **Request Changes** | Like Comment, but this PR is dangerous to merge as-is | Hard block: author must address and re-request review |

## Comment types

| Type | Blocking? | Use for |
|---|---|---|
| **Top-level** (body text) | No | Optional suggestions, general observations, FYI |
| **Inline** (on specific lines) | Yes, the thread must be resolved before merge | Questions, issues or suggestions the author must address, by fixing or by explaining why no change is needed |
