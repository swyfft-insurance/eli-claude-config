---
name: eli--affected-integration-tests
description: Find every integration test whose run reaches the code a change touches, so the verification run includes them. A fresh agent traces the changed code to those tests by reading it. Run after Eli's code-complete review, simultaneously with the verification build.
---

# Affected Integration Tests

    /eli--affected-integration-tests <ticket-folder> [minutes]

The ticket folder is required. With no ticket folder, stop and ask. `minutes` is the agent's time budget, 3 when omitted. Run it after Eli says his code-complete review is done, simultaneously with the verification build.

## 1. Save the diff, then spawn one fresh agent

Run `& "$HOME/.claude/scripts/Git-Diff.ps1" -Mode all -TicketFolder <ticket-folder> # via-diff-skill`. It saves the diff and prints the file's path last.

Not a fork. The prompt, with the ticket folder and minutes filled in:

> You find every integration test whose run reaches the code a change touches. Read `~/.claude/skills/eli--affected-integration-tests/SKILL.md` § "2. The agent's work" and follow it exactly. TICKET_FOLDER=`…`
> Spend no more than <minutes> minutes. If approaching the limit, stop and report what you have.
> Report under 600 words.

## 2. The agent's work

Read only: no edits, builds, test runs or seeds. The repo is `C:\Users\eli.koslofsky\Documents\GitHub\swyfft_web`.

1. Read the newest `diff-all-*.txt` in `~/.claude/tickets/<ticket-folder>/artifacts/diffs/`. Trace every changed `.cs` file outside the test projects, except `*_Generated.cs`.
2. For each changed file, read the `AGENTS.md` of its folder, then find every test in the `*.IntegrationTests` projects whose run reaches the changed code. Trace it by reading the code: from the changed members up through everything that reaches them, including what reaches them without a direct call (DI, factories, registrations), to the entry points the tests call. A changed member that every rating in a product line runs (a premium calculator, a premium service, a SAR service) gets one row naming the product line, with no test classes listed. Trace only the members whose callers are specific.
3. Write `~/.claude/tickets/<ticket-folder>/artifacts/tests/affected-integration-tests.md`: one row per test class (project, class, the changed file it reaches). Report the file's path.

## 3. After the agent

Read `~/.claude/tickets/<ticket-folder>/artifacts/tests/affected-integration-tests.md`. Drop the classes a verification skill in the plan already runs (`plan-mode.md` § "Never list a test a verification skill already runs"). The rest join the verification run (`plan-execution.md` § "Build Once, Run Tests in Parallel", `testing-execution.md` § "Select tests by namespace").
