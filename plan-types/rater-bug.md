# Plan type: Rater bug

## The existing Excel tests come first (MANDATORY)

- **The existing Excel tests are the ones in `Swyfft.Services.Excel.IntegrationTests`.** The validation tests compare the C# to the rater. The audit diagnostic tests re-run the audit on a purchased quote.
- **Take these in order, and stop at the first one that catches the bug:**
  1. **Run an existing test unchanged, when its result isn't already known.** When the ticket or the code already shows that the test passes with the bug there, go to 2.
  2. **Expand an existing test.** Sweep the missing value, add the address, name the config in `AlwaysIncludedConfigs`, remove the exclusion, or tighten the tolerance.
  3. **Write a new test,** only when no existing test covers the bug and none can easily be expanded to cover it. It goes inside the existing Excel test infrastructure, where `excel-rater-plans-common.md` § "A validation test goes on the shared base, and skips where it doesn't apply" puts it.
- **A new test is never written before Eli approves the outline.** The outline names each existing test that was checked and says why it can't easily be expanded.
- **Never write a unit test for an Excel bug.** A unit test compares the C# to the C#. The validation tests compare the C# to the rater.

## Required reading

- **The rater playbooks, in full:** `~/.claude/plan-types/excel-rater-plans-common.md`, plus `ho-excel-rater-plans.md` (Homeowner) or `co-excel-rater-plans.md` (Commercial). They govern the HARD RULE header, the pre-reads, seeder-first, versioning, the verification surface and the rater-edit flow.
- **`Swyfft.Services.Excel.IntegrationTests/AGENTS.md`, in full, before any test is run, expanded or proposed.** It says what each test compares and which settings decide what the sweep rates.

## 1. What makes it a Rater bug

- **A defect in a rater already on disk, in C#-vs-rater parity, or in the Excel rater service, with no new rater delivered.** Supersedes Bug.

## 2. Requirement

- **The behavior the ticket expects.** Scope is the reported mechanism plus whatever is part of the same defect, and an incomplete report doesn't narrow it.

## 3. Discovery

- **Discovery finds what is wrong in the rater or the C#, and which existing test catches it.**

### Steps

1. **Start from the ticket's evidence:** quote IDs, attachments, log queries, and the cells or factors it names. Someone else's diagnosis, the ticket's included, is a starting point: verify each of its claims.
2. **Read both sides.** Read the rater from its baselines (`excel-rater-plans-common.md` § "Researching rater structure — read the pre-dumped baselines"). In the C#, read the full inheritance chain, base to leaf, before saying what a class does or doesn't override.
3. **Run the existing test that covers the bug, unchanged, when its result isn't already known:**
   - **The ticket is a failing test:** that test.
   - **The ticket names a purchased quote:** `/eli--byperil-audit-diagnostic` on that quote.
   - **Anything else:** `EachElementOption_ShouldBeExpected` on the affected leaf. It compares every factor, coverage, minimum premium, fee and total.
4. **When that test passes with the bug there, find what hides the bug, unless the ticket or the code already shows it.** Check whether the sweep ever rates the value, the address and the config, whether the leaf excludes the element, and whether a tolerance absorbs the difference.
5. **Try the expansion, on the ticket's own branch** (`plan-mode.md` § "IMPORTANT: Step 0b: Create a Branch"). An expansion that catches the bug stays as the regression guard. One that doesn't is never committed.

### When discovery ends

Every part of the reported defect gets one disposition:

- **Fix**: an existing test catches it, or no existing test can easily be expanded to cover it and the outline proposes a new one. In the second case the cause is a hypothesis, labeled as one, until that test fails on current code.
- **Already fixed**: the data shows where it failed, and the test from step 3 passes on current code.
- **Not a defect**: the data shows the rater and the C# doing what they were meant to do.
- **Spin off**: the evidence already gathered proves a different defect, with its own cause, and the reported one is fully fixed without touching it. It gets its own ticket, filed only after Eli approves it.

- **Eli decides whether the rater or the C# changes.** Ask him before the outline, with the config's live status and the options from `Swyfft.Services/Premium/AGENTS.md` § "The rater is the acceptance criteria".

## 4. Banned at every stage: discovery, design, the plan, execution

- **Naming a cause from code reading alone.** The proof is an existing test that fails, the factor the audit diagnostic names, or the ticket's own explanation confirmed in the code.
- **Suspecting established infrastructure:** ClosedSets, `SwyfftVersion`, `GetTableVersion`, equality operators, DI, EF. Unless the ticket is changing it, treat it like framework code.
- **Searching git history across the whole repo.** A history search names a file or a method.
- **Investigating a finding outside the defect to decide whether it belongs.** It gets one line under "noticed", and never rides along on another finding as a caveat.
- **Pairing a finding with a claim that the next step will prove it.** Say what the evidence would rule out.
- **Writing a plan for the investigation, or asking Eli how to investigate.**

## 5. Steps and stops

1. **The regression guard.** An existing test that already fails needs no edit and no stop. An expanded or new test is run and seen to fail on current code, goes through `/eli--code-complete-audit <ticket-folder>`, and stops for Eli's approval.
2. **The rater edit, when the rater changes.** `excel-rater-plans-common.md` § "Rater edits — when warranted, and the SharePoint flow" governs it, and the plan carries the prepared edit before it counts as written. `Read` that section when writing the step and again when executing it.
3. **The C# fix, when the C# changes,** seeder first (`excel-rater-plans-common.md` § "Implement the seeder first").
4. **The closing stops** (`plan-mode.md` § "Closing stops").

- **There is no scoping checkpoint.** With no delivery there is no baseline diff to scope from.

## 6. Verification

- **The existing Excel tests prove the fix,** on every affected leaf, with the rest of the playbook's verification surface.
- **A bug the audit found is also verified by re-running the audit on the record that failed,** with the fix in place: `/eli--byperil-audit-diagnostic`.
- **A failure only in fees is fixed by writing the fee the C# charged into the rater.** Its test is that audit re-run, and the validation tests get no new test for it. The audit exists to catch a premium charged wrong, and fees come from the QuoteFees system, not the rater.
