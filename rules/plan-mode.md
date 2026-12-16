---
paths:
  - "**/.claude/tickets/**/plan.md"
audited-by: [code-complete]
---
# Plan Mode

## How this file is organized

Part A covers planning a ticket, Part B what every plan file contains, Part C executing the plan. Everything specific to one plan type is in its file in `~/.claude/plan-types/`.

# Part A: Planning a ticket

## Requirements come from the ticket

- **Requirements come only from the ticket or from questions asked directly of the product owners, never from Eli.** Eli never rules on the AC and never reads the plan file.

## Start, every type

1. **Read the ticket with `/eli--read-ticket`. If it isn't in Develop yet, ask the move-to-Develop y/n before attempting the move, and move it on the "y".**
   - **Check Eli's own open PRs for duplicate tickets.** List them (`gh pr list --author eli-swyfft --state open --limit 200 --json number,title,files`) and read each one's tickets with `/eli--read-ticket`. The step-4 message names every PR whose ticket duplicates or partly duplicates this one. Never look at other developers' open PRs.
2. **Pick the type by heading 1 of each file in `~/.claude/plan-types/`.** The more specific type wins. Confirm it with Eli.
3. **Read the subsystem docs, the type's file, and the ticket's existing plan if there is one.**

## Discovery: bugs, the LogMonitor types, the rater types

- **Before any plan exists, done the way the type's file says:** queries (prod-copy ones go to Eli), throwaway tests, log searches, or dropping in new raters and reading the diff. No plan file, no Q&A about method; `resume.md` carries it across compactions. A finding that ends the work ends it there.
- **A type whose file has no Discovery section has no discovery.** Planning reads the ticket, the docs and the existing code, then writes the plan. It never writes or runs code, in any language, to try the change out or to see what it would find. Execution answers that.

## End, every type

4. **Settle the design from the ticket and what discovery found:**
   - **The smallest change that meets the AC.** A repo convention or another ticket's precedent never justifies more, and a mechanism the ticket names is the design.
   - **Same requirement, same behavior.** When the ticket gives several carriers, configs or product lines the same requirement, the design gives all of them the same behavior. A difference in how those carriers or configs are built today, such as an element one has and another lacks, is code to change, never a reason for their behavior to diverge. A design where their behavior diverges is unacceptable.
   - **Design against `development` plus Eli's open PRs.** Their code isn't on `development` yet and merges soon. When one changes code the design touches, the plan stacks on that PR instead of writing a second copy of its code.
   - **Frontend and post-bind work is Eli's call, and he hears it the moment the design shows it.** When the design changes frontend code (`Swyfft.Web/Client/`) or post-bind code (`code-ownership.md` § "Which team owns code"), stop and tell Eli in its own message, before any other question and before the outline. The message names those files and their owning group (`frontend`, or Wayne's `postbind`). When all or most of the design's changes are in that code, the message recommends handing the ticket to that group. When the piece is small, such as a one-line change or a configuration change, the message asks whether it stays in the plan. Planning goes on only once Eli rules.
   - **A question goes to Eli only when the ticket's words support two readings that produce different code, or the ticket conflicts with the code or a rule.** Questions that affect the outline are asked before the outline, one at a time. The outline goes for approval only once all of them are answered.
5. **One message to Eli:** what the ticket asks for, what discovery found, the outline, and the tests, one line each (new, changed or run only; the behavior in plain words; unit, integration or acceptance; the test class). Not grouped by AC; build, audits and review left out. It ends with a go-ahead.
6. **Write the plan from the outline Eli approved in step 5, run `/eli--plan-audit`, and ask "Execute now?"**
   - **Save the plan with the `Write` tool, never through a shell command.** The repo's hooks scan the full text of every shell command, so a plan that mentions `git push` gets blocked.

## Banned

- **A question the ticket, the rules, the code or a check answers.**
- **A concern nothing in hand supports, raised as a question, a query, a test or a design change.**
- **Changing an AC without evidence the ticket is wrong.**
- **Reopening Q&A because Eli asked a question.** Answer it.
- **A guard, branch or test case for a scenario outside the defect the ticket reports, such as a contrived combination of conditions or a case no production path reaches.** The code and tests cover the reported defect and its AC, and nothing more.

