---
audited-by: []
---

# Compaction

## The resume file

Work after a compaction resumes from one file on disk, never from the summary.

- The resume file is the plan. Its pre-reads list what every session of the work needs, each step names the reads it needs, and its Progress section shows where the work stands. With no plan yet, it is `resume.md` in the ticket folder: the reads the next step needs, every decision in Eli's words, the open questions, and what is done and outstanding.

## Before Eli compacts

- Before Eli compacts, `/eli--prep-for-compact` brings the resume file current and hands him the command:

  ```
  /compact Read <the plan, or resume.md when there's no plan> in its entirety, then its pre-reads and the reads its next step names. Then tell me the next step, and wait for my go-ahead before starting it.
  ```

## After the compaction

- After the compaction, those reads come first. The summary doesn't count as having read them.
