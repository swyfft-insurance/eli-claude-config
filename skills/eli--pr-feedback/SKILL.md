---
name: eli--pr-feedback
description: Address reviewer feedback on my PRs. Use when you need to reply to or resolve PR review comments. Raw gh api reply/resolve calls are blocked, so this skill is the only path.
---

# Address PR Feedback

Every review comment, from a person or a bot (Copilot, Claude), is a claim about the PR. This skill decides which claims hold up, brings Eli one thread at a time with its verdict and reply, makes the fixes he picks, and replies to every thread, resolving each one its reply settles.

## Arguments

PR number (`/eli--pr-feedback 19821`). With none, use the current branch's PR without asking:

```powershell
gh pr view --json number --jq .number > "$HOME/.claude/tickets/<ticket-folder>/artifacts/pr/pr-number.txt"
```

Ask only when that errors or returns more than one PR.

Every command in this skill saves its output in the ticket's `artifacts/pr/`, and the skill acts on that file, never the console (`meta.md` § "A skill's output is a file, and whatever uses it reads the file").

## Steps

### 1. Fetch

```powershell
python ~/.claude/scripts/pr-feedback.py fetch <PR#> > "$HOME/.claude/tickets/<ticket-folder>/artifacts/pr/feedback-<yyyyMMdd-HHmmss>.json"
```

Timeout 30000ms. Read that file. The JSON has `unresolvedThreads` (inline threads, attached to lines) and `reviews` (top-level review bodies). A Copilot review's body is out of scope (`~/.claude/step-rules/pr-mine-address-feedback.md` § "Copilot reviews: inline comments only").

### 2. Research

Finish this for every comment before forming any verdict or recommendation. A recommendation is a claim about the code and needs the same evidence. There is no time pressure: never shortcut a step to get a thread off the list.

Once per PR:
- **The ticket, from the source.** Read every YouTrack ticket in the PR with `/eli--read-ticket`: the description, all comments, and any ticket it was scoped from. The ticket is the authority on what the change is for and what it guarantees. A plan, a summary or memory never stands in for it.
- **The plan**, when the ticket folder has one: its scope, its decisions in Eli's words, and the paths its tests cover. A comment the plan already decided is answered with the plan's reason.
- **The diff, fresh.** `/eli--diff branch`, every hand-written file's hunks. Skip generated files (captured-assert expected-result files, `*Designer.cs`, `*_Generated.cs`, LFS-pointer binaries) unless a comment targets one. A `--stat` list or an earlier read is not the diff.

Per comment:
- **The code.** The method the comment points at, its callers and its callees, read now. Every assertion about the code rests on lines just read.
- **The governing docs.** The `CLAUDE.md`/`AGENTS.md` and `.claude/rules/*.md` for the touched subsystem, found through the root `CLAUDE.md` tables. Reading a diff doesn't load path-scoped rules, so open them.
- **Every factual claim**, the reviewer's and your own, checked against code or a doc (§ "Claims").
- **Suggested alternatives**, evaluated against the real code.

### 3. Verdict

Sort each comment first:
- **Asks for nothing** (`pr-mine-address-feedback.md` § "A review comment is not automatically a request"): an inline thread gets a reply and is resolved. A top-level review gets no reply (step 4).
- **A question**: answered in its reply from the research. A question that proposes a change ("should this also handle Y?") is a requested change and gets a verdict.
- **A claim about wording, docs, naming, tests or style**: actionable when it is true, the diff adds or changes what it's about, and it has an Impact (`~/.claude/step-rules/review-findings.md`).
- **A claim that the code does the wrong thing**: judge it by `~/.claude/step-rules/review-findings.md`. It is actionable only when all five answers hold, each with its evidence.
- **Every verdict weighs how cheap the request is** (`pr-mine-address-feedback.md` § "Every verdict weighs how cheap the request is").

A comment that fails is not actionable. On an inline thread, its reply says what failed and why, and the thread is resolved.

### 4. Present one thread at a time

Re-read this file before each message in this step. The shape decays within a few messages otherwise.

One inline thread per message: the actionable threads first, then the rest, each group in fetch order. Never list the threads, never put two threads in one message, and never preview the next thread or say how many remain. After the closing question, stop. Waiting means emitting nothing.

A top-level review is presented only for its actionable points and its questions, after the inline threads, in its own message, the same way. A review that asks for nothing is never presented and gets no reply. A Copilot review's body is out of scope (step 1).