---

# Part B: REQUIRED CONTENT in every plan file

- **`/eli--plan-audit` checks every plan against this structure.**

## Ticket folder, plan, & artifacts

- **Each ticket's work lives in `~/.claude/tickets/{ticket-ids}-{title-slug}/`** (single: `SW-52867-<title>`; multiple: all IDs ascending plus a combined title, e.g. `SW-51860-SW-52867-<title>`; no primary ticket):

- **`plan.md`**: opens with a header listing every `SW-XXXXX` with its YouTrack link, and the title(s). Tracked in git.
- **`artifacts/`**: every dump the work produces. Bulky dumps are gitignored. `artifacts/db-queries/` (query SQL and results) and `artifacts/pr/` (PR body files) are tracked in git.

- **Nothing goes loose or in sibling folders.** The dump scripts (`read-ticket`, `Run-DotnetTest`, `Run-Seed`, `Search-SolarWinds`, etc.) take the ticket folder name and write into its `artifacts/`. The one designed exception is `~/Documents/RaterUploads/<ticket-folder>/`, which holds copies of edited raters staged for upload to SharePoint (`~/.claude/plan-types/excel-rater-plans-common.md` flow step 5).

## Plan File Preamble

Every plan file begins with this block after the title and type:

> **Execute steps in order. Never skip ahead, reorder, or deviate. If you encounter anything that prevents adherence to this plan, HARD STOP — explain the blocker and wait for instructions.**
>
> **Everything that can run in the background runs in the background: builds, tests, seeds, scripts, searches and agents. Never run one in the foreground.**
>
> **Every script logs its progress as it runs: each step as it starts, how many items are done out of the total, and the time elapsed. Never run a script that doesn't.**

## Acceptance criteria (MANDATORY)

- **Directly under the preamble:** the numbered AC list from the ticket, each with its ticket source. The AC coverage map maps onto these numbers and nothing else.

## IMPORTANT: Step 0a: Confirm the ticket(s) are in Develop

First, before the pre-reads and the branch, for every ticket the plan covers, read its Stage:

- **Earlier than Develop (Backlog, Ready for Dev):** move it to Develop and tell Eli. No Gate 2 approval needed, same as the post-PR move to Review (`updating-tickets.md`).
- **Develop or later:** leave it. Never move a ticket backward.
- **YouTrack unreachable:** HARD STOP and ask.

## Subsystem Pre-Reads: Required Before Step 0b

- **Above Step 0b, list as required pre-reads the governing `CLAUDE.md` of every subsystem the plan touches, matched by topic, not path (`Data/{State}/Homeowner/ByPeril/**/*.xlsm` is governed by `Swyfft.Seeding/ExcelLoaders/CLAUDE.md`, not `Data/CLAUDE.md`).** The root `CLAUDE.md` "Namespace-Specific Documentation" table is the index. Format:

> **Pre-read (subsystem orientation):**
> - `Swyfft.Seeding/ExcelLoaders/CLAUDE.md`
> - `Swyfft.Services.Excel.IntegrationTests/CLAUDE.md`

- **The pre-reads also list the plan's type file and every rules file and skill the work depends on, so the plan serves as the resume file in `compaction.md`.** A plan that adds or changes a test also lists `Swyfft.TestUtilities/AGENTS.md`, `Swyfft.TestUtilities/ConstantsAndExpects/AGENTS.md`, the target test project's `AGENTS.md` and `.claude/rules/dotnet-testing.md`, and names the test's base class and what it supplies.

## Creating a test's subject: two MANDATORY reads before the arrange

- **Each kind of test subject (quote, policy, claim) has one sanctioned creation path, never recalled from memory.** Before writing any arrange, and again before executing that step, read:

