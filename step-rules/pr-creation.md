---
audited-by: []
---

# PR Creation

## Filing the PR

- No Review Guide unless the commits were structured with `/logical-commits`.
- **The body goes in a file**: write it to `~/.claude/tickets/<TicketFolder>/artifacts/pr/` and pass `--body-file`. Never a multiline `--body`, and never a scratchpad file.
- **Request the `dev` team on every PR**: pass `--reviewer swyfft-insurance/dev` to `gh pr create`. Individual reviewers need no flag: `.github/auto_request_review.yml` (the `per_author` entry for `eli-swyfft`, plus `files` globs) and `.github/CODEOWNERS` add them, but neither requests a team. Requests are additive. That workflow skips drafts and runs only on `feature/`, `bug/`, `test/` and `tests/` branches targeting `development`. `CODEOWNERS` always applies.
- **Link tickets, cite PRs for prior code.** Every ticket ID in the body is a link (`[SW-49577](https://swyfft.myjetbrains.com/youtrack/issue/SW-49577)`). Every reference to prior code cites the PR that introduced it as a bare auto-link (`#19959`). Cite a commit SHA (`235a80eda15`) only when the PR alone isn't enough, and then cite its PR too.

## Writing the PR description

Read the plan in its entirety, Progress included. The plan is based on a read of the ticket and outlines exactly what we did and why, with the hurdles, key decisions and bumps along the road recorded. It is the story of the pull request.

The PR is the final unit. The description gives the final state of what we produced, never the intermediary steps:
- **What we did**, explained briefly.
- **Why**: the reason the change exists, and the reason for each key decision a reviewer needs. A reason is a requirement, a defect or a ruling, and it comes from the record: the ticket, a stakeholder's own words, or Eli's ruling in the plan. Each Why item cites its source. A description of what the code does, how it was built, or an argument for a choice is not a reason.
- **Also in this PR** (optional): changes outside the work the ticket asks for, each with its why. Include the section only when one exists.
  - **In:** a change that isn't a key decision but would make a reviewer ask why it is in the PR.
  - **In:** a captured-assert change the PR carries from an unrelated change, with the change that produced it. Whether the PR carries it at all goes to Eli first, in planning or as soon as it turns up.
  - **Out:** how the work was built, such as a method extracted so a class can override it, logic moved up to a shared base class, or a new virtual member with a neutral default.
  - **Out:** captured-assert changes the PR's own changes produce.
- **Verification**: one line per suite or check, saying what ran and the result. Describe what ran, never what didn't: no skipped-test counts or skip notes.

Write the Why first, from the record: the ticket's requirement, then each of Eli's rulings in the plan that a reviewer needs. Write What after it.

Keep it short, about 150 words before Verification, but never at the cost of meaning. Every item makes sense on its own to a reviewer who hasn't read the plan, and states its why in full.

Every claim is fact-checked against the code before the description is shown. `/eli--audit-pr-desc` runs that check.

## Audit-doc fixes: the audit re-run leads Verification

A PR fixing an audit-doc failure is verified by re-running the audit on the record that failed, with the fix in place: `HomeownerExcelQuoteAuditDiagnosticTests` for Homeowner, `CommercialExcelQuoteAuditDiagnosticTests` for Commercial. That bullet comes first in Verification:

```markdown
- Re-ran the production audit on <policy number>, the policy whose audit failed, against a prod copy with <the fix>: passes. `<HomeownerExcelQuoteAuditDiagnosticTests | CommercialExcelQuoteAuditDiagnosticTests>` runs the audit's own rater fill and `ComparePremium` on that record, and <what the fix now reproduces>.
```

## Never editorialize against the change

Never call any part of the change "unrelated", "drive-by", "while I was in there", "unfortunately", "admittedly", "hacky" or "for now". Name what a rider is and what produced it. If something doesn't belong in the PR, take it out.

## Verification reports the end state

Verification reports the PR's state when it is opened. Fixes after that follow `pr-mine-address-feedback.md` § "The PR description is a snapshot of the PR as opened".

When a fix can't reach the tests that already passed, report one passing result with the fixed tests counted. Never list the failing run, and never mark untouched tests as not rerun.

## Attaching screenshots to a PR

**A PR gets a screenshot only when Eli asks for one.** Never plan, capture or attach one otherwise, whatever the change shows. When he asks, follow `/eli--pr-screenshot`.

## Every ticket the PR covers goes in the title

`youtrack-update-on-merge.yml` moves ticket stages using only the `SW-XXXXX` IDs in the PR title. The title and the body's `## Ticket Link` section carry the same tickets, each in its own `[SW-XXXXX]`, however long the title gets. An epic never stands in for its children: list every child the PR delivers, and add the epic only when the PR delivers all of them. Otherwise tag the epic's Ticket Link line `(partially delivered)` and leave it out of the title. A PR delivering part of a multi-PR ticket uses `Part N` in the title, which skips the YouTrack update (`youtrack-update-on-merge.yml`). Enforced by `~/.claude/hooks/pretooluse.py` on `gh pr create`. No bypass.

## Name the product line in the title

After the ticket brackets: the product line in parens (`(HO)`, `(CO)`, `(Flood)`, `(DBB)`, or `(HO, CO)`), then the ticket's `IssueType` in parens (`(Feature)`, `(Bug)`). Brackets are only for ticket IDs.

`[SW-54114] [SW-54115] (HO) (Feature) Aug 8, 2026 base rate updates for AL and FL`

Enforced by the same hook. Bypass with `# no-product-line` when the PR has no product line (build, CI, tooling).

## "Stacked PRs" means GitHub's stacked pull requests feature

Driven by the `gh stack` CLI extension (`github/gh-stack`), never a hand-built chain of PRs based on feature branches. Read before any `gh stack` command: https://docs.github.com/en/pull-requests/get-started/about-stacked-prs, https://docs.github.com/en/pull-requests/get-started/stacked-prs-quickstart, https://docs.github.com/en/pull-requests/reference/stacked-prs-cli-commands, https://docs.github.com/en/pull-requests/tutorials/roll-out-stacked-prs. A stack is one linear chain: the PR that merges first targets `development`, each later PR targets the branch of the PR that merges just before it, and they merge in that order through `development`'s merge queue. Branching stacks are not supported.

- **Describe a stack by merge order: "merges first", "merges second" and so on.** Never "bottom", "top", "above" or "below", even though GitHub's docs and `gh stack` output use them. Name each PR as `talking-to-eli.md` § "Ticket numbers: never bare" requires.
- **In most cases, the older PR merges first.** Merging a newer PR first makes the older one wait on the newer one's review and fixes.
