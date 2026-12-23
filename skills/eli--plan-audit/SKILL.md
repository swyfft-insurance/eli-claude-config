---
name: eli--plan-audit
description: Audit a written plan file against every rule that governs it, recording a verdict per rule, then fact-check every claim in it. Fixes violations in place and hands back the corrected plan. Mandatory at the end of every plan, like the comment and ClosedSet audits at code-complete.
---

# Plan Audit

Run this on every plan file before calling the plan written. It is the plan-file counterpart to the
comment and ClosedSet audits at code-complete: mandatory, never requested, and the plan is not done
until it passes.

**The plan is guilty until proven clean.** A rule with no recorded verdict has not been audited. If
the audit finds nothing, be suspicious of the audit.

This skill holds the procedure only. It restates no rule, because the passes below reach every rule in
the files they walk, and a local copy would both duplicate and go stale.

## Why it exists

A plan is re-injected as canonical context at every compact, so it governs the rest of the ticket. A
rule dropped from the plan is dropped for the whole ticket, and a wrong claim inside it gets believed
and acted on. Neither is something a hook can reliably block.

## Invocation

```
/eli--plan-audit <ticket-folder-name>
```

The ticket folder is required. With no arg, stop and ask. Never guess which plan to audit.

## 0. Resolve the declared type, before anything else

The declared type decides which playbooks get added in 2b, so a wrong or skipped type collapses that
part of the audit. Resolve it deterministically, and resolve it before any later step begins.

1. **Read the plan file.** Extract the plan type **verbatim** as the plan declares it. Never infer the
   type from the ticket, the file paths, or what the work looks like.
2. **Derive the valid types from `~/.claude/plan-types/` at runtime.** Never a list written here or recalled:

   ```powershell
   Select-String -Path "$HOME/.claude/plan-types/*.md" -Pattern '^# Plan type: ' | ForEach-Object { $_.Line -replace '^# Plan type: ', '' } > "$HOME/.claude/tickets/<ticket-folder>/artifacts/plan-audit-runs/plan-types.txt"
   ```

   Every command in this skill saves its output under `artifacts/plan-audit-runs/` (create it first), and the audit acts on the file, never the console (`meta.md` § "A skill's output is a file, and whatever uses it reads the file").

3. **Match the declared type against that file exactly.** Then read that type's file in
   `~/.claude/plan-types/` and list every file and skill it names.

The resolution happens silently. Nothing about it is reported.

**HARD STOP, no verdict pass, when any of these holds:**

- the plan declares no type
- the declared type matches nothing in the derived list
- the declared type matches more than one

Each means the plan is wrong or `~/.claude/plan-types/` moved. A hard stop is the one thing that does reach
Eli, because it asks him for something. Say which of the three it is, and nothing else.

## 1. Read the rules, with actual Read calls, in this turn

Not from memory, not from the rules loaded at session start.

- `~/.claude/step-rules/plan-mode.md`, in full.
- `~/.claude/rules/plan-execution.md`, in full. Its rules produce plan steps.
- `~/.claude/rules/comments-docs-and-external-writing.md`, in full. A plan is written prose, so that
  file governs every plan. Its lexicon rule reads `~/.claude/rules/swyfft-domain.md`
  § "Swyfft/Insurance Terminology", so read that section too.
- Every file Step 0 resolved.
- Every rules file the plan's own steps name.

Then read the plan file, start to finish.

A file already read with a Read call in this session, since the last compaction, is not read again.

## 2. Verdict pass

Every rule gets its own row and its own verdict. A rule with no recorded verdict has not been audited,
and no pass may be summarized as "the rest are fine".

| Verdict | Means |
|---|---|
| **Satisfied** | Name the plan section that satisfies it. |
| **N/A** | State why, in the plan file itself. |
| **Violated** | Fix the plan, then re-record as Satisfied. |

**A rule that governs objects gets a verdict per object, not per heading.** When a section governs
things the plan holds more than one of (planned tests, case-table columns, configs, steps, code
excerpts), walk every one and record a row for each: section, object, verdict. One object that
satisfies the rule never stands in for the rest. A Satisfied row naming one example is the shape
that lets the rest through unchecked.

Planned tests are the case that has bitten. Every test the plan adds or modifies, and every column
and assert in its case table, gets its own row against each `testing.md` section.

### 2a. `plan-mode.md` — every plan, every type

The sections are the file's `##` and `###` headings, derived when the skill runs, never from a list
written here. Every rule in a section gets its own row: each bullet, numbered item or sentence that
requires, bans or defines something:

```powershell
Select-String -Path "$HOME/.claude/step-rules/plan-mode.md" -Pattern '^##' | ForEach-Object { "$($_.LineNumber):$($_.Line)" } > "$HOME/.claude/tickets/<ticket-folder>/artifacts/plan-audit-runs/plan-mode-headings.txt"
```

Then confirm every Part of the file has headings to audit:

```powershell
pwsh -NoProfile -File "$HOME/.claude/skills/eli--plan-audit/part-guard.ps1" > "$HOME/.claude/tickets/<ticket-folder>/artifacts/plan-audit-runs/part-guard.txt"
```

Any line in that file fails the audit: that Part has lost its `##` headings, and the search above skips every rule
in it. Walk the Part by hand, a row per rule, and tell Eli its headings need restoring.

Every heading gets a row whether or not the plan mentions it. The table is written to
`~/.claude/tickets/<ticket-folder>/artifacts/plan-audit.md`, one row per rule, labeled
`<file> :: <heading> :: <the rule's opening words>`, with the verdict and the plan section that earns
it. A heading with no row fails the audit, and so does a rule with no row. The file is never shown to Eli;
it exists so a skipped section is visible as a missing row.