1. **The test-setup docs in full:** `Swyfft.TestUtilities/CLAUDE.md` (test types, base classes, § "Homeowner Quote Setup"), `Swyfft.TestUtilities/ConstantsAndExpects/CLAUDE.md` (test addresses), the target test project's `CLAUDE.md` (its test-data section names the creation helper), and `.claude/rules/dotnet-testing.md`. Listing them as pre-reads doesn't count.
2. **Existing tests for the same subject, matched on product line, carrier and config family.** Copy an arrange from those, never from a test of a different subject.

- **The plan carries the exact creation call and the doc sentence that prescribes it.** Without both, HARD STOP. The HARD STOP is the failure path, not an option: find the call while planning, from the docs or an existing test of the same subject on `development`, and never defer it to a stop during execution.

## IMPORTANT: Step 0b: Create a Branch

- **Every plan, before any step that writes code:** if the current branch is `development`, `beta`, `master` or another ticket's branch, create one with `/create-branch` and push it.

## Code ownership: every plan says who owns the code it changes (MANDATORY)

- **Every plan lists each file it changes with its owning group, from `code-ownership.md` § "Which team owns code".** Every file in frontend code (`Swyfft.Web/Client/`) or post-bind code also carries Eli's ruling to keep it, quoted in his words. Without that ruling, HARD STOP: the work goes back to Eli to hand off (Part A § "End, every type").

## The type's steps and stops

- **Every plan declares its type, which sets its workflow and HARD STOPs.** Stop at those boundaries, not between file edits within a phase. The type's steps and stops come from its file in `~/.claude/plan-types/`.

### Closing stops

Every type ends with these:

1. **HARD STOP: code complete.** Tell Eli the diff is ready for his review in GitHub Desktop, without printing it, and ask him nothing else in that message. Wait for him to say his review is done. Only then ask to run the tests.
   - **No build while his review is open.** Make the changes he asks for during the review without building. The build runs once he says the review is done.
2. **HARD STOP: tests complete.** Report results and end the message with "Verification done? (y/n)".
3. **HARD STOP: before irreversible actions** (push, PR, seeding, external posts). Wait for approval.

## Seeder Overrides: required for every new not-yet-live state config

- **A plan adding a `HomeownerStateConfig`, `FloodStateConfig`, `CommercialStateConfig` or `DbbStateConfig` with a future prod go-live carries a seeder override for each, with concrete `NewQuotesOn` and `RenewalOn` dates, never `(YYYY,M,D)` placeholders, computed per `quote-def-dates-and-ordering.md` § "Computing a new override's dates".**

- **MANDATORY: a plan adding a `HomeownerStateConfig`, `FloodStateConfig` or `DbbStateConfig` runs `/eli--quote-def-override-audit` during planning, before computing the new dates;** removing a predecessor's stale override changes the dates the new one must clear. Remove flagged overrides in the new overrides' product lines, and move every next-version override that `quote-def-dates-and-ordering.md` § "Finding stale overrides" says moves, or record why one stays. Leave other product lines alone. The audit doesn't cover Commercial (`quote-def-dates-and-ordering.md` § "Finding stale overrides").

## State-config changes: fold-vs-stack and version doc-comments (MANDATORY, every product line)

- **A plan making a version-gated change (a new version, a fold into a parked version, or an in-place edit to a not-yet-live V1) to any `IStateConfig` implementer covers both points below, or it is incomplete:** HARD STOP.

1. **Prefer folding over stacking**, only when the ticket is silent. When the ticket or epic dictates fold or stack, follow it without justifying it or calling it a deviation. Detail: `Swyfft.Services/Common/Homeowner/CLAUDE.md`.
2. **Tag every touched config with its ticket**, new or not (a re-pointed lookup or an in-place V1 edit counts), with the one-line `///` breadcrumb per `Swyfft.Services/Common/CLAUDE.md` § "Tag Each Config Version With Its Ticket", and fix any stale "Based on Vn" pointer the change invalidates.
   - **Editing a config:** add your line; don't replace.
   - **Creating a config:** put your line in its comment.
   - **A config's ticket lines name the stories that go live with its quote def.** A shipped story's line stays even when a later story on the same quote def changes or reverts it; the later story adds its own line, and the "delete a false claim" rule in `comments-docs-and-external-writing.md` doesn't apply. A story that moved to another config before this quote def went live has its line moved to that config.

