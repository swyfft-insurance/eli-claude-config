---
name: eli--prebind-validation
description: Run the broad suite of tests Eli wants on most PRs (originally captured-assert-only, now expanded to cover tests relevant to the code Eli typically works on). Default verification step for tickets that touch elements, state configs, generators, constraint codes, quote definitions, or rating-adjacent code. Regenerates expected results when run.
---

# PreBind Validation Tests

## Step 1: Determine if seeding is needed

Some captured assert tests compare against DB state. If you changed data that's seeded into the database, seed first.

| What changed | Seed needed? | Script |
|---|---|---|
| QuoteDefinitions.txt, seeder overrides | Yes | `Seed-Database-Local.ps1` |
| ElementLoader files, constraint codes, element descriptions | Yes | `Seed-Elements-Local.ps1` |
| HomeownerStateConfig (new versions) + QuoteDefinitions | Yes | `Seed-Database-Local.ps1` |
| Visibility logic, runtime filtering, helper methods only | No | — |

If seeding is needed, use the `/eli--seed` skill first.

## Step 2: Run the tests

One background PowerShell command builds, then runs all 3 projects at once. The hook blocks it when a project is missing.

```powershell
$env:UPDATE_TEST_EXPECTED_RESULTS = 'true'
pwsh -NoProfile -File "$HOME/.claude/scripts/Test-LineLength.ps1" -Mode local && dotnet eng/build.cs && dotnet eng/ci.cs --target=DryRun
if ($LASTEXITCODE -ne 0) { exit 1 }
$runs = @(
    Start-ThreadJob { Set-Location $using:PWD; dotnet eng/ci.cs --no-build --suite=Services.Unit --filter="/[TestGroup=PreBindResidentialValidationTests]" > "$HOME/.claude/tickets/<TicketFolder>/artifacts/tests/prebind-services-unit.txt" 2>&1; $LASTEXITCODE }
    Start-ThreadJob { Set-Location $using:PWD; dotnet eng/ci.cs --no-build --suite=Services.Integration --filter="/[TestGroup=PreBindResidentialValidationTests]" > "$HOME/.claude/tickets/<TicketFolder>/artifacts/tests/prebind-services-integration.txt" 2>&1; $LASTEXITCODE }
    Start-ThreadJob { Set-Location $using:PWD; dotnet eng/ci.cs --no-build --suite=Integration --shard=false --filter="/*/Swyfft.Seeding.IntegrationTests*/[TestGroup=PreBindResidentialValidationTests]" > "$HOME/.claude/tickets/<TicketFolder>/artifacts/tests/prebind-seeding.txt" 2>&1; $LASTEXITCODE }
)
if ($runs | Receive-Job -Wait -AutoRemoveJob | Where-Object { $_ -ne 0 }) { exit 1 }
```

Other suites the plan runs join the same command, each as its own `Start-ThreadJob` line.

## Step 3: Review the diffs

After regeneration, check what changed in the expected result files:

```powershell
& "$HOME/.claude/scripts/Git-Diff.ps1" -Mode local -StatOnly # via-diff-skill
```

Then review the actual diffs to verify:
- Only your new data appears (new configs, new elements, etc.)
- No unexpected changes to existing entries
- No entries disappeared

Show the diff summary to the user for approval before proceeding.
