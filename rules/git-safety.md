---
audited-by: []
---

# Git Safety

## Which repo these rules cover

Everything below governs `swyfft_web`. `~/.claude` is Eli's own config repo, maintained by him alone: its commits go straight to `master`, and their messages carry no ticket ID.

## Branches and pushing

- **Never switch the branch in Eli's checkout without asking him first.** He knows which branch it is on. That includes switching back to the branch it was on before.
- After creating a branch, `git push -u origin <my-branch>` immediately. Never leave tracking on someone else's branch or `origin/development`.
- Before any push: `git branch -vv` (tracking must be `origin/<my-branch>`, or don't push), then `git log <upstream>..HEAD`, then push.
- Every `git fetch` passes `--no-write-fetch-head` (enforced by `pretooluse.py`, no bypass). Fetch before claiming what's on a remote branch.

## Commits

- Before any commit: `git branch` (never `development` or `master`), and the message starts with the ticket ID.
- Merge commits: ONLY conflict resolution. Never mix in fixes or PR feedback, and never `git add -A` after a merge.
- "Commit minus X" means don't stage X. Never `git checkout --` those files.
- No `/logical-commits` unless asked.

## Diff a branch as one piece

- Once a branch's code is committed and pushed, its diff is the whole branch against the `development` commit it is based on, in one diff: `/eli--diff branch`. Never diff a branch commit by commit, whatever the diff is for.

## Stashes, worktrees and stacks

- `git stash` holds only uncommitted changes. Run `git stash show --stat` before filtering or cherry-picking from one.
- Create a git worktree only after Eli approves it. The request says why stashing and checking out the ref in the existing checkout won't do.
- Before any `gh stack` command, read the stacked-PR docs linked in `pr-creation.md`.