- **The plan (a) lists every touched config with its exact `///` note and (b) reproduces the "Tag Each Config Version With Its Ticket" convention verbatim at the top of the plan file, read fresh each time.** Without both, HARD STOP.

## Versioned or unversioned: every plan says which

- **A change is unversioned when it lands on a live quote def with no new config version gating it (an element added or removed, a choice added or dropped, a range moved, a type changed).** When the ticket says whether it's versioned, and gives go-live dates if so, the plan records that without relitigating. When the ticket is silent, the plan states which and why.

## Unversioned changes: the plan must test quotes created before the change (MANDATORY)

- **Every test helper builds from the current config, so no existing test exercises a pre-change quote.** When the change can put an existing quote, or its policy, out of step with its config, the plan names the test and how it builds the pre-change quote; otherwise HARD STOP. Examples: the config no longer generates an element the quote holds, generates one it lacks, replaced the default element the quote's element is bound to, no longer offers the quote's value, or runs a risk rule that would decline it.

Only two skips:

- **An existing quote could be created identically today.** Decide from the config: could a quote built under the old config be built, unchanged, under the new one?
- **The carrier/state has never launched in prod.** A line with any live config never qualifies, even when the change lands only on a parked version.

- **Whether a change may be unversioned is a separate question;** an unversioned change still must not break pre-change quotes and policies. Every plan says which holds: the test, a skip, or a trigger that never fired.

## Manual QA, when applicable

- **Manual QA applies to every change a tester can see:** anything that changes what a quote, policy, document, page or fee shows or does. The only exceptions are a refactor, a test-only change and a tooling change. A plan that claims one of those exceptions names it.

- **Manual QA instructions state conditions and actions, never how to reach them.** Each scenario states the conditions the quote, policy, reprice or other subject under test must meet, the action to take, and the expected result. The QA team knows how to set up the conditions through the UI or other means. Never read UI code, page docs or test setup to find out how to reach them, and never write screens or clicks into the instructions. The design must let QA run every scenario on beta. For example, a new config whose production go-live is weeks away needs a seeder override (§ "Seeder Overrides"). Without one, beta seeds the production date, and QA can't quote on the config until it goes live. The plan does not carry the instructions. Its last step, after the PR exists, writes them from the shipped diff, runs `/eli--audit-manual-qa-instr`, and posts them as a YouTrack comment on the story on Eli's "y", in this shape:

  ```markdown
  ## Suggested instructions for manual QA

  <only for a rater change: "The automated rater validation tests cover the rating calculation in this ticket's raters, across more scenarios than a tester could run. For the raters, manual QA only needs a smoke test that a quote gets a premium.">
  <only when the ticket changes more than the raters: "Scenarios <numbers> cover changes beyond the raters and need to be tested in full.">

  **Before you start:** <only when the change rides new quote definitions: the reused-quote warning>

  ### Scenario <N>: <what the scenario proves>
  - **Setup:** <the conditions>
  - **Act:** <the action, in numbered steps when it takes more than one>
  - **Assert:** <the expected result>
  ```

- **Use the fewest scenarios that prove the change.** One scenario covers every input that should produce the same result.

- **Suggested instructions guide QA to what the PR changes. They are not a full test plan.** Each scenario exercises code the PR adds or changes. Regression testing of behavior the PR leaves alone is QA's call, and the instructions leave it out.

- **Alternatives go in the Setup as sub-bullets.** They sit under an opener that says the subject is in any one of them ("A quote with any one of these roofs:"). Each alternative is a distinct state the subject can start in. A span of values, such as an age or a dollar amount, is one condition, written as its span.

- **The Act is the action the scenario checks, and the Assert is its result.** The Act takes numbered steps when the action takes more than one.

- **A scenario can start where an earlier one left off.** Name the earlier scenario by its number ("The quote from Scenario 1, with Roof Age 15.").

- **A lone scenario is unnumbered.** When the comment has one scenario, its heading is `### Scenario: <what the scenario proves>`.

