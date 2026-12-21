---
name: eli--byperil-audit-diagnostic
description: Run the Excel audit diagnostic test against one or more quote IDs to reproduce production audit mismatches — Homeowner (HomeownerExcelQuoteAuditDiagnosticTests) by default, Commercial (CommercialExcelQuoteAuditDiagnosticTests) with the Commercial flag. Use when investigating ByPerilHomeownerExcelQuoteAuditService/CommercialExcelQuoteAuditService GenerateAuditDoc errors or verifying specific quote IDs against the Excel rater.
---

# ByPeril Audit Diagnostic

Runs `HomeownerExcelQuoteAuditDiagnosticTests.ValidateQuoteAudit` (Homeowner) or
`CommercialExcelQuoteAuditDiagnosticTests.ValidateQuoteAudit` (Commercial) against a list of quote GUIDs.
For each quote the test does a **three-way comparison** and prints per-factor diffs:

- **DB(bind)** — stored `AnnualPremium + AnnualFeesTotal`, what the customer was charged.
- **Excel(now)** — `FinalTotalPremium` from the current rater. `Excel ≠ DB` is the production
  audit failure — the diagnostic calls the audit service's own `ComparePremium`
  (`ByPerilHomeownerExcelQuoteAuditService` / `CommercialExcelQuoteAuditService`).
- **Recompute(now)** — current C# premium via an in-RAM clone reprice; supplementary.

For interpreting the output (which column moved, the Hurricane clone-artifact, etc.), see the
`eli--audit-doc-mismatch-investigation` skill.

## Arguments

Comma-, semicolon-, or whitespace-separated list of quote GUIDs.

If no quote IDs are provided, ask the user for them.

## Preflight & DB Setup

These quote GUIDs never exist locally, so a **localhost** connection is the *expected default*
state of appsettings — NOT a surprise to error on. The quotes can live in beta OR in prod-copy
depending on which environment the ticket's errors came from and how recently the quote was
created, so the environment is a real choice the user must make.

Read `Swyfft.Common/appsettings.json` and check the `SwyfftCore` connection string's
`Data Source`:

