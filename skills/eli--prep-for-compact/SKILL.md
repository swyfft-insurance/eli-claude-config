---
name: eli--prep-for-compact
description: Get ready for /compact. Brings the plan (or resume.md when no plan exists) up to date with everything done so far, then hands Eli the /compact command from compaction.md.
---

# Prep for Compact

The rules and the plan are in context now and won't be after the compaction. The plan is what brings
them back, so it has to be current.

## Write down what is already in context, and do nothing else

This skill exists to get Eli to `/compact` before an auto-compact happens. Every extra tool call brings the auto-compact closer. All of the remaining work happens after the compaction.

- **The plan or `resume.md` gets only what this conversation already holds.** Never check for anything newer: no PR state, reviews, CI or test results, merge conflicts, Slack, YouTrack or diffs.
- **Anything you want to check or do first is an action item for after the compaction.** Write it in the plan or `resume.md` as a numbered list, and don't do it.
- **The only tool calls are the ones that read and edit the plan or `resume.md`, and the one that adds the Progress entry.**
- **Never start the next step,** and never do part of it so the plan or `resume.md` can describe it better.

## Steps

1. **Bring the plan up to date.**
   - Its Progress section records every step done so far and what is outstanding, with entries made
     through `eli--generate-progress-entry`.
   - Every decision made in chat since the plan was written is in it, in Eli's words.
   - Its pre-reads and every step's `Reads:` line follow `plan-mode.md` § "Reads: pre-reads for every session, each step's reads at that step".

   **With no plan yet,** write or update `resume.md` in the ticket folder. It holds:
   - the reads the next step needs: each step rule, playbook section, skill and repo doc, by name
   - every decision, in Eli's words
   - the open questions
   - what is done and what is outstanding
2. **Hand Eli the command** from `compaction.md`, with the path filled in, in one code block.
