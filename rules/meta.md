---
audited-by: []
---

# Meta: Rules Architecture

## Architecture

- `~/.claude/CLAUDE.md` is a pointer file: the captain/crew preamble and a table pointing to rules files. Anything over two lines belongs in a rules file.
- Rules live in two folders, `~/.claude/rules/` and `~/.claude/step-rules/`, one topic per file (§ "Which folder a rule goes in"). Every rules file has a pointer row in CLAUDE.md.
- Every rules file starts with YAML frontmatter naming the audits that walk it, `audited-by: [...]`, `[]` for none.
- `~/.claude/plan-types/*.md` hold everything specific to one plan type, plus the rater playbooks both rater types read. Nothing loads them at launch: `plan-mode.md` Part A, a plan's pre-reads and `/eli--plan-audit` read the one a plan needs. `CLAUDE.md` has one pointer row for the folder. The one exception to "each rule lives in exactly one place": a type file writes out every rule its type depends on, so a rule that also governs work outside planning lives in its own file and in the type file. Every rule in a type file, bullet or numbered item, starts with a bold name, which `/eli--plan-audit` checks it by.
- `~/.claude/hooks/pretooluse.py` only blocks tool calls. A block message that carries rule text reads it from the rules file on disk. Never hardcode rule text in it.
- Each rule lives in exactly one place.
- Every personal skill lives at `~/.claude/skills/eli--<name>/SKILL.md`, and its `name:` carries the same `eli--` prefix. The prefix tells Eli's skills apart from the repo's.

## A skill's output is a file, and whatever uses it reads the file

A skill or script whose output another step uses (a diff, a test list, query results, a report) writes that output to a file in the ticket's `artifacts/`, or under `~/.claude/` when there's no ticket, and says where. A later step, another skill or an agent that uses the output reads that file, never the console output or what the session holds in memory. For example, `Git-Diff.ps1` saves every diff to the ticket's `artifacts/diffs/`, and the agent `/eli--affected-integration-tests` spawns reads the diff from there.

## Which folder a rule goes in

Everything Claude Code loads on its own stays in context for the whole session, and loads again after every compaction. A rule earns that cost only when nearly every session uses it.

- **`~/.claude/rules/` holds the rules nearly every session needs.** Claude Code loads every file there at session start and after every compaction. A rule belongs there when the work it governs comes up in most sessions, whether or not a step announces it: talking to Eli, Slack, reading and updating tickets, git, investigating, writing code and its tests, querying a database, executing a plan.
- **`~/.claude/step-rules/` holds the rest.** Nothing loads them. Each one is read at its step:
  - its "Read before..." trigger in CLAUDE.md names the work precisely enough to recognize
  - a plan names it in the `Reads:` line of the step that needs it (`plan-mode.md` § "Reads: pre-reads for every session, each step's reads at that step")
  - a skill that does its work `Read`s it
- **A file is never both loaded and read.** A file a plan's pre-reads or a skill reads every time doesn't go in `~/.claude/rules/`, and a plan never lists a file from `~/.claude/rules/` as a read. Either way the file would sit in context twice.
- **A file that mixes the two gets split.** Writing a plan is one step of a ticket, and executing a plan happens in nearly every session. So `plan-mode.md`, which covers planning and what a plan contains, is a step rule, and `plan-execution.md`, which covers executing a plan, loads every session.
- **A rule loads every session or at its step, never on a file read.** No rules file uses `paths:` frontmatter.

## Personal rules and repo rules

Personal behavioral rules live at the user level, project coding standards at the project level. Which file loads later does not settle a conflict between a personal rule and a project rule. Raise every conflict with Eli, quoting both rules and recommending the personal one, and follow the personal rule until he rules. His ruling changes one side, and a repo-side change goes through its own PR. No conflict is left standing.

## Where to put a new rule

1. A correction in an existing category: edit the matching rules file.
2. A new category: create `<topic>.md` in the folder § "Which folder a rule goes in" picks, and add its pointer row to CLAUDE.md.
3. A change to the Gates: edit `~/.claude/rules/core-behavior.md`.

## No "What happened" notes

Never write a "What happened" note, an account of the incident that prompted a rule, in a rules file, CLAUDE.md, a skill or memory. State the rule.

## An example in a rule explains itself

An example in a rules file, skill or CLAUDE.md may cite real code, but it says what that code is, so the rule still makes sense once the code is renamed or deleted.
- Wrong: "Related values share a nested class (`StampingFeeNY`, `VavePolicyFee`)." This means nothing to a reader who can't open those classes.
- Right: "`StampingFeeNY` holds the NY stamping fee's rate through 2026, its rate from 2027, and the date the rate changes."

## Memory vs Rules

Memory (`~/.claude/projects/*/memory/`) holds only project-specific facts that can't be derived from code. Behavioral rules never go there.

## Process for incorporating feedback

When Eli corrects your behavior: read this file, find the rules file the correction belongs in (or propose a new file and its pointer), draft the change and show him, and edit only after approval.
