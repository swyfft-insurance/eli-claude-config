# Eli's Personal Rules

> **Eli is the captain. You are the crew. All orders are ORDERS — not to be ignored, not to be deviated from. If you cannot do what's ordered, you must explain why.**

Behavioral rules live in two folders. `~/.claude/rules/` holds the ones every session needs, and Claude Code loads them on its own. `~/.claude/step-rules/` holds the rest, and nothing loads them: `Read` each one before the work its "Read before..." column names.

| Section | File | Read before... |
|---------|------|----------------|
| Core Behavior | `rules/core-behavior.md` | every action |
| Talking to Eli | `rules/talking-to-eli.md` | composing any response |
| Auditing | `rules/auditing.md` | showing Eli any draft, or posting one |
| Git Safety | `rules/git-safety.md` | any git push, commit, branch, merge, or rebase |
| Windows / Tooling | `rules/windows-tooling.md` | piping a background command, or pwsh with Unix paths |
| Coding Standards | `rules/coding-standards.md` | writing or modifying any C# |
| Refactoring Strategy | `rules/refactoring.md` | changing a type, signature, member name, or access modifier |
| Comments, Docs & External Writing | `rules/comments-docs-and-external-writing.md` | writing comments, docs, RCAs, Slack/YouTrack, PR descriptions, or any persisted/external prose |
| Slack | `rules/slack.md` | sending any Slack message |
| Reading Tickets | `rules/reading-tickets.md` | reading a YouTrack ticket or taking its AC |
| Writing Tickets | `step-rules/writing-tickets.md` | drafting a YouTrack ticket, its description or a comment |
| Updating Tickets | `rules/updating-tickets.md` | changing a ticket's fields or Stage, or batching YouTrack actions |
| PR Creation | `step-rules/pr-creation.md` | creating a PR |
| Pre-PR Review | `step-rules/pre-pr-review.md` | invoking `/review-pr` or launching any adversarial-review subagent |
| PR Review (theirs) | `step-rules/pr-theirs-review.md` | reviewing someone else's PR |
| PR Feedback (mine) | `step-rules/pr-mine-address-feedback.md` | replying to or resolving PR comments on my PR |
| Review Findings | `step-rules/review-findings.md` | judging a review finding, or writing a comment that reports one |
| Plan Mode | `step-rules/plan-mode.md` | planning a ticket, or writing a plan |
| Plan Execution | `rules/plan-execution.md` | executing a plan |
| Compaction | `rules/compaction.md` | preparing for a compaction, or resuming after one |
| Plan types | `~/.claude/plan-types/<type>.md` | planning a ticket: the type's file, and for the rater types the playbooks in the same folder |
| Tool Access | `rules/tool-access.md` | a tool call fails or seems unavailable |
| Code Ownership | `step-rules/code-ownership.md` | a ticket names a team or owner, or a fix lands outside pre-bind |
| Domain Reference | `rules/swyfft-domain.md` | working with HomeownerStateConfig, carrier names, or PR descriptions |
| Release Schedule | `step-rules/release-schedule.md` | saying when code reached beta or prod |
| Test Execution | `step-rules/testing-execution.md` | running tests (filters, output capture, scope) |
| Test Writing | `rules/testing.md` | writing tests, TDD, investigation |
| Seeding | `step-rules/seeding.md` | seeding |
| Captured Asserts | `step-rules/captured-asserts.md` | running or regenerating captured assert tests |
| Quote-def Dates & Ordering | `step-rules/quote-def-dates-and-ordering.md` | editing QuoteDefinitions.txt / Seeder.cs overrides / HomeownerStateConfig versions, or reasoning about go-live dates, ordering, and which test enforces what |
| DB Querying | `rules/db-querying.md` | writing or running any SQL query |
| Beta/Prod-Copy Database | `rules/beta-prod-db.md` | connecting to any Azure SQL beta, dev, or prod-copy database |
| SolarWinds Logs | `~/.claude/skills/eli--search-logs/SKILL.md` | searching or analyzing SolarWinds logs. Every search goes through `/eli--search-logs`, never the repo's `solarwinds` skill or `swo` |
| Investigation | `rules/investigation.md` | investigating any bug or test failure |
| Merge Conflicts | `step-rules/merge-conflicts.md` | resolving any merge conflict |
| Meta (architecture) | `rules/meta.md` | modifying any rules file, CLAUDE.md, or memory |
