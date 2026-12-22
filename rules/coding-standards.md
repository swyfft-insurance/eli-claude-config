---
audited-by: [code-complete]
---

# Coding Standards

## SOLID and DRY govern the design

New code conforms to SOLID and never repeats logic that already exists. A class the change already touches gets refactored to SOLID as part of the change: make a member `virtual` and override it, widen an access modifier, change a signature, extract a method or an interface, move logic to where it belongs. Never add a SOLID or DRY violation to avoid that refactor, such as a parallel member, a wrapper or a copy built around code that should change.

Once the change works, take a separate pass over every class it touched, ask what refactor would make that code cleaner, and make it.

- **Never be afraid to change our own code.** Our most valuable resources as C# engineers are that we code in an object-oriented language and that we control our own code. Use both: when existing code doesn't fit the change, change it, instead of coding around it.
- **Don't wrap what is already an abstraction.** A comparison operator, a property read or an existing method is already general. A helper whose body is only one of those, with the operands passed in as parameters, adds a name and a hop and hides nothing.
  - Wrong: two methods check `if (order.Total < 100)` and `if (order.Total < 250)` for different discounts, so a private `GetDiscountIfEligibleOrDefault(order, threshold, discountName)` is extracted to hold the comparison.
  - Right: each method keeps its own comparison.
- **A helper takes only the parameters its callers actually vary.** A value every caller passes the same belongs inside the helper. YAGNI, within reason: a parameter is added when callers genuinely differ in it, not for a caller that might come someday.
  - Wrong: two methods both add a $15 shipping charge to orders under $50. The helper extracted for them takes the charge and the $50 limit as parameters, and both callers pass $15 and $50.
  - Right: the helper takes only the order, and the $15 and the $50 live inside it.
- **A helper's name says what its body does.** A specific body gets a specific name, and a general body gets a general one. Neither is named for its first caller's purpose.
  - Wrong: a helper returns whatever charge it's passed when the order is under the limit it's passed, but it's named `GetShippingChargeOrDefault` because shipping was its first caller.
  - Right: `GetChargeIfTotalBelowOrDefault(order, charge, limit)`, a name for what the body does with any charge.
- **Code that keeps a deprecated carrier's behavior goes in the deprecated carrier's own leaf class, and needn't be DRY.** `swyfft-domain.md` § "Swyfft/Insurance Terminology" defines a deprecated carrier. Each deprecated carrier's leaf class declares its own override, even when another deprecated carrier's leaf class declares the same override. A base class that a deprecated carrier's leaf class shares with the leaf classes of carriers that still write new business never changes to keep a deprecated carrier's behavior.

## Keep the diff minimal

A change leaves every existing line it doesn't need to edit exactly as and where it was, so the diff shows only what changed. Eli, the human reviewers and an AI reviewer all read the change from the diff. A minimal diff shows what was done. A diff that moves or rewrites working lines looks like code was deleted and new code written. Build new code around the existing lines. Never move, reformat, rewrap or change the syntax of an existing line unless the change requires it, even when the line breaks a style rule such as line length.

Example: a method's lookup now has to be shared with a new method.

```csharp
// Before
public Total GetTotal(Order order)
{
    var pricer = FindPricer(order)
        ?? throw new InvalidOperationException("No pricer.");

    return pricer.Price(order);
}
```

Wrong: the lookup is rewritten into a new expression-bodied method, and `GetTotal` shrinks to one line. The diff shows `GetTotal` deleted and two new methods added.

```csharp
private Pricer GetPricer(Order order) =>
    FindPricer(order) ?? throw new InvalidOperationException("No pricer.");

public Total GetTotal(Order order) => GetPricer(order).Price(order);
```

Right: the existing method becomes the shared one, in place. The diff shows its signature and its `return` line changed, and the new methods added after it.

```csharp
private Pricer GetPricer(Order order)
{
    var pricer = FindPricer(order)
        ?? throw new InvalidOperationException("No pricer.");

    return pricer;
}

public Total GetTotal(Order order) => GetPricer(order).Price(order);

public Discount GetDiscount(Order order) => GetPricer(order).Discount(order);
```

