# Excel Rater (ByPeril) — Shared Conventions

## What this file covers

- **Shared by the Homeowner (`ho-excel-rater-plans.md`) and Commercial (`co-excel-rater-plans.md`) playbooks.** Both products run one Excel test infrastructure, so anything about it belongs here.

## Rater edits — when warranted, and the SharePoint flow (MANDATORY)

- **When a rater edit is warranted, and how a C#-vs-rater discrepancy is reconciled, live in `Swyfft.Services/Premium/AGENTS.md` § "The rater is the acceptance criteria".** Read it before proposing either. The call is never the agent's: present the discrepancy, the config's live status and both options, and Eli decides. Never reach for a rater edit as the easy way out.

- **The actuaries' SharePoint copy is the source of truth, not the repo `Data\` copy.** An edit made only in the repo is lost at their next delivery.

- **An edit also goes into the actuaries' undelivered raters for the same product and state.** The rater's SharePoint folder can hold raters the actuaries are still working on and haven't delivered, with `WIP` in the name. Once the edits to the delivered rater pass verification, and before the upload (flow step 5), make the same edits in each undelivered rater. They have no baseline, so dump each with `DumpRater` to find the cells, and Eli approves their edit list before Excel opens.

- **A rater edit moves the rater toward its own live C#, never toward another rater.** Raters have always computed some things in different ways, and a difference between two raters is never a defect on its own. An edit changes only the cells the defect needs. A cell the validation tests already prove matches its own C# stays as it is, even where another rater computes it in a different way.

### Where the raters live

Site `swyfft-developmentsite`, library `Shared Documents`:

| Product line | Folder |
|---|---|
| Homeowner | `https://swyfft2.sharepoint.com/sites/swyfft-developmentsite/Shared%20Documents/By-Peril/<STATE>` |
| Commercial EandS | `https://swyfft2.sharepoint.com/sites/swyfft-developmentsite/Shared%20Documents/E%26S/<STATE>` |

- **Every delivery is posted as a link in `#dev-analytics-rater-handoff` (`C06V258BWHJ`).** Look there for a file these folders don't cover.

### Find the file yourself

- **The Microsoft 365 connector reaches the library, drive id `b!tBNV3k6K8kCdPLPGZkBK1vEWJmsPHglMlxi9NMlA4v4eCrl5UDM3TZFSpD58-3xY`.** `read_resource` lists a folder by its path from the library root, without `Shared Documents`:

- **Homeowner:** `file:///<driveId>/By-Peril/<STATE>`
- **Commercial EandS:** `file:///<driveId>/E&S/<STATE>`

- **The listing gives each file's name, size and `file:///` URI.** `sharepoint_search` gives a `webUrl` but not who modified the file; the delivering actuary comes from the channel post. Never ask Eli where a rater is.

- **The agent downloads and uploads a rater itself.** To download, open the file's direct path with `Start-Process`. Eli's default browser, signed in to SharePoint, saves it to `~/Downloads`. To upload, follow flow step 5.

### Who to tag in the channel

- **Blake Smith** (`U019J5G7UTF`), the actuaries' leader, on every rater change.
- **The actuary who delivered the rater in hand,** found from the delivery post carrying its SharePoint link. Alex Terragnoli (`U03JA79NY8L`) posts many. The rater's `version_history` `Analyst` column cross-checks.
- **Ehren** (`U1F5C7Q3W`), the pre-bind manager, tagged or cc'd on every message.

- **Name the product line in the first sentence of every message and reply in that channel.** The same state and carrier exist in both products (`HO_ES_QBE_NY_Rater.xlsm`, `CO_ES_QBE_NY_Rater.xlsm`). Say Homeowner or Commercial, name the rater file, and repeat the product line wherever a state, carrier or config is named.

### Who makes the edit

