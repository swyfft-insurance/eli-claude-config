---
audited-by: [code-complete]
---

# Domain Reference: Swyfft Codebase

## Swyfft/Insurance Terminology

Every term below is reserved (`comments-docs-and-external-writing.md` § "Swyfft's lexicon is reserved").

- **Quote**: pre-bind price proposal. Has a rating config (e.g., `FL.BSIC.ByPeril.EAndS.V6`).
- **Policy**: post-bind contract, the result of binding a quote (separate EF entity from `EFQuote`).
- **Bind** (verb): converting a quote into a policy (`*Service.Bind(EFQuote quote) → PolicyNumber`, e.g. `NfipService.Bind`, `Hiscox*Service.Bind`, `VaveServiceBase.Bind`).
- **Bind** (noun): the binding event. Use it time-relatively ("at bind", "pre-bind", "post-bind") or for the operation's outcome ("the bind succeeded", "C# bind threw"), never as a name for the resulting policy or quote.
- **New business**: a quote or policy written for a first term, as against a renewal.
- **Product line**: Homeowner (HO), Commercial (CO), Flood, DBB.
- **Element**: an input on a quote that the agent answers. `EFQuoteElement` on the quote, `EFDefaultElement` for the config's set, named by `QuoteElementName`.
- **Config**: an `IStateConfig` implementer (§ "What identifies a config/IStateConfig"). A bare "config" means this. Any other kind (appsettings, a build configuration) is named as such.
- **Rating type**: E&S or Admitted (`RatingType`).
- **Calculation method**: ByPeril or Iso (`CalculationMethod`), a different axis from rating type.
- **Carrier**: the insurer the risk is written with (`CarrierCode`).
- **Deprecated carrier**: a carrier that writes no new business in a product line and state, whether it was discontinued, is in run-off or never launched. Discontinued, run-off and never-launched carriers are one category, and every rule about deprecated carriers covers all three.
- **Hard decline**, **soft decline**, **time-sensitive soft decline**, **referral**: the four decline types, collectively "declines", defined in `Swyfft.Services/RiskSelection/AGENTS.md` § "Decline Type Hierarchy".
- **ClosedSet**: a strongly-typed enum-like class under `Swyfft.Common/SetDefinitions/` (`StateCode`, `CarrierCode`, `ConstraintCode`), with usage rules in `Swyfft.Common/SetDefinitions/AGENTS.md`. Never the ordinary phrase "closed set" for an exhaustive list.
- **Release**: the Friday deploy of `beta` to production. Never the Tuesday beta merge, when `beta` is cut from `development`.
- **Inject into the rater via named range**: the Excel rater service putting a quote's value into a rater cell through that cell's named range, before the rater calculates (`ByPerilHomeownerExcelRaterServiceBase.WorkbookSetters`). Only the validation tests and the Excel audit inject into the rater via named range. Never "set", "fill", "pass", "plug in", "write" or a bare "inject".

Eli works pre-bind (quoting). The quote owns the rating config and the policy inherits it. `Swyfft.Services.PostBind` covers post-bind automation.

## HomeownerStateConfig
Declaration order is functional: `GetAllValuesWithSortOrder()` reads it by reflection, and `HoQuoteDefs_DeclarationOrder_ShouldMatchRenewalOnOrder` checks it against the `RenewalOn` order of `QuoteDefinitions.txt` and the seeder overrides. Add a new version at the end of its State/Carrier/RatingType group.

## What identifies a config/IStateConfig
State, carrier, calculation method and version identify a config. State, carrier and version alone are exact in practice: no Commercial configs collide, and the only Homeowner collision is ClearBlue under the deprecated Iso method, whose colliding versions were never live together.

## A live IStateConfig never changes
Before changing any property of an `IStateConfig`, its `ByPerilVersionLookup` included, read `Swyfft.Services/Common/StateConfigs/AGENTS.md` § "A live IStateConfig never changes".

## The Excel audit is validation code, run over production data
The Excel audit (`ByPerilHomeownerExcelQuoteAuditService`, `CommercialExcelQuoteAuditService`, and the Excel rater service they share with the Excel validation tests) is validation code, not production code. It re-rates purchased quotes from production data and never changes the premium on any quote or policy. "No re-rating live business" and "A live IStateConfig never changes" govern pricing code only. A fix to the audit's own code changes only what the audit workbook computes and whether it logs a mismatch, and is never described as a production change.

## The Excel audit checks premium, not fees
The Excel audit exists to catch a premium charged wrong. Fees come from the QuoteFees system, not the rater (`Swyfft.Services/QuoteFees/AGENTS.md` § "Fees in the rater").

Some context: the raters historically calculated their own fees, mostly static, with some occasional more complex tables and lookups. On the developer and C# Swyfft web app side, though, the raters are mainly the requirements doc for premiums. Fee logic is controlled in the C#, and the premium doesn't depend on the fees, apart from the Commercial E&S target premium, which subtracts the rater's own policy fee from the target.

Getting every rater to calculate its fees properly, or dropping the raters' Fees tab entirely, would be a sizeable amount of work that wouldn't really add value, especially given that getting the raters to agree with fee changes is just bookkeeping for the existing test and audit infrastructure. Additionally, many of the fee changes Eli is asked to make come straight from Product rather than the actuary team.

For those reasons, when a fee is added or its logic changes, Eli has been injecting what the C# calculated as the minimal change. The injected fees keep the Excel tests and audits in agreement, so they can focus on real premium mismatches between the rater and the C#.

## Generator and Lookup vs Config Versions
Config, element generator and `ByPerilVersionLookup` versions are independent numbering schemes in Homeowner and Commercial. A new element generator takes the next number after the newest generator for its state, carrier and rating type (in `HomeownerDefaultElementGeneratorFactory.cs` or `UnityHelper_CommercialDefaultElements.cs`), never the version of the config it serves. The config appears only in that factory mapping. A new `ByPerilVersionLookup` carrier class starts at V1 (`Swyfft.Services/Common/AGENTS.md`).

## Unexpected patterns
Flag an unexpected pattern (`SkipEachElementOptionTest = true`, disabled validation, skipped tests), then stop and ask.

## Carrier Name Mappings
Ark = Hadron (legacy name). The class is named `Hsic` for FL/LA E&S.

## Branch-to-Environment Mapping
`development` → dev, `beta` → beta, `master` → production. A PR reached prod when its commits arrived on `origin/master`, not when it merged to `development`. `release-schedule.md` § "Code already shipped" says how to date that.