## A static helper class only bridges unrelated class hierarchies

A static helper class is only for logic whose callers share no base class. Logic whose callers share one goes on that base.

## Put code in the class that already holds that kind of code

Before creating a class, search the codebase for the class that already holds that kind of code, and put the code there. Create a new class only when no existing one fits, and the plan says why.

## Being added by the same change isn't, on its own, a reason to group members

Members added by the same change may well belong together, but that alone isn't a reason to group them. Fencing them off in a block, nested class or section of their own makes them look like a unit. When the only thing grouping them is that they were added together, the next person to add a member has to work out why those are separate and which group theirs belongs in. That is session-biased code.

## Identifier names must be self-documenting

- **Reveal intent to a reader who has never seen the code.** A name says what the thing is, what it holds or returns, and what it is for, read where it is used rather than where it is declared. Favor clarity over brevity.
- **Never mislead.** A name that suggests the wrong kind of thing fails even with every word in place. Read the name where it is used, and check that it suggests the kind of thing it holds:
  - **A value named like a condition.** Wrong: `HasInspectionFee = 100M`. Right: `InspectionFeeValue = 100M`.
  - **A yes/no named like a value.** Wrong: `bool FlatFee`. Right: `bool ChargesFlatFee`.
  - **A single item named like a collection.** Wrong: `var policyFees = quoteFees.Single(...)`. Right: `var policyFee = quoteFees.Single(...)`.
  - **An amount named like the thing it's the amount of.** Wrong: `PolicyFeeEAndS = 125M`, a constant holding the E&S policy fee's dollar amount. Right: `PolicyFeeValue = 125M`. A fee registration takes the fee's name and then its amount: `HomeownerFee(QuoteFeeName.PolicyFeeEAndS, value: FlatFees.PolicyFeeEAndS)`. There the wrong name makes the amount read as the fee's name a second time.
- **Grammar matches the kind of thing.** A method is a verb phrase. A variable, field, property, constant or type is a noun phrase or adjective. A yes/no is an affirmative phrase (`CanSeek`, never `CantSeek`), with `Is`, `Has` or `Can` only where it adds meaning. A collection is a plural phrase naming its items, never a singular word plus `List` or `Collection`.
- **Make every distinction meaningful.** Names that sit side by side differ in a word that says how the things differ. A number series (`premium1`, `premium2`), a noise word (`PolicyInfo` beside `PolicyData`) or an age word (`New`, `Old`, `Legacy`) distinguishes nothing.
- **One word per concept.** A concept keeps one word in every name and comment, and a word never stands for two concepts. `Fetch`, `Retrieve` and `Get` for the same operation fail.
- **Carry the context the reader lacks, not the context already present.** A name stays clear far from its declaration: a value says which form of a concept it holds when the concept exists in several forms. A name doesn't repeat what its type or enclosing member already says. Descriptiveness grows with scope: `i` is fine as a loop counter, `Num` is not as a class constant.
- **Name a scope by its most specific general categories, never by listing its members.** A member of a class shared across product lines, carriers or states, such as a fee constants class, carries its scope in the narrowest categories that cover exactly what it applies to: product line, calculation method, rating type, state. Every word excludes something, so dropping any word widens the scope. For example, take a state whose Homeowner carriers are:
  - BSIC and QBE, both ByPeril E&S
  - Hiscox and Vave, both E&S but not ByPeril
  - BIC, ByPeril but Admitted

  Fees only BSIC and QBE charge go in `HomeownerByPerilEAndSFlatFeesSC`. Dropping `ByPeril` would take in Hiscox and Vave, and dropping `EAndS` would take in BIC.
