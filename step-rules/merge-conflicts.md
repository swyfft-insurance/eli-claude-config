---
audited-by: []
---

# Merge Conflict Resolution

## Finish the merge before any other work

From the moment a merge starts until it is pushed, the merge is the only work.

- **Edit nothing the merge doesn't need.** While `MERGE_HEAD` exists, the only edits resolve conflicts or make the incoming code fit and build. A fix found along the way is written down, then made after the merge is pushed, in its own commit (`git-safety.md` § "Commits").
- **Ask to commit and push as soon as the build passes.** The next message to Eli asks that one question. No other check, investigation or task comes before it.

## Never take one side blindly

Never resolve a conflict with `git checkout --ours` or `--theirs` without reading both sides, and never across files. Taking one side wholesale destroys the other side's changes. Each file may conflict for a different reason.

## Process

For each conflicted file, one at a time:

1. Read its conflict markers.
2. Work out what each side changed and why they conflict.
3. Write the correct combined result, which is often both changes.
4. Confirm no conflict markers remain.
5. `git add` only that file, then move to the next.

## Building during a merge

Building mid-merge is safe. The line-length check (`Test-LineLength.ps1 -Mode local`) skips itself while `MERGE_HEAD` exists, because the merge's diff against the pre-merge `HEAD` would flag every long line the merged-in branch brought. Compilation is still checked.

## Captured-assert conflicts

A conflicted captured-assert expected-result file is regenerated, never hand-merged (`captured-asserts.md` § "Captured-assert merge conflicts: regenerate, never hand-merge").
