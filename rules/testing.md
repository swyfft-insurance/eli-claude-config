---
audited-by: [code-complete]
---

# Test Writing

## Eli's testing pyramid: the fewest tests that prove the code works

- **The pyramid never excuses an untested AC.** The pyramid decides the level a test sits at, never whether an AC gets one. Every AC is proved by a test that fails when the AC isn't met, for every carrier, config or product line the AC covers. One test can prove several ACs.
- **Fewest tests.** Write the fewest tests that prove the code works. Each test proves one behavior the change adds or fixes. No test re-proves what another test already proves, and none carries setup or data the code under test never reads.
- **The level follows the behavior, never a preference for unit tests.** A unit test proves logic inside one method or class. Anything that runs through a multi-step pipeline is an integration test: a renewal, an endorsement, a purchase, or any other flow that is clearly end to end. An acceptance test is the rarer alternative. The plan gives the reason for each test's level.
- **Most wiring is already proven.** Most changes plug into a flow that existing tests already prove is wired, and those changes get unit tests only. A new or changed risk rule is the standing case: unit tests of its logic plus its product line's `*AllRisksTests` captured assert, which records which configs run it (`CommercialAllRisksTests` → `Data/Commercial/CommercialRules.txt`). An integration test that creates a quote to watch the rule fire re-proves the risk pipeline, which is established infrastructure. It never applies to an AC about what a pipeline does: a renewal, an endorsement or a purchase gets an integration test.
- **Unproven wiring gets one integration test.** It runs one scenario through the wired-up code to make sure the full flow ties together as expected: the behavior the change adds, or the scenario a bug failed. It doesn't repeat the unit tests' cases.
- **An integration test calls the entry point of the production flow it covers.** It never rebuilds the flow from the flow's own steps: a test built that way keeps passing when the flow adds, drops or reorders a step. A test may call the steps one at a time only when Eli agrees. Each step call then copies production: the test calls it only for the cases where production calls it, and passes it what production passes it. A comment above each call says which production flow it copies and why the test calls it only for those cases.
- **Some code starts at integration.** When the code's behavior can only be proven wired up, testing starts with integration tests, and they cover the cases. Two examples: a query whose SQL translation a unit test can't run, and a bug inside a real service that a mocked unit test can't reach. Unit tests that mock that path add no value and aren't written.
- **Tests never go down the pyramid.** Testing starts at the lowest level that can prove the behavior. Once it starts higher, for the reason the plan gives, no test is added below that level for the same behavior.
- **Acceptance tests are very rare.**

## FIRST principles govern every test

A test that breaks one of these gets fixed before it lands.

- **Fast**: use the lowest test class that proves the behavior, so most coverage is unit tests. A unit test that touches a DB, the network or the filesystem is a violation. The class table and pyramid rule are in the repo's `.claude/rules/dotnet-testing.md` § "Cover new features across the testing pyramid".
- **Isolated**: no ordering dependency and no reliance on another test's state. Each test arranges the data it asserts on.
- **Repeatable**: the same result on any machine, timezone or date. Pin the clock with `Time.SetDateTime(...)` and write dates as literals, not offsets from now. Never `DateTime.UtcNow`, unseeded randomness, or a dependence on today's date.
- **Self-validating**: the test asserts its own pass or fail. Nothing to read off the console.
- **Timely**: written with or before the code (`~/.claude/plan-types/bug.md` and `refactoring.md`, § "Steps and stops").

## Never write a test that restates the code

A test earns its place by failing when behavior is wrong. Never write these, and decline a reviewer's request for one:
- **Change-detector tests**: they restate code or a declaration (a factory mapping, a config boundary list, a constant), so they fail on every intentional change and only detect that a change happened.
- **Tautological tests**: the expected value comes from the code under test.
- **Tests use the code's own constants.** A test proves that a constant is used, never what its value is. The value is irrelevant. A test that checks the value is a change detector. The test reads the same constant the code reads and builds its inputs and expected results from the constant. A test that writes the value out tests only that the constant holds a specific value, and that test is pointless. Reading the constant doesn't make the test tautological.