| Server | Action |
|---|---|
| `yde2xj08jm.database.windows.net,1433` (dev or beta catalog) | Already remote — confirm it's the env the user wants, then proceed |
| `swyfftsqleastus2.database.windows.net` (prod-copy, read-only) | Already remote — confirm, then proceed |
| `localhost` / anything local / anything else | Ask which env (below), then repoint |
| `swyfftsqleastus.database.windows.net` (no `2` — that's real prod) | **HARD STOP — refuse** |

### Ask which environment — reference the ticket's environment

Before repointing, **ask the user which environment to point at**, and frame the question with
the ticket's own environment context so the choice is informed:

- Pull the environment(s) from the ticket — for a LogMonitor ticket the body lists them (e.g.
  `Environments: Console.Beta, Console.Prod`); otherwise infer from the `Found in Environment` /
  custom fields.
- Present the env choice referencing that: e.g. *"This ticket's errors are from Console.Beta and
  Console.Prod. Which DB should I point at — beta, or prod-copy?"*
- Decision guidance to include: quotes from prod errors → **prod-copy**
  (`swyfftsqleastus2.database.windows.net`, read-only, `master` branch) by default — it's real
  prod data, which is exactly what prod-copy is for. **Beta** (`beta` branch) only when the
  ticket's errors are from the beta environment; note beta is a weekly Sunday snapshot (`~/.claude/step-rules/release-schedule.md` § "The weekly schedule"), so it
  only has records that predate the most recent refresh. See
  `~/.claude/rules/beta-prod-db.md` § "Data Availability".

### Repoint to the chosen environment

When the run needs the environment's deployment branch (table below), check it out first. Then
rewrite all four connection strings in `Swyfft.Common/appsettings.json` with this template, where
only `Data Source` and `Initial Catalog` change:

```jsonc
"SwyfftCore":           "Data Source=<SERVER>;Initial Catalog=<CORE_DB>;Encrypt=True;App=Swyfft.Web;Max Pool Size=20000;Connection Timeout=60;",
"SwyfftCoreSecondary":  "Data Source=<SERVER>;Initial Catalog=<CORE_DB>;Encrypt=True;App=Swyfft.Console;Connection Timeout=60;",
"SwyfftRating":         "Data Source=<SERVER>;Initial Catalog=<RATING_DB>;Encrypt=True;App=Swyfft.Web;Max Pool Size=20000;Connection Timeout=60;",
"SwyfftRatingSecondary":"Data Source=<SERVER>;Initial Catalog=<RATING_DB>;Encrypt=True;App=Swyfft.Console;Connection Timeout=60;",
```

| Env | Deployment branch | Server | Core / Rating catalogs |
|---|---|---|---|
| Beta | `beta` | `yde2xj08jm.database.windows.net,1433` | `SwyfftCoreBeta` / `SwyfftRatingBeta` |
| Prod-copy | `master` | `swyfftsqleastus2.database.windows.net` | `SwyfftCoreProd` / `SwyfftRatingProd` |
| Dev | `development` | `yde2xj08jm.database.windows.net,1433` | `SwyfftCoreDev` / `SwyfftRatingDev` |

A connection string with no `User ID` or `Password` takes its token from the registered
`IAzureAdAuthService` (`DbHelpers.CreateSqlConnection`). The audit diagnostic tests register
`SignedInDeveloperAzureAdAuthService` (`ExcelQuoteAuditDiagnosticTestBase`), which uses your
`az login` token. Other tests resolve the production `AzureAdAuthService`, which signs in with the
app registration's client secret and fails locally.

Prereqs for the connection to authenticate: **VPN connected** and **`az login` current**:
`az account get-access-token --resource https://database.windows.net/ --query expiresOn -o tsv`
(an error means `! az login`). If the run fails with a login/connection error, that's the
likely cause — surface it, don't silently retry.

A run that fails while loading the quote (before any diagnostic comparison) with a
schema-mismatch error — `IndexOutOfRangeException: <ColumnName>`, `SqlException: Invalid column
name` / `Invalid object name`, or any other schema-shaped failure — means the current branch's
migrations are out of sync with the environment's schema. Check out the environment's deployment
branch (table above), rebuild, and re-run.

If the chosen env turns out to be missing the quote (beta snapshot too old), tell the user and
offer to repoint to prod-copy and re-run.

## Run

After preflight passes, run this in the background:

```powershell
$env:GITHUB_ACTIONS = 'true'
$env:EXCEL_AUDIT_DIAGNOSTIC_TEST_QUOTE_IDS = '<id>,<id>'
pwsh -NoProfile -File "$HOME/.claude/scripts/Test-LineLength.ps1" -Mode local && dotnet eng/build.cs && dotnet eng/ci.cs --suite=Excel.Integration --filter="/*/*/HomeownerExcelQuoteAuditDiagnosticTests" > "$HOME/.claude/tickets/<TicketFolder>/artifacts/tests/audit-diagnostic.txt" 2>&1
```

For Commercial quotes the class is `CommercialExcelQuoteAuditDiagnosticTests`.

- The IDs are full GUIDs separated by commas. The hook blocks the run when one isn't, or when either variable is missing.
- `GITHUB_ACTIONS=true` skips the `GlobalPersistentCounter` write to `dbo.TestGlobalIds`, so a read-only DB works. The flag also changes `KeyVaultSecretsProvider` (skips local secrets) and `Log4NetConfigurator` (different logging config). If the test fails oddly with the flag set, suspect the flag first.

## After the Run

1. Read the output file.
2. Report:
   - Pass / fail counts
   - Per failure: quote ID, config (e.g., `TX.QBE.ByPeril.EAndS.V5`), the three totals
     (DB / Excel / Recompute), diff, tolerance, the diverging by-peril factor(s) the test
     names, and the saved `.xlsm` path (grep for `Excel file:` in the output — each failing
     run writes its workbook to
     `%TEMP%\1\Swyfft\<NNNNNN>\HO_<AD|ES>_<CARRIER>_<STATE>_Rater_<ts>_<guid>.xlsm`).
3. If there are failures, the test has already named the diverging factor — go to the
   `eli--audit-doc-mismatch-investigation` skill (Step 2 interpretation gotchas, Step 3 source trace).
   Don't hand-compare the `.xlsm` first; that's a Step 3 fallback, not the starting point.

## Cleanup

Don't commit connection string changes.
