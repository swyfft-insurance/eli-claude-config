---
audited-by: [code-complete]
---

# Captured Assert Tests

## Running them

Run and regenerate them with `/eli--prebind-validation`.

## How captured-assert updates work: known, don't research it

Never investigate the compile symbol, `CapturedAssert` internals or env-var plumbing.

- Locally, running the captured-assert tests rewrites their expected-result files in place. `UPDATE_TEST_EXPECTED_RESULTS` is already set at User scope; pass `UPDATE_TEST_EXPECTED_RESULTS=true` inline on the test command too.
- CI runners don't set it, so a baseline that wasn't regenerated and committed fails there.
- Review the git diff and confirm it is the expected diff. That review is the verification.

## When to regenerate

Regenerate after adding HomeownerStateConfig versions, quote definitions, elements or constraint codes.

## The meta-test flag adds nothing: one run, then read the diff

A captured assert exists so that someone reads its diff and decides whether the change is expected. That read is the only check, for meta tests as for every other captured assert (`plan-execution.md` § "Captured Asserts: Read Every Changed File"). The `UPDATE_METATEST_EXPECTED_RESULTS` block in `Swyfft.Test.Base.csproj` adds nothing and should be removed. Until it is, it is a mechanical toggle inside the one run, and it never earns an extra build, run, step or check:

1. Uncomment the block.
2. Build once.
3. Launch every suite in one parallel run (`plan-execution.md` § "Build Once, Run Tests in Parallel"). On a Commercial rater ticket that is the Commercial rater validation tests, `/eli--prebind-validation`, and the Commercial meta-test classes `/eli--prebind-validation` doesn't run.
4. Comment the block back out.

- **Never run `DontLeaveMetaTestExpectedResultsConstantlyBeingUpdated`.** `Swyfft.Test.Base.csproj` showing no diff proves the block is commented out.

## What a quote-def captured-assert diff shows (dates)

Seeded captured asserts (`SeedingCoreBruteForceTest_EFHomeownerQuoteDefinitions…`, `GetQuoteDefinitionForQuotePurchase`/`…Renewal`) show the `Seeder.cs` override dates, not the `QuoteDefinitions.txt` prod dates. See `quote-def-dates-and-ordering.md`.

## Captured-assert merge conflicts: regenerate, never hand-merge

Resolve a conflicted expected-result file by regenerating it, inside the merge commit:

1. Resolve the hand-written conflicts. Leave the expected-result files untouched, markers and all.
2. Seed, then run the captured-assert tests. They overwrite each file whole.
3. Review the regenerated diff file by file.
4. Stage the expected-result files and commit the merge.

Conflict markers in an expected-result file block nothing. Never add a marker-clearing step, and never put the real values in a second commit (`git-safety.md`: merge commits are conflict resolution only).