- **Setup, Act and Assert prefer sub-bullets.** When one holds more than one item, it gets a one-line opener and one sub-bullet per item.

- **A change on new quote definitions opens with a reused-quote warning.** The comment names the new quote definitions and says three things: beta carries quotes copied from Prod; creating a quote at an address that already has a quote returns that existing quote, still on its older quote definition; and every new-business scenario starts at an address with no existing quote and confirms the quote is on the new definition.

- **A scenario that crosses quote definitions names both.** A renewal scenario names, by config name, the quote definition the policy starts on and the one the renewal lands on.

- **A scenario names each element choice exactly as the config offers it.** Read the choices from the config's `GetDefaultElementsForState` capture, never from the ticket's wording or another carrier's element. Where one ticket term covers several choices, the scenario names the choices that exercise its condition.

- **A smoke test covers the ticket's raters only, never anything else the ticket changes.** The rater validation tests in `Swyfft.Services.Excel.IntegrationTests` run more scenarios than a tester could, so for the raters, new or updated, the comment asks manual QA only for a smoke test that a quote gets a premium. Every other change the ticket makes (an element, a decline, a fee, what a page shows) gets its own scenarios, tested in full. The comment's first lines under the heading say both, word for word, as the shape above shows.

## Mandatory sections that live in repo docs: copied VERBATIM into the plan

- **When a triggered mandatory convention lives in a repo doc, the plan copies its text verbatim at the top of the plan file, as with the Excel-rater HARD RULE.** This file names only the trigger and the source.

## Keep a Progress record in the plan (MANDATORY)

- **The plan's Progress section records, at each step boundary, what completed, the outcome, and any deviation (a reused version, a scope change, a discovered constraint).** Bring a stale one current before continuing. Every entry is timestamped in local 12-hour time (e.g. `2026-08-12 2:47 PM`) and goes through the `eli--generate-progress-entry` skill, which reads the clock or the artifact's timestamp and appends the row. Never hand-write a row or type a timestamp. The plan supplies only the `## Progress` heading.

## Verification Section Structure

- **Verification is derived from the change:** one block at the end of the plan, never split into "Test plan" plus "Verification", implementer-facing flow first and reference material after.

### Execution sequence (before pushing)

- **Numbered steps in order, from the AC and the checklist.** Each `Run-DotnetTest.ps1` line names the test artifact it exercises.

### Tests to add or modify

- **Each new or extended test file:** filename, base class, and a case table (input → expected, one row per scenario). Tests follow `~/.claude/rules/testing.md`, conform to FIRST (`testing.md` § "FIRST principles govern every test"; a date-dependent test names its pinned clock date and uses literal dates), and aggregate failures across iterated inputs (`testing.md` §§ "Failure Aggregation: catch and aggregate" and "AssertionScope collects assertion failures").

- **Which tests to write, and at which level:** `~/.claude/rules/testing.md` § "Eli's testing pyramid: the fewest tests that prove the code works".

### Captured asserts to regenerate

- **List the expected diffs by file, including the files that must show zero diff.** The `/eli--prebind-validation` run lives in the execution sequence (`~/.claude/rules/captured-asserts.md`). For go-live dates, seeder overrides or new `QuoteDefinitions.txt` rows, use `~/.claude/rules/quote-def-dates-and-ordering.md`; don't re-derive.

- **An element change reaches every carrier's capture in its state and rating type.** Each `GetDefaultElementsForState` capture includes a Comparison Quote Element Ordering section that merges, by display name, the elements of every carrier in the same state and rating type (`Swyfft.Services/Elements/AGENTS.md` § "Element OrderBy and Display Ordering"). A change that adds, removes, reorders or renames an element therefore changes that section in the capture of every carrier in each state and rating type the change touches, and the plan's expected diffs list those captures too. A change to constraint codes alone doesn't reach that section, which shows display names only.

### Existing tests as regression checks

- **Tests that should pass unedited, each with a one-line reason it's relevant to this change.**

### Code-complete audit (REQUIRED in EVERY plan)