Each message contains, and contains only:
1. **Header:** `<file>:<line>` (@reviewer) for an inline thread or `Review` (@reviewer) for a top-level review, plus "(reviewer replied)" when the thread has replies.
2. **The commented lines** (inline threads only), verbatim, in a code block.
3. **The comment's tldr:** what the reviewer says or asks, in one or two sentences, plus one line for each other reply on the thread.
4. **Strongest case for the comment** (actionable only): one sentence stating the concern at full strength, as if you agreed with it.
5. **Verdict:** the step 3 answer in one or two sentences, with evidence. A not-actionable verdict names the answer that failed. When the reviewer's mechanism holds, the same sentence concedes that it holds in theory and turns on "but": "Not actionable: the mechanism holds in theory, but it fails <answer>." Never write a bare "the mechanism holds", which reads as conceding the finding. The mechanism holds only when the code does what the reviewer says and would cause the problem if the scenario came up, so the comment fails only Likelihood or Scope. When the code doesn't do what the reviewer says, the comment fails Problem or Proof, and the verdict concedes nothing.
6. **Options** (actionable only): a lettered list of genuinely plausible choices, each saying what it changes.
7. **Recommendation** (actionable only): your pick and a one-sentence reason.
8. **The reply:** the exact text to post, for the recommended option, or otherwise the only reply (step 5).
9. **One closing question.** Actionable: which option. Otherwise: "Post this reply and resolve the thread? (y/n)", or "Post this reply? (y/n)" for a top-level review or a reply that leaves the discussion open.

The decision is Eli's: recommend, never decide. He answers with one token (`a`, or `y`).

### 5. Writing a reply

- A fix made the way the reviewer proposed is one word: "Done." A fix that meets the ask another way than the reviewer proposed says how, in a sentence or two.
- A decline, disagreement, correction or answer is a sentence or two per point, citing evidence (`comments-docs-and-external-writing.md` § "PR review prose: the shortest thing that lands the point").
- A not-actionable reply says what failed.
- A top-level reply opens by tagging the reviewer (`Responding to @ehrenw's review:`) and quotes each point it answers. An inline reply quotes only the sub-part it answers, if any.
- Never tag copilot (`pr-mine-address-feedback.md` § "Never tag copilot; post only what was approved, byte for byte").

### 6. After each answer

- **A reply with no code change:** post it byte for byte, and resolve its thread if the reply settles it, then present the next thread.
- **A reply that describes a fix:** hold it, and present the next thread. It posts in step 7, after the push (`pr-mine-address-feedback.md` § "Order of operations: push before replying").
- **An edit or a different pick:** re-present that thread whole and wait again.

```powershell
python ~/.claude/scripts/pr-feedback.py reply <PR#> <comment-database-id> "<approved reply body>"
python ~/.claude/scripts/pr-feedback.py resolve <thread-graphql-id>
python ~/.claude/scripts/pr-feedback.py review-reply <PR#> "<approved reply body>"
```

`review-reply` posts a top-level review's reply on the conversation tab.

### 7. Fix, push, then post the held replies

After the last thread, when any pick needs a fix:
1. Make every chosen fix. Each is the minimum change that resolves its comment (`pr-mine-address-feedback.md` § "A feedback fix is the minimum change that resolves the comment").
2. Build, and run the tests the fixes affect.
3. Ask once to commit and push (`~/.claude/rules/git-safety.md`). Commit, push and confirm the push. A rejected push stops the skill, and nothing more is posted.
4. Post each held reply byte for byte, and resolve its thread.

### 8. The PR description

Apply `pr-mine-address-feedback.md` § "The PR description is a snapshot of the PR as opened" to the fixes. Draft an `### After review` bullet only for a fix that meets that bar.

### 9. Re-request review

Copilot is never re-requested and never named in this question (`pr-mine-address-feedback.md` § "Never re-request a review from Copilot"). When no human reviewer qualifies, skip this step without mentioning it.

After every thread is answered, ask one y/n naming each human reviewer whose comments were addressed and whose latest review is not an approval. On "y", run `python ~/.claude/scripts/pr-feedback.py rerequest <PR#> <login>` for each.

## Claims

- **Disagreement rests on verified facts.** A structural absolute ("can't happen", "impossible", "only ever", "by construction", "guaranteed") needs the mechanism that enforces it: a compile error, a type constraint, an exhaustive switch, a guard clause, a DB constraint. A verdict that fails Likelihood names what makes it so: the code, config or data as it will stand once this PR ships.

## Reviewer shorthand

- **"IB"** is Konstantin's (`kkkmail`) shorthand for "Iron Blockhead", the AI coding agent. A comment headed "For IB:" is a reviewer's request like any other, triaged the same way, and the decision is Eli's.