Captured asserts are the exception: they detect change on purpose, and the diff review is the check.

## A test's responsibility decides what it checks

Every test has a responsibility: what it exists to prove. Before adding a step to a test, or acting on one of its failures, say what that responsibility is. A failure belongs to the test only when it falls within that responsibility, and another test already covering the scenario is a sign it doesn't. Separately, check whether production can reach the scenario at all. A comment in the test says what it covers, what it leaves to other tests, and why.

## Excel rater validation tests: deprecated carriers get no new ones

A deprecated carrier's test class overrides every new test with `Assert.Skip`, under the comment `// If <carrier> <product line> in <state> is ever resurrected, this should be removed.` Tests the class already runs stay. `~/.claude/plan-types/excel-rater-plans-common.md` § "Deprecated and run-off carriers are out of scope (MANDATORY step)" lists the carriers.

## A test that fails on a newer config gets pinned, not rewritten

When a test fails because its create landed on a newer config than the one it was written for, pin it to that config: the create names the config, and the setup assert checks it. Never rewrite its assertions to pass on the newer config.

## Investigation & TDD
- A root cause is a hypothesis, labeled as one, until a test reproduces it.
- Before planning a test, research the infrastructure: the base classes the target project declares (`grep "public abstract class .*Base"` over it, not a default to `UnitTestBase`/`IntegrationTestBase`), its setup patterns, and the available test data and addresses.
- Build the scenario from the failing environment's real data (DB queries, logs), not synthetic values.
- Prefer `[Theory]` with `[MemberData]` over `[Fact]` for several scenarios of one behavior.
- Theory parameters follow `Swyfft.Common/SetDefinitions/CLAUDE.md` § "Type method parameters as ClosedSets, not strings". Theory data over every member of a ClosedSet comes from `GetAllValues().ToTheoryData()`.

## Failure Aggregation: catch and aggregate

When the code under test can throw for one input, catch each input's exception, aggregate the failures, and fail once after every input has run. A loop whose only failures are assertions uses an `AssertionScope` instead.

Example: `DefaultElementGeneratorTests.GetDefaultElementsForState` (`Swyfft.Services.UnitTests/Common/Elements/DefaultElementGeneratorTests.cs`).

## AssertionScope collects assertion failures

To report every failing assertion instead of only the first, put the assertions in one `AssertionScope`. Never gather values and labels into a collection to assert over in a loop afterward.

## Name the subject instead of writing `because` text

AwesomeAssertions names a failure after the asserted expression (`Expected renewalPremium to be 1200M, but found 1100M`). Name every variable in an asserted expression for the scenario it holds. Add a `because` argument only for what no name can say, such as why the expected value is the right one.

## Test addresses

- **Unit tests** use `TestAddressHelper.GetTestAddressesFiltered(productLine:, carrierCode:, ratingType:, state:).First()`. A helper-selected address in a unit test is never a determinism or FIRST Repeatable finding, and never gets reverted to a hardcoded constant. The exception is an address attribute that is the input under test (county, distance to coast, year built, territory): filter or pin for it and say why.
- **Commercial integration tests hardcode their address**, never one from `TestAddressHelper` (Laurel Nichols' request).
- **The address lists in `Swyfft.TestUtilities/ConstantsAndExpects/` are Laurel Nichols'.** Never add, retag or edit one to make a test pass. When a carrier has no address, the test neutralizes the unrelated declines it hits, as `QbeUpgradeConfirmationTests.NeutralizeUnrelatedDeclines` does, and says so in a comment.

## Setup asserts: verify the arrange before testing behavior

After arranging a test, especially when a helper or factory creates the subject (a quote, a policy), assert the subject exists and holds the state the later assertions depend on: the config, properties and elements they read. Assert only preconditions a later assertion relies on. If the test reads an element off the created quote, the setup assert confirms the helper populated that element, not merely that it returned a quote.

Setup asserts are mandatory in every test, a throwaway discovery test included. A throwaway test's result is evidence only when its setup asserts prove it built the scenario it claims to test: the subject matches the failing environment's data in every value the scenario depends on.