- **A written step before the code-complete HARD STOP runs `/eli--code-complete-audit <ticket-folder>` (Part C § "Code-complete audit").** A plan without it is incomplete.

### Affected integration tests (REQUIRED in EVERY plan)

- **A written step after the code-complete HARD STOP starts `/eli--affected-integration-tests <ticket-folder>` and the verification build simultaneously, in one message.** The build never waits for the skill, whose result only adds test classes to the run. The classes it finds join the execution sequence's parallel run, which starts once both have finished. A plan without this step is incomplete.

### PR-description audit (REQUIRED in EVERY plan)

- **A written step in the post-verification sequence runs `/eli--audit-pr-desc` on the drafted body file before the description is presented (Part C § "Post-Test-Approval Sequence" step 6).** A plan without it is incomplete.

### AC coverage map

- **A table mapping every AC to the test that proves it.** Each row names a test, or a theory row, that fails when the AC isn't met, for every carrier, config or product line the AC covers. One test can cover several rows. A code step or manual QA alone is not coverage.

### Checklist

#### Always candidates

| Item | Trigger to mark "yes" |
|---|---|
| Build solution (`pwsh ~/.claude/scripts/Build-Solution.ps1` — runs `Test-LineLength.ps1 -Mode local` internally as a pre-build gate; do NOT list line-length as a separate step) | Any `.cs` change |
| Targeted tests on touched project via `Run-DotnetTest.ps1` | Any production code change |
| Code-complete audit (`/eli--code-complete-audit`, before the code-complete HARD STOP) | Always |
| Adversarial review (`/review-pr`) | Always |
| YouTrack stage → Review after PR creation | Always |

#### Conditional candidates

| Item | Trigger |
|---|---|
| `/eli--prebind-validation` regen + per-file diff review | Touches elements, state configs, generators, rating-adjacent code, quote definitions |
| Seed local DB (`/eli--seed`) | Touches Excel raters, quote definitions, seeder code, EF migrations |
| Solution file consistency (all 5 `.slnx`) | New module or kernel project |
| DB query review (validate on localhost first) | New or modified SQL |

## `/eli--prebind-validation` is the default for most plans

- **Include it in the execution sequence of any plan that affects elements, state configs, generators or rating-adjacent code.** For Commercial rating work, the validation surface is in `testing-execution.md` § "Validation surface is per product line".

### Never list a test a verification skill already runs

- **Before naming a test or adding a standalone `Run-DotnetTest.ps1` line, list the plan's skills' tests with `-ListTests` (`testing-execution.md` § "Listing tests") and confirm none already runs it.** `/eli--prebind-validation` runs everything tagged `TestGroup=PreBindResidentialValidationTests` across `Swyfft.Services.UnitTests`, `Swyfft.Services.IntegrationTests` and `Swyfft.Seeding.IntegrationTests`, including `QuoteDefinitionsUnitTests`. A separate line is only for a test outside every skill in the plan, e.g. the ByPeril Excel validation tests in `Swyfft.Services.Excel.IntegrationTests`.

## A PR whose base isn't `development` gets its reviewers requested by hand (MANDATORY)

- **`.github/workflows/auto_request_review.yml` runs only on PRs based on `development`, so every PR above the bottom of a stack gets none of its reviewers.** A plan creating such a PR adds a step right after `gh pr create` (and `gh stack link`, for a stack): `gh pr edit <PR> --add-reviewer <logins>`, naming logins derived while planning from `.github/auto_request_review.yml`:

- **the `per_author` entry for `eli-swyfft`, each group expanded to its members, minus the author**
- **every group or login assigned by a `files` glob the PR's diff matches**

- **The step is its own gated write, asked as one bare-yes question, and ends by confirming the requests with the `reviewRequests` GraphQL query.**

## A PR with a migration takes the #devcorgonch schema lock (MANDATORY)

