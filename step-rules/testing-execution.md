---
audited-by: [code-complete]
---

# Test Execution

## ⚠️ Acceptance tests are slow: run only the ones the change needs, and only the cases it needs

An acceptance test (any `*.AcceptanceTests` project, the API lifecycle matrix included) takes minutes to tens of minutes per test. Run one only when no unit or integration test can prove the behavior, and then run only that test:
- **Filter to one class and one method,** never a namespace, trait or suite.
- **Run only the cases the change needs.** In a theory or matrix, comment out every row the change doesn't reach for the run, and restore them before the commit.
- **A behavior the change's unit or integration tests already prove gets no acceptance run.**

## Test Scope
Match test scope to change scope: a changed test file runs that test, and changed production code runs the tests that cover it. Never default to the full suite.

## Select tests by namespace

Tests are organized by folder, and so by namespace, for a reason: each namespace groups the classes that cover one area. Use that. Select a group with one namespace filter, never one run per class. For example, `Swyfft.Services.Excel.IntegrationTests.Homeowner.FL.EAndS` holds the rater validation class of every FL E&S Homeowner carrier.

## Building and running tests

`pretooluse.py` blocks a build or test command that doesn't have the form below. Every form runs with the PowerShell tool.

- **A build checks line length first:**
  ```powershell
  pwsh -NoProfile -File "$HOME/.claude/scripts/Test-LineLength.ps1" -Mode local && dotnet eng/build.cs
  ```
- **A test run builds first and saves its console output to the ticket's `artifacts/tests/`.** `ci.cs` never builds, and it runs whatever was built last:
  ```powershell
  pwsh -NoProfile -File "$HOME/.claude/scripts/Test-LineLength.ps1" -Mode local && dotnet eng/build.cs && dotnet eng/ci.cs --suite=<suite> --filter="<query>" > "$HOME/.claude/tickets/<TicketFolder>/artifacts/tests/<name>.txt" 2>&1
  ```
- **Parallel runs go in one PowerShell command, behind one build.** `--target=DryRun` compiles `ci.cs` once, and `--no-build` stops each run from compiling it again. Here `--no-build` is about `ci.cs` itself, not the solution. Each run is a thread job, and the command fails when any run does:
  ```powershell
  pwsh -NoProfile -File "$HOME/.claude/scripts/Test-LineLength.ps1" -Mode local && dotnet eng/build.cs && dotnet eng/ci.cs --target=DryRun
  if ($LASTEXITCODE -ne 0) { exit 1 }
  $runs = @(
      Start-ThreadJob { Set-Location $using:PWD; dotnet eng/ci.cs --no-build --suite=<suite> --filter="<query>" > "$HOME/.claude/tickets/<TicketFolder>/artifacts/tests/<name 1>.txt" 2>&1; $LASTEXITCODE }
      Start-ThreadJob { Set-Location $using:PWD; dotnet eng/ci.cs --no-build --suite=<suite> --filter="<query>" > "$HOME/.claude/tickets/<TicketFolder>/artifacts/tests/<name 2>.txt" 2>&1; $LASTEXITCODE }
  )
  if ($runs | Receive-Job -Wait -AutoRemoveJob | Where-Object { $_ -ne 0 }) { exit 1 }
  ```
- **An environment variable a run needs is set with `$env:` before the build,** as in `$env:UPDATE_TEST_EXPECTED_RESULTS = 'true'`. The thread jobs share it.
- **Some tests need more in the command.** The skill that runs them has it: `/eli--prebind-validation`, `/eli--byperil-audit-diagnostic`, `/eli--quote-def-override-audit` and `/eli--run-ui-acceptance-tests-local`.

### What each check is for

The hook blocks a command that would cause one of these problems. When it blocks one, write the command in the form above. When that form can't do what the work needs, stop and tell Eli (`tool-access.md` § "A blocked action is never worked around"). Never put a build or test command in a script or a variable: the hook can't see it there, and neither can the repo's stop hook.