- **Use the domain's words.** A business concept takes its Swyfft term (`swyfft-domain.md` § "Swyfft/Insurance Terminology"). A technical one takes the programmer's term.
- **Abbreviate every word a reader still recognizes abbreviated.** Verbose means every part of the meaning is in the name, not that every word is spelled out.
- **A whole-word name past 40 characters is a violation.** A member, parameter, local or constant name that runs past 40 characters in whole words has skipped the abbreviation rule above. Class names are exempt: a class that shares a naming pattern with its sibling classes keeps it, however long.

**A name that scopes a thing to one carrier, state or product line stops fitting once another one uses it.** Move the thing to a home named for its shared meaning, and point every reader at the new name, the original owner's included. One carrier's code never reads another carrier's member (a QBE constant read by a Hadron rule). An existing read like that is a defect to fix, never a precedent for another.

## General

- Never add global usings. Add `using` to each file.
- Prefer collection expressions (`[a, b, c]`, `[.. source]`) over `new()`, `new T[] {}`, `new List<T> {}`, `.ToList()` and `.ToArray()` wherever the target type supports them, including `TheoryData<T>`.
- Build `TheoryData<T>` from an existing sequence with `.ToTheoryData()`, not `new TheoryData<T>()` plus `.Add(...)` in a loop. A hand-written literal set of rows can be a collection expression.
- An `if` condition carries as few negations as possible. Inverting the `if` and swapping its branches negates every term (`!a || !b || c` becomes `a && b && !c`), so an `if` whose terms are mostly negated is inverted. `if (!a || !b || c)` flips to `if (a && b && !c)`; `if (a || !b || c)` stays, since flipping it gives `!a && b && !c`.
- A tuple of more than two values is a `record` with named properties, wherever it appears: a theory row, a return type, a local, a collection element. `(HomeownerStateConfig Source, HomeownerStateConfig Target, MigrationFlow Flow)` becomes `record MigrationCase(HomeownerStateConfig Source, HomeownerStateConfig Target, MigrationFlow Flow)`.
- A tuple of two values names both elements, in its type and wherever it is built: `(decimal DataFee, decimal PremiumAdjustment)`, returned as `(DataFee: flatFee, PremiumAdjustment: 0M)`, never `(flatFee, 0M)`.
  - **A two-column theory's rows are such tuples, so the names go in the `TheoryData` type.** Declare `TheoryData<(County County, string FullAddress)>`, build its rows as `(County: County.TX.Cameron, FullAddress: "...")`, and have the theory take one `(County County, string FullAddress)` parameter. `TheoryData<County, string>` can't carry the names, and naming its rows fails the build with CS8123.
- Use C#'s syntactic sugar wherever the repo's C# version supports it: target-typed `new(...)`, collection expressions, primary constructors, pattern matching, the `field` keyword. Root `AGENTS.md` names the version ("We use C# 14"), so the rule follows it as it changes.
- An argument gets its parameter name when the line doesn't show what it is: a bare `null`, `true`, `false` or number, or one of several arguments of the same type. `new BucketOverrideMigrationCase(InsuranceScore.NoResponse, InsuranceScore.From726To750, null, null, 738)` becomes `new BucketOverrideMigrationCase(ExpiringInsuranceScore: InsuranceScore.NoResponse, BucketOverride: InsuranceScore.From726To750, RenewalWholeNumberScore: null, RenewalScoreStatus: null, ExpectedWholeNumberOverride: 738)`.

## Never reinvent a Swyfft extension method

When a Swyfft extension method already does what new code needs, the code calls it instead of writing the logic out by hand. At code-complete, check every method and expression the diff adds against the extension methods on its receiver's type and on every interface that type implements, and replace each hand-written equivalent with the call. Find them by searching the solution for `this <TypeName>` for each of those types.

## Line Length

`.cs` lines, production and tests, stay at or below 120 characters including indent. Other file types are exempt. Wrap at natural punctuation: after commas, before operators, between chain links, after an opening paren. Peer items (theory rows, parameter lists, initializers) all use one wrapping pattern. The limit applies only to lines the change writes or modifies, including a line it re-indents; untouched long lines stay.