- **A plan whose diff adds a migration (a new file in a project's `Migrations` folder, such as `Swyfft.Data.Core/Migrations`) adds a step right after `gh pr create`: one message reminding Eli of both #devcorgonch (`C7RMBE5DE`) posts.** The channel tracks the global schema lock, which "helps in avoiding more than 1 person changing the database schema at once" (the channel's topic).
  - **Before the PR goes into the merge queue, the lock is taken** on the migration's database, in the channel's wording: "Taking the lock on Core". When the channel's last lock post for that database has no release after it, someone else holds the lock, and the PR waits for the release.
  - **After the PR merges, the lock is released**: "Merged and released".

## No Deferred Decisions

- **A plan resolves every open question before execution.** "TBD", "decide when we get there", "figure out later", "we'll see what makes sense" and "leave as an exercise" mark a punted decision: settle it now. When a decision depends on a result only execution produces, the plan adds a HARD STOP at that step, naming the decision.

## Never guess a script flag

- **Never guess a script flag or console-task parameter.** Before writing one into a plan, read its definition (a script's `param(...)` block, e.g. `~/.claude/scripts/Build-Solution.ps1`, `Run-Seed.ps1`, `~/.claude/scripts/Run-DotnetTest.ps1`), never a sibling's. When explaining where a stale arg came from, research before answering.

## FULL-COVERAGE MANDATE

- **Every plan reflects every rule in this file, not only the sections Part B lists:** the type file's rules, every Part B section (or `N/A — <reason>` for conditional ones), and every Part C rule that produces a step (the plan type's HARD STOP sequence, the code-complete audit, the PR-description audit, build-once-then-parallel test runs, reading every changed captured-assert file, the post-test-approval sequence). A plan that drops a rule is incomplete. `/eli--plan-audit` enforces this on every plan, skill-made or hand-written.

---

# Part C: How to EXECUTE the plan

## ALWAYS FOLLOW THE PLAN

- **Execute steps in order.** Never skip ahead, reorder or deviate. A step waits on its dependencies. Anything that prevents adherence is a HARD STOP: explain the blocker and wait.

## A plan you wrote is your claim, not authority

- **Never cite a plan section you wrote as the reason for a decision.** Only Eli's rulings, recorded in his words, carry his authority. Cite one of those, the ticket, a rule or the code. A plan choice with none of those behind it goes to Eli as your own choice.

## Label what a rule requires you to say

- **A statement a rule or the plan requires at a stop (the deprecated-carrier check, an audit result, a mandated confirmation) goes under a label naming it as required, such as `Required deprecated-carrier check:`.** It never reads as a caveat or a concern.

## Read repo files with the `Read` tool, code files above all

- **Read every repo file with the `Read` tool, code files first, while planning and executing.** A `Read` or `Edit` loads that subtree's `AGENTS.md` and the matching path-scoped `.claude/rules/*.md`; a Bash read (`cat`, `sed`, `head`) loads nothing.

## Build Once, Run Tests in Parallel

- **When a verification step runs several suites, build once with `pwsh ~/.claude/scripts/Build-Solution.ps1`, wait for it to finish, then launch every suite in one message with `-NoBuild`.** The build and every suite run in the background with no `| tail` (`core-behavior.md` § "Other", `windows-tooling.md`). Before adding a runner (`Run-DotnetTest.ps1`, `/eli--prebind-validation`, any wrapper) to the parallel block, read its `param(...)` block or SKILL.md, and pass its skip-build flag if it builds by default. Never run independent suites sequentially.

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
   1. **MANDATORY: `Read` `~/.claude/rules/pr-creation.md`.** A dedupe notice that it's already in context is not permission to skip the rules; use the content that is there.
   2. **Write the draft to a body file under the ticket's `artifacts/pr/`.**
   3. **Run `/eli--audit-pr-desc <body-file>`, every time.**
   4. **Present only the audited description.** Eli never sees the pre-audit draft.
   5. **Iterate until Eli explicitly approves the text.** **HARD STOP** until he does.
7. **HARD STOP**, then create the PR by hand (`gh pr create --body-file` per `pr-creation.md`).
8. **Move the YouTrack ticket to Review if its Stage is Backlog, Ready for Dev or Develop.**
9. **When the change is tester-visible, write the manual-QA instructions, run `/eli--audit-manual-qa-instr`, and post them as a YouTrack comment on the story on Eli's "y".**
