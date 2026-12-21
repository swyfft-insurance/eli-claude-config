---
audited-by: [code-complete]
---
# Plan Execution

## ALWAYS FOLLOW THE PLAN

- **Execute steps in order.** Never skip ahead, reorder or deviate. A step waits on its dependencies. Anything that prevents adherence is a HARD STOP: explain the blocker and wait.

## A plan you wrote is your claim, not authority

- **Never cite a plan section you wrote as the reason for a decision.** Only Eli's rulings, recorded in his words, carry his authority. Cite one of those, the ticket, a rule or the code. A plan choice with none of those behind it goes to Eli as your own choice.

## Label what a rule requires you to say

- **A statement a rule or the plan requires at a stop (the deprecated-carrier check, an audit result, a mandated confirmation) goes under a label naming it as required, such as `Required deprecated-carrier check:`.** It never reads as a caveat or a concern.

## Read repo files with the `Read` tool, code files above all

- **Read every repo file with the `Read` tool, code files first, while planning and executing.** A `Read` or `Edit` loads that subtree's `AGENTS.md` and the matching path-scoped `.claude/rules/*.md`; a shell read (`Get-Content`, `Select-String`) loads nothing.

## Build Once, Run Tests in Parallel

- **When a verification step runs several suites, they go in one command: one build, then every suite at once** (`testing-execution.md` § "Building and running tests"). A skill's runs, such as `/eli--prebind-validation`'s, join the same command. It runs in the background, never piped through `Select-Object -Last` (`core-behavior.md` § "Other", `windows-tooling.md`). Never run independent suites sequentially.

## Captured Asserts: Read Every Changed File

- **When a captured-assert regen produces diffs, open and assess every changed file individually before committing or moving on, however many there are.** No sampling.

## Code-complete audit

- **The last step before the code-complete HARD STOP is one `/eli--code-complete-audit <ticket-folder>` pass over the whole diff.** It checks the diff against `coding-standards.md`, `comments-docs-and-external-writing.md`, `testing.md` and `refactoring.md` and fixes what it finds. Unplanned work gets the same pass at its own code-complete. Every plan points at `~/.claude/rules/coding-standards.md` § "Identifier names must be self-documenting", and every identifier in its code excerpts obeys it.

## Post-Test-Approval Sequence

- **Verification ends when the agreed tests pass and Eli explicitly says it's done.** Then this fixed order runs. Never use the project `/create-pr` command; it auto-fixes review findings, against step 4.

1. **Ask once for approval to commit and push.**
2. **Commit (`SW-XXXXX: <summary>`, per `git-safety.md`) and push, checking tracking with `git branch -vv` first.**
3. **Run `/review-pr` against the pushed state.**
4. **Discuss its findings with Eli.** Never start fixing on your own.
5. **If findings warrant action, push one more commit.** Never run a second `/review-pr`.
6. **Draft and audit the PR description:**
   1. **MANDATORY: `Read` `~/.claude/step-rules/pr-creation.md`.** A dedupe notice that it's already in context is not permission to skip the rules; use the content that is there.
   2. **Write the draft to a body file under the ticket's `artifacts/pr/`.**
   3. **Run `/eli--audit-pr-desc <body-file>` on the first draft and on every draft rewritten from scratch.** An edit Eli asks for isn't audited, because he reviews the edited line himself, unless he asks for more on it.
   4. **Present only the audited description.** Eli never sees the pre-audit draft.
   5. **Iterate until Eli explicitly approves the text.** **HARD STOP** until he does.
7. **HARD STOP**, then create the PR by hand (`gh pr create --body-file` per `pr-creation.md`).
8. **Move the YouTrack ticket to Review if its Stage is Backlog, Ready for Dev or Develop.**
9. **When the change is tester-visible, write the manual-QA instructions, run `/eli--audit-manual-qa-instr`, and post them as a YouTrack comment on the story on Eli's "y".**