| Blocked | What goes wrong without the check |
|---|---|
| `dotnet test` | It writes no report unless told to, so a failure has to be rerun to see why. `ci.cs` always writes one. |
| `dotnet build` | It skips the line-length check. |
| A build not joined to the line-length check with `&&` | A line over 120 characters gets built and committed. |
| A test run not joined to a build with `&&` | `ci.cs` runs the last build, so the tests can pass without running the change. |
| A test run not saved to `artifacts/tests/` | What it printed is gone, and the test has to be rerun to see it. |
| Parallel runs without the `DryRun`, or a run without `--no-build` | They lock each other out of `ci.cs`'s compiled files, and one dies before it runs a test. |
| Prebind without all three projects | The missing project's failures go unnoticed. |
| Prebind without `UPDATE_TEST_EXPECTED_RESULTS=true` | A changed expected-results file fails the test instead of being rewritten for review. |
| The audit diagnostic without valid quote IDs | It audits nothing. |
| The audit diagnostic without `GITHUB_ACTIONS=true` | It fails on a read-only database. |
| The override audit without `QUOTE_DEF_OVERRIDE_AUDIT=true` | The test skips itself. |
| UI tests without a `--filter` | The full suite takes hours. |
| UI tests that don't stop the site | The site locks the next build. |

### Suites and filters

- The header of `eng/ci.cs` lists the local suites. The full unit suite is `--suite=Unit`.
- A project with no suite of its own runs through `Unit` or `Integration`, narrowed by a namespace filter: `--suite=Integration --filter="/*/Swyfft.Console.IntegrationTests*"`.
- `--filter` takes one xUnit query, `/assembly/namespace/class/method/[trait]`. `*` matches only at the start or end of a segment, and trailing segments can be left out:
  - A class: `--filter="/*/*/*QuoteFeesFactoryUnitTests"`
  - A method: `--filter="/*/*/*/*CompetitiveFactor_ShouldBeExpected"`
  - A namespace and a trait: `--filter="/*/*FL.EAndS/[TestGroup=ByPerilTests]"`
- An `Excel.Integration` run's filter names `TestGroup=ByPerilTests` (Homeowner) or `TestGroup=Commercial`. Unfiltered is 900+ tests (45 min).

### Why a test failed

The report is the `.junit` file in the repo's `TestResults/`, and the console output names it. It holds every test's logs, passing tests included, and each failure's message and stack trace. Read it to see why a test failed. Never rerun a test to find out why it failed.

### ByPeril Excel validation: never split the whole suite into per-state runs

A change touching a few states runs those states' suites in parallel, one `dotnet eng/ci.cs` run per state. When those states make up all or nearly all of the suite (compare with `-list classes`), run the suite once with `--filter="/[TestGroup=ByPerilTests]"`.

### Listing tests

`dotnet run --project <P> --no-build -- -list <level> -filter "<query>"` lists a project's tests without running any: no DB, no seeding, no captured results. The query is the one `ci.cs --filter` takes. Use it to see what a skill or trait covers, to check a filter before a real run, and to avoid listing in a plan a test a skill already runs (plan-mode § "Never list a test a verification skill already runs").

- Levels: `full` (complete discovery data), `tests` (display names), `methods` (class and method), `classes`, `traits`.
- The PreBind (residential) set: `-filter "/[TestGroup=PreBindResidentialValidationTests]"` on each of `Swyfft.Services.UnitTests`, `Swyfft.Services.IntegrationTests` and `Swyfft.Seeding.IntegrationTests`.
- Leave out `--no-build` when the project has changed since its last build, and run it in the background.

## Validation surface is per product line: don't default to the HO suite

| Product line | Validation surface |
|---|---|
| Homeowner / residential | `/eli--prebind-validation`: captured asserts, config-ordering, quote-def index guards |
| Commercial | premium-parity tests `CommercialEAndSValidationTests{Carrier}{State}` and `CommercialAdmittedValidationTests{Carrier}{State}` in `Swyfft.Services.Excel.IntegrationTests` (`TestGroup=Commercial`); commercial captured asserts via `SeedingCoreBruteForceTest`'s `EFCommercialQuoteDefinition` case (`Swyfft.Seeding.IntegrationTests`, `CapturedAssertTests`) and every `Export…_ShouldBeConsistent` test on `CommercialAllRisksTests` (`Swyfft.Console.UnitTests`, `CapturedAssertTests`) |

`/eli--prebind-validation` runs `TestGroup=PreBindResidentialValidationTests`, tests curated for most non-Commercial changes. Many of them also cover Commercial: `DefaultElementGeneratorTests.GetDefaultElementsForState` (`Swyfft.Services.UnitTests`) takes the newest config in every product line, carrier, state and rating type group across Flood, Homeowner, Commercial, HoDbb and CoDbb. List a suite and read what it covers before ruling it in or out for a product line.
