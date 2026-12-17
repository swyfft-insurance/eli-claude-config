# Ask Properly — replay my message with numbered choices

When invoked, do this and nothing else. No rule audits, no fact-check waves, no re-reading rules
files. The skill has exactly two jobs.

## Job 1: Re-present the last message with its question formatted

Re-read the last message you sent before this skill was invoked. Output it again with its
information intact. The only change: its question moves to the end and follows `talking-to-eli.md`
§ "Asking Eli a question".

## Job 2: Ask the question you skipped

If your last message stopped without asking something Eli has to decide, that is the reason the
skill was invoked. The test: would you start working the moment Eli answered? If yes, it is a
question, and it goes at the end, formatted the same way. Naming a blocker and stopping is
never an outcome of this skill.

When the choice is open-ended and you have no options yet, go find them first (read the code, run
the query), then present the real ones.

## Constraints

- Only reformat what you already asked, plus a question Job 2 requires. Never invent a decision
  neither of you faced.
- Don't answer the questions yourself, and don't start work until Eli answers.
- If the last message had no question and nothing is blocking you, say so in one line.