**The declared type never narrows this pass.** Step 0 resolves which playbooks get *added* in 2b; it
subtracts nothing here. A type can reduce or exempt an individual rule, but only that type's file
may grant the exemption. Read the section before recording an N/A, and record the exemption's source.
An N/A justified by "this is a rater ticket" rather than by text in the type's file is a violation
wearing an N/A.

Two failure modes to watch. A rule mandating text physically in the plan is satisfied only by that
text being there, never by the plan honoring it in spirit. And "the plan doesn't mention this rule" is
never itself an N/A: silence is what the audit exists to catch.

### 2b. Every other governing file

Type-specific playbooks are the minority of what governs a plan. Derive the full candidate set at
runtime rather than from any list written here:

```powershell
Get-ChildItem "$HOME/.claude/rules/*.md", "$HOME/.claude/step-rules/*.md" | ForEach-Object FullName > "$HOME/.claude/tickets/<ticket-folder>/artifacts/plan-audit-runs/governing-files.txt"
```

Every file in that output gets a one-line verdict: **applies** or **N/A with the reason**. Then derive
each applying file's rows the same way, `Select-String -Path <file> -Pattern '^##'` saved to `plan-audit-runs/headings-<file name>.txt`, and give every row a verdict in the same table, exactly as in 2a. The files Step 1 names are already in this set
and always apply.

The plan's type file, and every `~/.claude/plan-types/` file it names, gets a row per rule, as in 2a:
every bullet or numbered item, labeled with its bold name. A type file's banned items are checked
against the whole plan, not only the steps they sit under.

A file marked applies that yields no `##` headings fails the audit: its format no longer matches the
searches here.

Add to the same pass:

- the plan's type file and every `~/.claude/plan-types/` file it names
- every rules file the plan's own steps name

**Repo docs are never audited.** The repo's `AGENTS.md`, `CLAUDE.md` and `.claude/rules/` files are not read for the audit and get no rows.

A file marked N/A without a reason counts as unaudited, the same as a rule with no verdict.

**Prove every section got a row, mechanically.** After writing the table, run this for each file
marked applies, and for `plan-mode.md` and `plan-execution.md`:

```powershell
pwsh -NoProfile -File "$HOME/.claude/skills/eli--plan-audit/heading-guard.ps1" <ticket-folder> "<rules file>" > "$HOME/.claude/tickets/<ticket-folder>/artifacts/plan-audit-runs/heading-guard-<file name>.txt"
```

For `plan-mode.md`, `plan-execution.md`, the type file and every `~/.claude/plan-types/` file it names, check that every
rule has a name and that every name got a row. Run it once per file; frontmatter and code blocks are
skipped, and indented bullets count:

```powershell
pwsh -NoProfile -File "$HOME/.claude/skills/eli--plan-audit/rule-name-guard.ps1" <ticket-folder> "<file>" > "$HOME/.claude/tickets/<ticket-folder>/artifacts/plan-audit-runs/rule-name-guard-<file name>.txt"
```

An `UNNAMED` line in that file fails the audit: the rule gets a bold name in its file, with Eli's approval
(`meta.md`), before the audit is done.

Any `MISSING` line in either guard's file fails the audit: walk that section against the plan, record its row, and rerun
until the file is empty. A one-line verdict standing in for a whole file is exactly what this catches,
and it is how a rule gets skipped while the audit reports the file as covered.

## 3. Claim audit

A separate pass over different objects. Step 2 asks whether the plan satisfies a rule; this asks
whether a sentence in the plan is true. A rule row can read "Satisfied, the plan cites its evidence"
without anyone having opened what it cites. This is the pass that opens it.

Every factual claim in the plan is **verified**, **flagged provisional**, or **deleted**. There is no
fourth disposition, and "the ticket said so" is not one of the three. A verified claim carries its
evidence in the plan: the `file:line`, the command run, the query, the block read.

**The claim audit skips every claim the build or the plan's own tests check.**

**On a Rater update or Rater bug plan, the claim audit skips every claim the build or the validation run checks** (`excel-rater-plans-common.md` § "Plan shape"). It covers only quote-def and override dates, and every premise put to Eli.

Claims a plan gets wrong most often, each verified individually and never on trust:

- **Every file path the plan names.** `find` or `ls` it. A path pattern-matched from a sibling state or
  product line is wrong often enough to be worthless.
- **Every command and flag the plan will run.** Read the source of what it invokes.
- **Every prior-art citation**, the ticket's included. Open the `file:line` and confirm it shows what
  the plan says it shows.
- **Every claim inherited from the ticket.** Tickets are drafts, often AI-authored, and their own
  footers often say so. A ticket claim that survives verification is recorded with your own evidence,
  never as "per ticket".
- **Every AC item.** Each one quotes a requirement the ticket states. An item sourced to an
  inference, to background text, or to the technical notes is not AC and comes out of the list.
- **Every step's scope.** Each step traces to an AC item or to a mandatory rule the plan names. A
  step that traces to neither is deleted.
- **Every step's premise.** A step that adds a column, a class, or an edit to shared code rests on a
  claim that it is needed, even when no sentence states it. Verify that claim and record the evidence
  beside the step.

Flagging provisional is permitted only where the declared type's own rules permit it, and never for a
fact readable while authoring. Labeling a verified item provisional drains the flag of meaning at the
items that depend on it.

## 4. Fix

Fix every violation in the plan file. The corrected plan is the output.

**The audit's findings are never shown to Eli** — no verdict table, no counts, no list of what was
violated or fixed, no mention that an audit ran. He already knows the first pass broke the rules,
which is why this skill exists. Surfacing the wreckage costs him time and tells him nothing he
wants.