The build command (`testing-execution.md` § "Building and running tests") runs `~/.claude/scripts/Test-LineLength.ps1` first, so a plan that builds needs no separate line-length step. Run `Test-LineLength.ps1 -Mode local` (or `-Mode branch`) on its own only when nothing builds. Self-check while editing; the script is a backstop.

**Line length never dictates code shape.** Wrap the line. Never restructure working code, split or merge a method, alter an approved design, or reopen a settled decision to make lines fit. A line-length violation is never a blocker, a HARD STOP, or an option put to Eli.

## Magic Numbers / Strings

Extract literals to named constants, including sentinels like `int.MaxValue` for "no limit". This applies to plan code excerpts too.

**Scope a constant to its only user.** A constant one method reads is a camelCase `const` at the start of that method (`const double metersPerKilometer = 1_000D;`). It moves to the class only when a second member needs it. A value that can't be `const`, such as an array, is a local in the same place.

**In a constants class, related constants share a nested class named for what relates them.** The group then reads as one wherever it's used (`StampingFeeNY.RateFrom2027`), and inside the constants class each group sits apart from the rest. For example, in a fee constants class:
- `StampingFeeNY` holds the NY stamping fee's rate through 2026, its rate from 2027, and the date the rate changes.
- `VavePolicyFee` holds the Vave policy fee's amount before and after an increase, and the date the increase starts.
- `HomeownerByPerilEAndSFlatFeesSC` holds the flat policy fee and data fee that SC ByPeril E&S Homeowner charges.

A new constant joins the nested class it's related to, or starts its own, never the top level.

## ClosedSets

ClosedSet usage rules live in `Swyfft.Common/SetDefinitions/AGENTS.md`. Read it in full before writing or modifying any C# that touches a ClosedSet, even if you read it earlier in the session.

Before the code-complete HARD STOP, re-read it and audit every ClosedSet usage the diff adds or changes against every section of it. Fix every violation before announcing code-complete.

## Dispatch dictionaries: behavior keyed by a value

When only some keys behave specially, declare a `static` get-only `IReadOnlyDictionary` from key to function, backed by a plain `Dictionary`, with one entry per special key. Callers use `TryGetValue`; a missing key takes the default behavior.

```csharp
private static IReadOnlyDictionary<County, Func<EFHomeownerQuote, decimal>> NamedStormMinimumByCounty { get; } =
    new Dictionary<County, Func<EFHomeownerQuote, decimal>>
    {
        [County.MA.Dukes] = q => ...,
    };
```

- A fixed-result entry ignores its argument (`_ => true`).
- Use `ImmutableDictionary` only when the dictionary is handed to other code and must be guaranteed unchangeable.
- Tests iterate the keys rather than keeping their own copy.
- Prefer this to an `if` or `switch` chain on the key. When every member of a ClosedSet needs a result, use the generated `.Switch()`.

Example: `HomeownerByPerilEngine.NamedStormMinimumByCounty` (`Swyfft.Services/QuoteEngine/Homeowner/HomeownerByPerilEngine.cs`).

## Membership sets: named values that get special treatment

When some values of a type get special treatment, declare an `ImmutableHashSet` named for what membership means, initialized with a collection expression. Callers use `Contains`.

```csharp
public static ImmutableHashSet<RoofType> DurableRoofs { get; } =
[
    RoofType.ClayTile,
    RoofType.ConcreteTile,
    ...
];
```

- Use `{ get; } =`, never `=>`, which builds a new set on every read. A computed set calls `.ToImmutableHashSet()` once, in the same form.
- When each subclass says where a base applies, make the set a `virtual` property carrying the base's default (`RiskRule.ApplicableWorkflows`, `Swyfft.Services/RiskSelection/RiskRule.cs`).
- Two or three values checked once can stay an inline `IsOneOf(...)`. Once they mean something or are checked in more than one place, name the set.
- Tests iterate the set rather than keeping their own copy.

Example: `QuoteConstants.DurableRoofs` (`Swyfft.Services/Common/Constants/QuoteConstants.cs`).