- **When what the rater should say is known (a clear mistake with obvious intent, or rounding moved to match the live C#, § "Rounding changes"), we make it through the flow below.** When it needs an actuarial decision, hand it to the actuaries in the channel (§ "What a message to the channel is for").

The flow:

1. **Start from the newest copy already on disk.** List the rater's SharePoint folder with `read_resource` (§ "Find the file yourself") and compare its newest delivered file with the rater in `Data/`.
   - **Same size:** copy the `Data/` file into the ticket's `artifacts/`, named as the SharePoint file, and edit that copy. Don't download it.
   - **Different size:** SharePoint changed after the rater was placed. Download it (step 2), place it in `Data/`, and read its baseline diff before editing.
   - **Not in `Data/` (a new state, carrier or product):** download it (step 2).
2. **Download it yourself.**
   - **Open the file's direct path with `Start-Process`, so the browser downloads it:** `https://swyfft2.sharepoint.com/sites/swyfft-developmentsite/Shared%20Documents/<folder path>/<file name>`. Never open a sharing link (`/:x:/r/…?…&web=1`), such as one in a Slack delivery post: it opens the file in Excel for the web instead.
   - **Take it from `~/Downloads` right after,** and confirm its size matches the listing. Never ask Eli to download it, or whether it has downloaded. A repeat download is saved as `name (1).xlsm`.
3. **Edit in desktop Excel through COM** (`New-Object -ComObject Excel.Application`). No other library writes a rater.
   - **Eli approves the edit list before Excel opens:** every cell and its new content, every structural change (named range, sheet, tab name), and the `version_history` row word for word (date, analyst, text). Write only what was approved.
   - **Fill every changed cell orange (`#FFC000`) and turn every touched sheet's tab orange.** Add the `version_history` row, highlighted the same way.
   - **One `version_history` row per rater per ticket.** A later edit rewrites that row to cover every edit, with the latest edit's date.
   - **The `version_history` row is written for the actuaries, the way they write theirs.** One or two plain sentences on what changed in how the rater rates, led by the ticket number (`SW-XXXXX: ...`). No bare cell references or raw formulas: the edit list and the baseline diff carry those. Referring to a named range by its name is fine.
   - **The edit list opens with a TLDR in rating terms, not cell addresses:** what the rater did before, what it does as delivered, what we propose, and how the change is versioned. Each changed cell then shows its current content beside its proposed content.
   - **When a `Rating_Algorithm` row reads its factor from a tab, a change to that factor goes in the tab.** `Rating_Algorithm` applies factors, and the tabs hold them. Don't add a condition in `Rating_Algorithm` that overrides what the tab gives for some versions or inputs. Change or add the tab's rows for those cases instead.
   - **A formula an actuary may edit by hand stays short.** Split a long one, such as one wrapping two versions' formulas, across helper cells.
   - **A helper goes where there's real room for it and where it makes sense for what it holds.** An empty cell isn't free when the area is reserved for the rater's structure, such as the empty columns beside the `Rating_Algorithm` waterfall. Never insert or move cells to make room, so the baseline diff stays the planned edits only.
   - **Label each helper in the cell immediately to its left, fit that column to the label, and outline the pair.**
   - **The label says exactly what the helper holds, in the rater's words.** It never reads as a different factor, row or table of the rater than the one the value comes from.
   - **Adding a row to a lookup table.** Excel expands a referencing formula's range only when the insert lands strictly inside it: with `$6:$9`, inserting at 7, 8 or 9 gives `$6:$10`, while inserting at 6 or 10 leaves the new row outside the lookup, where it silently never matches. Insert cells shifted down, scoped to the table's own columns (name the range, e.g. `A7:L7`), never a whole row: rater sheets park second tables beside the first, so check the baseline for one. For an interior position, insert there and paste the one row. For a first or last position, insert one row in from that edge and paste two rows, the new value and the one it displaced. In the baseline diff, a referencing formula still carrying the old range means the insert was at an edge.
4. **Verify before anything else runs.** Place the edited file in the repo `Data` folder. The delivered filename never matches the repo path (`Data/` paths carry a carrier and no date), and a carrier in the delivered name doesn't scope the delivery. The hashes under `Data/` decide which carrier files are one rater, and so which files the delivery covers:

   ```powershell
   Get-ChildItem Data -Recurse -Filter *.xlsm |
     ForEach-Object { [pscustomobject]@{ Hash=(Get-FileHash $_.FullName -Algorithm SHA256).Hash; Path=$_.FullName } } |
     Group-Object Hash | Where-Object Count -gt 1
   ```

   Never remark on the name mismatch. Run `RaterFileContents_ShouldMatchCaptured` alone, by method, on one leaf per distinct rater file. The baseline diff must be the planned edits and the `version_history` row, nothing else. The diff doesn't see formatting, so read the highlights back through Excel. Any mismatch: HARD STOP.
5. **Upload after the PR is up, as its own step.** Once the PR carrying the edited rater exists, ask Eli to approve the upload. Then:
   - **Stage the edited copy.** `~/Documents/RaterUploads/<ticket-folder>/` is the staging folder, a designed exception to `plan-mode.md` § "Ticket folder, plan, & artifacts". Through the PowerShell tool:
     ```powershell
     $edits = "$HOME\.claude\tickets\<ticket-folder>\artifacts\rater-edits"
     $stage = "$HOME\Documents\RaterUploads\<ticket-folder>"
     New-Item -ItemType Directory -Force $stage | Out-Null
     Copy-Item "$edits\<rater file>" $stage -Force
     $f = Get-Item "$stage\<rater file>"
     "{0} | {1} | {2} | {3}" -f ($f.FullName -replace '\\','/'), $f.Length, (Get-FileHash $f.FullName -Algorithm SHA256).Hash.ToLower(), ((Get-FileHash $f.FullName).Hash -eq (Get-FileHash "$edits\<rater file>").Hash)
     ```
     The line prints the path, size and hash to upload, and `True` when the staged copy matches the edited copy.
   - **Find the item id.** `read_resource` on `file:///<driveId>/<folder path>`, the size-check listing, gives the rater's item id.
   - **Overwrite the SharePoint file.** Call `sharepoint_update_file` with `driveId`, `itemId`, `contentBase64` set to `sha256:<hash>:<path>`, and `expectedBytes` set to the size.
   - **Confirm it landed.** Call `read_resource` on the same folder, and check that the rater's size equals the staged copy's. Reading the uploaded rater through the connector to confirm it landed is allowed. The HARD RULE covers reading a rater for rating work.

   Nothing else happens in this step.
6. **Tell the actuaries, last.** Draft the channel message after step 5 confirms the upload. The message goes out only after that PR exists, links it, and covers every rater edit in one message. Nothing follows it.

### Rater-edit pitfalls (MANDATORY)

- **Every surprise in a rater edit becomes a rule here.** When any part of the flow above does something unexpected, add it below before continuing, unless an entry already covers it.
- **Each entry states the durable rule, never the mistake.** Write what is true and what to do ("Address every cell through `Range`"). Never narrate what went wrong ("I wrote cells through `Cells.Item` and it threw"), and never name an entry after the error just seen.

Recorded:

- **Address every cell through `Range("B42")`.** In PowerShell 7 COM, assigning text to `.Value2` through `Cells.Item(row, column)` throws `Unable to cast object of type 'System.String' to type 'System.Int32'`.
- **Write every cell through `.Formula` with a string, and a date as its serial number.** In PowerShell 7 COM, `.Value2` writes on a rater workbook can throw `InvalidCastException` when the value's type differs from an earlier write's: "Unable to cast object of type 'System.Double' to type 'System.String'" for a date serial written after text, and the reverse for text after a date serial. `Range("A17").Formula = "46365"` stores the number, and the row's date format shows it as a date.
- **A size change alone isn't a functional change.** For example, saving with a different active cell changes the size. When step 5's listing shows a different size than step 1's, download the SharePoint copy, dump it and the copy the edit started from with `DumpRater` and `ReadNamedRanges`, and diff the dumps. An empty diff: upload. Any other diff: HARD STOP, and show Eli the diff.
## What a message to the channel is for

- **The actuaries build their next delivery from their SharePoint copy.** A message keeps their picture of their rater accurate and gives Blake and Ehren what they need to judge rate impact and versioning.
- **The actuaries own the rating algorithm.** Tell them what changed in how it behaves, and why, in rating terms. Sheet and cell addresses are locators, not the substance.
- **Write "the rater" or "our raters",** never "your rater" or "your formulas".
- **Lead with what required the change:** the ticket's requirement, quoted, or the defect or live C# the rater had to match. Present the edit as following from it ("To meet the SW-XXXXX requirement, the rater now …"), never as Eli's own action ("I changed …").
- **Every message carries** the product line and the rater file, linked to its SharePoint copy, and the ticket link.
- **A message about an edit we made says where the edit is, as it happened.** Flow step 5 overwrites the rater's SharePoint file in place, so the message says so ("The SharePoint copy linked above now has this edit."). It says the rater was uploaded as a new version only when the edit went into a new file with a new date in its name, and it links that file.
- **One numbered item per fix or ask, with the labeled sub-bullets its kind lists below, in that order.**

### We moved the rater to match live C#

For a rater that disagrees with its live C#, where the C# charges what it should, such as a bug an improved test or an audit doc failure exposed. Each item's sub-bullets:
- **Rater:** what the rater did, in rating terms. Never present it as a defect in their formula.
- **C#:** what the live C# charges instead.
- **Fix:** what the rater does now, matching the live C#, precisely enough to find.
- **Premium impact:** none, because the C# charges, and it did not change.

#### Rounding only

- **Rounding consistency is between a rater and its own live C#, never between raters, which have always rounded differently.** The fix only ever moves the rater. Moving the C# would re-rate in-force quotes and policies, which needs versioning. Every rounding message states, on its own:
  - **where the rater rounds this value and where the C# rounds it,** with the step and precision on each side
  - **that the rater now rounds it the way its own C# does,** which is the whole reason for the edit
  - **that other raters rounding it differently is expected and stays**
- **Never call the old rounding an error in their formula, and never suggest uniform rounding across raters.**

### We fixed the rater as delivered

For a newly delivered rater with a problem. These fixes are not optional, and each item argues why. Each item's sub-bullets:
- **As delivered:** what the delivered rater did, in rating terms. Only the behavior.
- **Why it had to change:** what that behavior would have done, and the rule it breaks: whose existing premium would have moved, and how, which a rater can never do (`Swyfft.Services/Premium/AGENTS.md` § "No re-rating live business"), or what it couldn't rate. In the past counterfactual (`comments-docs-and-external-writing.md` § "The tense map").
- **Fix:** what the rater does now, precisely enough to find. For a rater that would have moved existing premiums, this includes that existing quotes and policies rate exactly as before the delivery.

### We hand them a decision, instead of making the edit ourselves

When we do this: § "Who makes the edit". Each item's sub-bullets:
- **Problem:** what the rater does and why it needs their call, in rating terms.
- **Ask:** what we're asking, precisely enough to find.
- **Premium impact:** the premium impact of the change being asked, with the reason.

## MANDATORY plan header — the rater-parsing HARD RULE (physically insert into EVERY rater plan)

- **Every Excel rater plan reproduces the block below verbatim at the very top of the plan file, right after the title/type line and above the preamble.** A plan without it is incomplete. Re-insert it if a revision drops it.

> ### HARD RULE — never parse a rater `.xlsm` yourself
> To read anything out of a rater workbook — Versions-sheet values, named ranges, input options,
> factor tables, fees — there are exactly TWO sanctioned sources:
> 1. **The pre-dumped baselines** under `Swyfft.Services.Excel.IntegrationTests/ExpectedResults/`,
>    which cover Homeowner and Commercial leaves alike.
> 2. **A rater with no baseline yet** (a brand-new file): the `DumpRater` / `ReadExcel`
>    console task (`WorkbookJsonDump.cs`).
>
> **NEVER open the `.xlsm` yourself** — not with a Python/zip/XML parser, not by unzipping the OOXML
> and reading `sheetN.xml` / `sharedStrings.xml`, not with any ad-hoc script. Hand-rolled Excel
> parsing is banned: it silently mishandles shared strings, cached-vs-formula values, and
> defined-name scoping, and it reinvents tooling the repo already owns. When the sanctioned tool is
> heavyweight (DumpRater needs a console build/run), that cost is the price of correctness — pay it.
> "It was faster to parse it myself" is never a justification.
>
> Desktop Excel through COM is how an approved edit is applied (§ "Rater edits"), and how its
> highlights are read back. It is never a way to read rater values.

## Running the Excel dump tasks — pointer

- **The tasks live in `Swyfft.Console/Tasks/Excel/` and use NPOI:** `DumpRaterTask.cs` (sheets to JSON, every sheet by default, `-sheet` narrows to one, formula cells emit only formula text unless `-IncludeFormulaValues:true`), `ReadExcelTask.cs` and `ReadNamedRangesTask.cs`. Each file's `/// Usage:` header carries its exact `-t:...` invocation; read it. Build once (`testing-execution.md` § "Building and running tests") and run `Swyfft.Console/bin/<Debug|Release>/net10.0/Swyfft.Console.exe`.
- **Comparing two rater files is a `DumpRater` job.** Dump both and diff the dumps. The validation tests and their baselines are for implementing a rater, not for comparing two files.

## A rater plan's AC

- **The rater is the acceptance criteria (`Swyfft.Services/Premium/AGENTS.md` § "The rater is the acceptance criteria").** Every rater plan's AC includes these, whatever the ticket says, followed by the ticket's own AC (extracted per `reading-tickets.md`, go-live dates included):

- **The C# rates every new or changed config exactly as the rater does.**
- **Every existing config rates exactly as before** (`Swyfft.Services/Premium/AGENTS.md` § "No re-rating live business").
- **The rater seeds correctly.**
- **Every Excel rater validation test passes on every affected leaf.**

## The diff is the requirement

- **`rater-update.md` governs.** The diff is the `ExpectedResults/` baseline diff, regenerated as soon as the raters are placed, with no seeder change or reseed. The `version_history` sheet is the actuaries' intent: a missing row doesn't mean nothing changed, and a row doesn't prove a change is functional.

## Implement the seeder first

- **Implementation starts after discovery, never before the diff.** Within it the order is seeder, then a green full reseed, then premium, rater service, elements and validation. The seeder is the first layer that reads the actual sheets, so layout and opt-in breakage surface there.
- **Plan for one seed.** Everything the seed reads goes in before it: seeder changes, new configs, their `QuoteDefinitions.txt` rows and their NONPROD overrides. Reseed again only when later work changes something seeded.
- **Planning checks every seeded sheet the diff touches against the seeder that reads it.** A table that moved needs a seeder change. A table that became formulas stops being seeded, and the premium generator computes those values instead.

## Deprecated and run-off carriers are out of scope (MANDATORY step)

- **A deprecated carrier (`swyfft-domain.md` § "Swyfft/Insurance Terminology") is out of scope unless the ticket names it.** In Homeowner that is ClearBlue, ClearBlue Specialty (CBS) and Topa. In Commercial that is Topa, ClearBlue Specialty and Dorchester. Their tests (same scenarios, same assertions), premium (same factors, same result) and seeders (same rows read and written) stay exactly as before, and their configs are never a test subject. Structure around them may change: a shared class can be refactored, or gain members only in-scope classes call. When an in-scope change would alter what a deprecated carrier runs, refactor so it doesn't reach them, such as a new subclass for the in-scope carriers. That refactor is part of the ticket.
- **Each deprecated carrier is deprecated by the code or data that closes it, and that can change, so check it before relying on the lists above.**
  - **Homeowner ClearBlue and ClearBlue Specialty:** `CloseClearBlueRule` hard-declines every create, renewal and purchase on their rating methods outside Local.
  - **Homeowner Topa:** `CloseTopaRule` hard-declines every create while `IsTopaClosedForNewBusiness` is true, and `appsettings.Production.json` sets it to true.
  - **Commercial Topa and ClearBlue Specialty:** `BusinessDiscontinuedNoQuoteHardDeclineRule` hard-declines every create once the carrier's date in `DiscontinuedCommercialCarriers` has passed, and `appsettings.Production.json` dates ClearBlue Specialty 7/29/2023 and Topa 10/19/2024.
  - **Commercial Dorchester:** its only config, `MS.DOR.ByPeril.EAndS.V1`, is parked at 1/1/3000 in `Data/Commercial/QuoteDefinitions.txt`, and production's `AllowedStatesCommercialEAndS` leaves out MS.
- **Code that keeps a deprecated carrier's behavior goes in the deprecated carrier's own leaf class, and needn't be DRY.** `swyfft-domain.md` § "Swyfft/Insurance Terminology" defines a deprecated carrier. Each deprecated carrier's leaf class declares its own override, even when another deprecated carrier's leaf class declares the same override. A base class that a deprecated carrier's leaf class shares with the leaf classes of carriers that still write new business never changes to keep a deprecated carrier's behavior.

Every rater plan:

- **names the deprecated and run-off carriers in its states** before the plan's C# change list
- **at the code-complete HARD STOP,** names each class in the diff a deprecated carrier runs and shows its tests, premium and seeding are unchanged
- **at the tests-complete HARD STOP,** confirms their validation tests pass with zero baseline diff

## Plan shape — the same five steps for both products

- **Steps 1 to 4 are discovery, done before any plan exists.** Step 5 is the plan, written from the diff.

1. **Branch.**
2. **Place the rater(s).** Find each on SharePoint (§ "Find the file yourself") and download it (§ "Rater edits — when warranted, and the SharePoint flow" step 2). Take it from `~/Downloads`, overwrite the canonical rater under `Data/`, propagate it byte-identical to every in-scope carrier file, and hash-verify.
3. **Scoping checkpoint.** Run the three tests below in parallel, in one background command. None of them rates a premium.

   - **`RaterFileContents_ShouldMatchCaptured`** regenerates the baselines. The `ExpectedResults/` diff is what the delivery changed.
   - **`VersionsSheet_AllVersionCellsShouldBeWrittenByCSharp`** reports each rater `Versions` default the newest config doesn't have yet (`EXCEL: V3 | LOOKUP: V2`). The baselines can't show these.
   - **`InputSheet_AllInputCellsShouldBeWrittenByCSharp`** reports each `Input` cell C# doesn't write.

   ```bash
   export UPDATE_TEST_EXPECTED_RESULTS=true
   pwsh -NoProfile -File "$HOME/.claude/scripts/Test-LineLength.ps1" -Mode local && dotnet eng/build.cs && dotnet eng/ci.cs --target=DryRun || exit 1
   dotnet eng/ci.cs --no-build --suite=Excel.Integration --filter="/*/*/*/*RaterFileContents_ShouldMatchCaptured/[<trait>]" > "$HOME/.claude/tickets/<TicketFolder>/artifacts/tests/rater-file-contents.txt" 2>&1 &
   dotnet eng/ci.cs --no-build --suite=Excel.Integration --filter="/*/*/*/*VersionsSheet_AllVersionCellsShouldBeWrittenByCSharp/[<trait>]" > "$HOME/.claude/tickets/<TicketFolder>/artifacts/tests/versions-sheet.txt" 2>&1 &
   dotnet eng/ci.cs --no-build --suite=Excel.Integration --filter="/*/*/*/*InputSheet_AllInputCellsShouldBeWrittenByCSharp/[<trait>]" > "$HOME/.claude/tickets/<TicketFolder>/artifacts/tests/input-sheet.txt" 2>&1 &
   for run in $(jobs -p); do wait "$run" || failed=1; done; exit ${failed:-0}
   ```

   `<trait>` is `TestGroup=ByPerilTests` for Homeowner and `TestGroup=Commercial` for Commercial. Every touched sheet in the diff, and every failure from the two sentinel checks, gets a verdict.
4. **Versioning check.** Run § "The versioning check" on the scoping diff and record every sheet's verdict for the message that ends discovery. The plan waits until every sheet is versioned or inert.
5. **Implement** what the diff dictates (§ "Implement the seeder first"). **Verify**: run the full validation suite, review the regenerated diff, and confirm C# premium equals Excel premium across every index of every affected leaf, plus the extra suites each playbook lists.

- **Nothing between the versioning check and Implement does the build's or the validation run's job.** Neither the plan nor its audit verifies by hand sheet layouts, seeder offsets, element or constraint-code names, the details of a formula the C# replicates, repository queries, or test-class sweep settings. The build and the step 5 validation run check them.
- **The versioning check on the baseline diff is the only proof that existing configs don't move.** The validation run proves only that existing configs still rate as the rater does. A rater plan adds no other check for it, such as a SQL comparison of seeded rows.

## Researching rater structure — read the pre-dumped baselines

- **Answer questions about a rater's current shape from `Swyfft.Services.Excel.IntegrationTests/ExpectedResults/{TestClass}/`, never from the `.xlsm`.** `_NamedRanges.txt` holds every named cell and its target, and the per-sheet dumps hold the rest. One grep across the `_NamedRanges.txt` files answers which raters have a given cell.

## The versioning check (MANDATORY on every delivered rater)

- **With every `Versions` cell holding the version an existing config's `ByPerilVersionLookup` writes, the delivered rater must compute exactly what the old rater computed, for every input an existing quote can hold.** The parity suite can't prove this: an unversioned change that C# mirrors still passes parity.

- **Record a verdict for every sheet the diff touches:** versioned, inert, or break.

- **A table's values.** Existing versions' rows keep their prior values, and new values sit only on a new version's rows, whether C# seeds the table, replicates its formula, or never reads it.
- **A table versioned for the first time.** The prior table survives unchanged as V1, and every formula reading the table selects on the new version key.
- **A formula.** A changed calculation branches on a version cell. A reference shifted around an inserted row is inert, and that shift happens only on formula sheets, never on data tabs.
- **The `Versions` sheet and `_NamedRanges.txt`.** Every newly versioned table has its own row and named range. Existing version cells keep their names, since C# writes each one by name through `TableNameToExcelCellVersionName`.
- **A new input option** is inert only if no existing quote can hold it.

- **A break goes to the plan's "Rater defect found during execution" section.**

## Validation runs sample configs — they never sweep every version

- **`ExcelRaterValidationTestBase.GetConfigsForGroup` runs at most five configs per state, carrier and rating-type group (the oldest, a midpoint and the three newest), plus anything a leaf names in `AlwaysIncludedConfigs`.** A change aimed at a mid-chain version names that config explicitly.

## The element sweep is sourced from the generators

- **`EachElementOption_ShouldBeExpected` sweeps each choice-bearing element's `DefaultChoices` from the config's own generators, unless the leaf excludes the element.** The knobs on the shared base:

- **the exclusion list**: elements the generators offer that no rater rates
- **`ElementTestValues`**: a fixed set replacing an element's dynamic values
- **`ElementCombinationTestValues`**: elements whose values only make sense together, walked as a mixed-radix group
- **`ElementTestValuesSkipVersions`**: values a given factor version cannot rate

- **An option the rater has no factor row for is a production defect, and catching it is the sweep's job.** Fix the element or get the rows into the rater; never narrow the sweep first. If neither fits the ticket, exclude it with a TODO naming the story that will. An existing narrowing may be suppressing exactly this.
- **Never make a failing validation test pass by narrowing what its sweep rates or by skipping it.**

## A validation test goes on the shared base, and skips where it doesn't apply

- **A test of behavior several leaves share goes on their common base class, never on one leaf.** Where the behavior doesn't apply, the test skips with `Assert.SkipUnless` or `Assert.SkipWhen`. Its skip condition calls the production code that decides whether the behavior applies, so a config added later gets the test automatically. Never copy the test into only the leaves it applies to today.
  - **Example:** `MinimumPremiumSheet_SarHurricaneDeductibleCellsShouldBeWrittenByCSharp` sits on `HomeownerByPerilValidationTestBase`, the base of every Homeowner ByPeril rater test. It skips when `QuoteConstants.IsDedScaledMinPremConfig` is false for the group's newest config. That is the production check for whether a config rates the deductible-scaled minimum premium.
- **A test of behavior that belongs to one leaf alone stays on that leaf.** When no other state, carrier or config has the behavior, a base test that every other leaf skips adds nothing but skips.

## Rater logic that singles out counties must be swept

- **When the diff shows the rater treating a small set of counties, or groups of counties, differently from the rest of the state, the sweep rates at least one county from each group.** The plan adds any county the sweep doesn't already rate. Data with a row for every county or zip singles none out and is out of scope.

## The sentinel checks prove every cell is written

- **`InputSheet_AllInputCellsShouldBeWrittenByCSharp` fails on any labeled Input cell C# never writes.** `VersionsSheet_AllVersionCellsShouldBeWrittenByCSharp` fails on an unwritten non-V1 version cell and on an Excel default that disagrees with the config's lookup. Neither proves a cell is ever varied.

## Diagnosing a validation failure

- **A validation failure is diagnosed from what the run already produced, in this order:**
  1. **The run's `.junit`.**
     - **Where:** the repo's `TestResults/`. The console output names the file.
     - **Contains:**
       - **Every test's logs,** passing tests included.
       - **Each failure's message and stack trace.**
       - **The count of failed iterations,** for a sweep.
       - **The row that diverged,** with the rater's and the C#'s values.
       - **Each iteration's `EACH_ELEMENT_OPTION_ADDRESS` line:** its address.
       - **Each iteration's `EACH_ELEMENT_OPTION_INPUTS` line:** its sweep inputs and element values.
       - **Each iteration's `EACH_ELEMENT_OPTION_REPICKS` line:** the element choices it re-picked.
       - **The path of each failure workbook.**
  2. **The saved failure workbook.**
     - **Where:** `%TEMP%\Swyfft\CommercialValidationTests\` or `%TEMP%\Swyfft\ByPerilValidationTests\`, at the path the `.junit` names. Read it with `DumpRater`, adding `-IncludeFormulaValues:true` for the computed values and `-sheet:` to read one sheet.
     - **Contains:**
       - **The `Input` and `Versions` sheets** as the C# wrote them.
       - **Every `Rating_Algorithm` row's formula and value** per peril.
       - **A `Comments` sheet with the C# quote lines,** written when the premium comparison fails: each waterfall row's factor and cumulative rate per peril, and each line's comment.
     - **An iteration that fails before the comparison,** such as on a setup assert, gets no `Comments` sheet. Its workbook holds an earlier iteration's values, since one workbook serves every iteration of a config.
  3. **The C# code behind the row that diverged.**
     - **Where:**
       - **The premium generator:** `Swyfft.Services/Premium/Generators/`.
       - **A Commercial quote actor:** `Swyfft.Services/QuoteActors/Commercial/`.
       - **The Excel rater service:** `Swyfft.Services.Excel/RaterServices/`.
     - **Contains:** how the C# computed the row the `.junit` names, to read against the rater formula from the workbook.
- **The local databases are a last resort.**
  - **The quote's stored quote lines:** `EFQuoteLines.QuoteLinesJson` in the local Core database, found through the iteration's address key from its `EACH_ELEMENT_OPTION_ADDRESS` line.
  - **The seeded factor rows:** the `EFByPeril*` tables in the local Rating database.
  - **They are read only when the `.junit` and the failure workbook can't explain the failure.** A failure those can't explain means the test didn't save what diagnosis needs, and the test gets fixed so it does.
- **Writing a new test to diagnose a failure is a last resort,** only for a question the sources above can't answer, and Eli hears why before it is written.

## Versioning is mandatory, even with no live policies

- **A rater change that moves premium or fees is gated so existing quotes and policies keep their values (`Swyfft.Services/Premium/AGENTS.md` § "No re-rating live business"), even where a carrier has no active book, since the ABQ re-rates historical policies.** A delivered rater with an unversioned premium-affecting factor, or real values on V1, is fixed at the rater before any C# is wired.

## The premium generator switches the way the rater does

- **The raters switch on the Versions-sheet cell.** A rater's `Rating_Algorithm` looks up each versioned factor by its Versions-sheet cell, which the C# writes from the config's `ByPerilVersionLookup` through `TableNameToExcelCellVersionName`. A `ByPerilVersionLookup` gate in the C# follows the same mechanism. Any other switch is a signal the rater never sees, which could lead the C# and the rater to drift apart.
  - **Example of what NOT to do: switching on an element.** Having the premium generator run the new calculation only when the quote carries a given element, such as an override only the new configs offer, means rewriting the switch when the next `ByPerilVersionLookup` version arrives with the same element.
- **Scope a `ByPerilVersionLookup` gate to its own raters.** E&S, Admitted and Commercial typically keep separate `ByPerilVersionLookup` hierarchies, so the same `SwyfftVersion` of a `ByPerilName` rarely means the same thing across them. `ByPerilVersionLookup` itself doesn't keep them apart: it maps each `ByPerilName` to a `SwyfftVersion` with no product line, rating type or carrier, and Homeowner and Commercial share the type.
- **Do the scoping in the premium generator class hierarchy.** The premium generator factories pick a premium generator class by state, rating type and carrier, so a branch in those raters' premium generators, or a `virtual` on the shared base that only they override, reaches only their configs. Configs in another hierarchy never reach a gate scoped this way, so they are no reason to avoid one.
- **Change the premium generators instead of working around them.** The premium generators are our own code, written in an object-oriented language. Never route rating through a workaround, such as the element switch above, to avoid touching the shared generator (`coding-standards.md` § "SOLID and DRY govern the design").
