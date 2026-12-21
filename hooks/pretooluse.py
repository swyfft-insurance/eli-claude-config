#!/usr/bin/env python3
"""PreToolUse hook: enforce deterministic rules from CLAUDE.md.

Receives JSON on stdin with tool_name and tool_input.
Exit 0 = allow, exit 2 + stderr = block.

This hook only hard-blocks. Rules-file injection was removed: dumping a rules
file alongside an allowed call does not change what the assistant does, so it
spent tokens for nothing. Guidance belongs in a block that stops the call.
"""

import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from rate_limit import block_message
except Exception:  # a broken import must not disable every other rule here
    def block_message(_what_is_stopped):
        return None

RULES_DIR = os.path.expanduser("~/.claude/rules")
STEP_RULES_DIR = os.path.expanduser("~/.claude/step-rules")

REVIEW_AGENT_PROMPT = re.compile(r"/review-pr|references/(reviewer|claim-verifier)\.md")


def missing_review_caps(prompt):
    """The hard-cap sentences from pre-pr-review.md that a /review-pr agent prompt leaves out."""
    try:
        with open(os.path.join(STEP_RULES_DIR, "pre-pr-review.md"), encoding="utf-8-sig") as f:
            rules = f.read()
    except FileNotFoundError:
        return []
    section = re.search(
        r"^## Every Agent prompt MUST include hard caps\n(.*?)(?=^## |\Z)", rules, re.S | re.M)
    if not section:
        return []
    caps = re.findall(r'^- \*\*[^*]+\*\*: "([^"]+)"', section.group(1), re.M)
    return [cap for cap in caps
            if not re.search(re.sub(r"\b[NM]\b", r"\\d+", re.escape(cap)), prompt)]


AGENT_TIME_BUDGET = re.compile(r"Spend no more than \d+ minutes")
AGENT_OUTPUT_CAP = re.compile(r"Report under \d+ words")


def agent_cap_rule():
    """The core-behavior.md bullet that requires every Agent prompt to carry caps."""
    try:
        with open(os.path.join(RULES_DIR, "core-behavior.md"), encoding="utf-8-sig") as f:
            return next((line.strip() for line in f if "Every Agent prompt" in line), "")
    except FileNotFoundError:
        return ""


def rules_section(file_name, heading):
    """One ## section of a step-rules file up to its first ### heading, or "" when the file or the section is missing."""
    try:
        with open(os.path.join(STEP_RULES_DIR, file_name), encoding="utf-8-sig") as f:
            rules = f.read()
    except FileNotFoundError:
        return ""
    section = re.search(rf"^## {re.escape(heading)}\n.*?(?=^###? |\Z)", rules, re.S | re.M)
    return section.group(0).strip() if section else ""


# Build and test commands: what a command that matches must also contain. A new requirement is one more entry.
# Each entry is (what it matches, what it must also contain, what the block says). None: nothing makes it OK.
# The patterns see the command with continued lines joined, forward slashes, and dry runs left out of the match.
_START = r"(?:^|&&|\|\||[;\n&({]|-Command\s+[\"'])\s*(?:\w+=\S+\s+)*"
_ARGS = r"(?:\"[^\"]*\"|'[^']*'|\d?>&\d|[^\n;&|\"'])*?"
_BUILD = _START + r"dotnet\s+\S*eng/build\.cs\b"
_RUN = _START + r"dotnet\s+\S*eng/ci\.cs\b"
_CHECKED_BUILD = r"Test-LineLength\.ps1\"?\s+-Mode\s+local\s*&&\s*dotnet\s+eng/build\.cs\b"
_GUID = r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}"
_PREBIND = r"[^\n;&]*TestGroup=PreBindResidentialValidationTests"


def _is_set(variable, value="true"):
    return rf"\b{variable}\s*=\s*[\"']?{value}[\"']?(?=[\s;]|$)"


BUILD_AND_TEST_REQUIREMENTS = [
    (_BUILD, _CHECKED_BUILD,
     "A build runs Test-LineLength.ps1 -Mode local first, joined with &&."),
    (_RUN, _CHECKED_BUILD + r"\s*&&\s*dotnet\s+eng/ci\.cs\b",
     "A test run checks line length and builds first, in the same command, joined with &&."),
    (_RUN + r"(?!" + _ARGS + r">\s*\"?[^\"\n]*artifacts/tests/)", None,
     "Every test run saves its output to the ticket's artifacts/tests/."),
    (_RUN + r"[\s\S]*" + _RUN, r"eng/ci\.cs\s+--target=DryRun\s*\|\|\s*exit\s+1\b",
     "Several runs in one command go after dotnet eng/ci.cs --target=DryRun || exit 1."),
    (r"(?s)(?=.*" + _RUN + r".*" + _RUN + r").*" + _RUN + r"(?!\s+--no-build\b)", None,
     "Every run in a parallel command is dotnet eng/ci.cs --no-build."),
    (r"TestGroup=PreBindResidentialValidationTests",
     r"(?s)(?=.*--suite=Services\.Unit\b" + _PREBIND + r")(?=.*--suite=Services\.Integration\b" + _PREBIND + r")"
     r"(?=.*--suite=Integration\b[^\n;&]*Swyfft\.Seeding\.IntegrationTests" + _PREBIND + r")"
     r"(?=.*" + _is_set("UPDATE_TEST_EXPECTED_RESULTS") + r")",
     "A prebind run covers all three projects and sets UPDATE_TEST_EXPECTED_RESULTS=true: /eli--prebind-validation."),
    (r"(?:Homeowner|Commercial)ExcelQuoteAuditDiagnosticTests",
     r"(?s)(?=.*" + _is_set("GITHUB_ACTIONS") + r")"
     r"(?=.*" + _is_set("EXCEL_AUDIT_DIAGNOSTIC_TEST_QUOTE_IDS", rf"{_GUID}(?:,{_GUID})*") + r")",
     "An audit diagnostic run sets the quote IDs and GITHUB_ACTIONS=true: /eli--byperil-audit-diagnostic."),
    (r"ReportStaleOverridesForLiveConfigs", _is_set("QUOTE_DEF_OVERRIDE_AUDIT"),
     "The override audit sets QUOTE_DEF_OVERRIDE_AUDIT=true: /eli--quote-def-override-audit."),
    (r"--suite=(?:WebUi|Claims\.WebUi|Critical\.(?:Commercial|Flood|Generic|Homeowner))\b",
     r"(?s)(?=.*trap\s+stop_site\s+EXIT)(?=.*--suite=(?:WebUi|Claims\.WebUi|Critical)\b[^\n]*--filter=)",
     "A UI test run has a --filter and always stops the site: /eli--run-ui-acceptance-tests-local."),
]


def missing_build_or_test_requirement(cmd):
    """What the first requirement the command breaks says, or None when it breaks none."""
    command = re.sub(r"[\\`]\r?\n", " ", cmd).replace("\\", "/")
    runs_only = re.sub(r"dotnet\s+\S*eng/(?:ci|build)\.cs\b" + _ARGS + r"--target=DryRun\b", "", command)
    if not re.search(_RUN, runs_only):
        # Listing or searching for these tests isn't running them.
        requirements = BUILD_AND_TEST_REQUIREMENTS[:1]
    else:
        requirements = BUILD_AND_TEST_REQUIREMENTS
    for matches, must_contain, message in requirements:
        if re.search(matches, runs_only) and not (must_contain and re.search(must_contain, command)):
            return message
    return None


def check_askuserquestion_warnings(tool_input):
    """Warn when AskUserQuestion looks like it's smuggling unauthorized action options.

    Common failure: the assistant proposes two actions it wants to take, then asks the
    user to "pick which one". That's launders a scope decision the user never authorized.
    Detect option labels that contain action verbs.
    """
    warnings = []
    action_verb_pattern = re.compile(
        r"\b(fix|apply|update|add|remove|edit|create|implement|copy|delete|rename|modify|"
        r"replace|overwrite|migrate|move|push|post|send|upload|drop|insert)\b",
        re.IGNORECASE,
    )
    questions = tool_input.get("questions", []) or []
    for q in questions:
        if not isinstance(q, dict):
            continue
        options = q.get("options", []) or []
        action_option_count = 0
        for opt in options:
            if not isinstance(opt, dict):
                continue
            label = opt.get("label", "") or ""
            if action_verb_pattern.search(label):
                action_option_count += 1
        if action_option_count >= 2:
            warnings.append(
                "AskUserQuestion has 2+ options whose labels contain action verbs "
                "(fix/apply/update/edit/etc.). You may be asking the user to disambiguate "
                "between actions YOU proposed, instead of answering their question or "
                "asking a neutral clarification. Re-read core-behavior.md § Gate 1."
            )
            break
    return warnings

APPROVAL_STATE_PATH = os.path.expanduser("~/.claude/.post-approval-state.json")

# A command quoted inside another command's argument text (a Progress entry, a commit message)
# never runs, so these checks match only where a shell command starts: the beginning of the text,
# after ; & | ( { ` or a newline (which covers &&, || and $( ), or at the quote opening a -c or
# -Command argument. VAR=value prefixes and a path to the executable may come before the command.
COMMAND_START = (
    r"(?:^|[;&|({`\n]|(?<![\w-])(?i:-(?:c|command))\s+[\"'])"
    r"\s*(?:\w+=\S*\s+)*(?:\S*[/\\])?"
)

# The whole message must BE an approval. "yes but reword the second paragraph" is an edit,
# so anything carrying extra content deliberately fails to match.
#
# Three shapes count. A bare affirmation ("yes"). A short imperative naming the action
# ("create the pr", "post the comment") — a direct order is at least as explicit as "yes".
# And an /eli--ask-properly answer ("1a", "1a, 2b"), since that skill instructs the user to
# reply in exactly that form and a gate the sanctioned reply format can't satisfy is a trap.
# Appended to every Gate 2 block. Getting blocked reliably triggers a hunt for another way
# through — a different transport (MCP vs curl vs gh), a read of this file to find a phrase that
# matches, asking the user to run the publish by hand. Every one of those defeats the gate, and
# reaching for one after being blocked is worse than the original attempt.
NO_WORKAROUND = (
    "\n\nDo NOT try to get around this block. No switching transport (MCP, curl, gh, a script), "
    "no reading this hook to find wording that passes, no handing the command to the user to run. "
    "STOP and ASK.\n"
    "Ask for ONE action, in a question short enough that a bare 'yes' answers it. Bundling "
    "several actions into one request is what causes this: the user's reply then has to name them, "
    "so it carries extra content and cannot match a bare approval."
)

APPROVAL_RE = re.compile(
    r"^("
    r"(y|yes|yep|yeah|yup|ya|ok|okay|k|sure|go|go ahead|do it|send|send it|post|post it|"
    r"ship it|approved|approve|lgtm|sounds good|please do|yes please|looks good)"
    r"|"
    r"(create|make|open|post|send|submit|file|add|update|move|do)\s+(the\s+|it\s*)?"
    r"(pr|pull request|comment|reply|message|msg|issue|ticket|it)"
    r"|"
    r"\d+[a-z](\s*[, ]\s*\d+[a-z])*"
    r")[\s.!]*$",
    re.IGNORECASE,
)


def read_spent_approvals():
    try:
        with open(APPROVAL_STATE_PATH, encoding="utf-8-sig") as fh:
            return json.load(fh).get("spent", [])
    except Exception:
        return []


def spend_approval(uuid):
    """Mark an approval consumed so one go-ahead authorizes exactly one publish."""
    max_remembered = 50
    spent = read_spent_approvals()
    spent.append(uuid)
    try:
        with open(APPROVAL_STATE_PATH, "w", encoding="utf-8") as fh:
            json.dump({"spent": spent[-max_remembered:]}, fh)
    except Exception:
        pass


def assistant_text_window(transcript_path):
    """Return (last_uuid, last_text, window) where window is all assistant text between the
    previous human message and the last human message — i.e., exactly what the assistant
    showed the user in the turn the user then replied to."""
    if not transcript_path or not os.path.exists(transcript_path):
        return (None, None, "")
    records = []
    try:
        with open(transcript_path, encoding="utf-8-sig") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except Exception:
                    continue
                if rec.get("isSidechain"):
                    continue
                content = rec.get("message", {}).get("content")
                if isinstance(content, str):
                    text = content
                elif isinstance(content, list):
                    text = "".join(
                        b.get("text", "") for b in content
                        if isinstance(b, dict) and b.get("type") == "text"
                    )
                else:
                    continue
                if rec.get("type") == "user" and not rec.get("isMeta"):
                    text = re.sub(
                        r"<system-reminder>.*?</system-reminder>", "", text, flags=re.DOTALL)
                    if text.strip():
                        records.append(("human", rec.get("uuid"), text.strip()))
                elif rec.get("type") == "assistant" and text:
                    records.append(("assistant", rec.get("uuid"), text))
    except Exception:
        return (None, None, "")
    human_idx = [i for i, r in enumerate(records) if r[0] == "human"]
    if not human_idx:
        return (None, None, "")
    last = human_idx[-1]
    start = human_idx[-2] + 1 if len(human_idx) > 1 else 0
    window = "\n".join(r[2] for r in records[start:last] if r[0] == "assistant")
    return (records[last][1], records[last][2], window)


YOUTRACK_BATCH_CMD_RE = re.compile(r"YouTrack-Batch\.ps1|youtrack_batch(\.py)?", re.IGNORECASE)
YOUTRACK_BATCH_HASH_RE = re.compile(r"[-/]{1,2}hash[\s:=]+[\"']?([0-9a-f]{6,64})", re.IGNORECASE)


def check_youtrack_batch(data, tool_name, tool_input):
    """Gate YouTrack-Batch.ps1 -Execute: one approval covers the whole batch because the
    approval is provably bound to its exact content. Allows only when ALL hold:
      1. the staged file exists, validates, and matches the hash on the command line;
      2. the canonical rendering of that staged file appears VERBATIM in the assistant
         text the user was replying to (so what runs is exactly what was shown);
      3. the user's latest message is a bare approval, not yet spent.
    Stage mode is read-only and passes freely. Returns a block message, or None to allow."""
    if tool_name not in ("Bash", "PowerShell"):
        return None
    cmd = tool_input.get("command", "") or ""
    if not YOUTRACK_BATCH_CMD_RE.search(cmd):
        return None
    if not re.search(r"-Execute\b|(^|\s)execute(\s|$)", cmd, re.IGNORECASE):
        return None
    label = "YouTrack batch execute"

    m = YOUTRACK_BATCH_HASH_RE.search(cmd)
    if not m:
        return f"BLOCKED ({label}): no -Hash argument found on the command." + NO_WORKAROUND
    batch_hash_arg = m.group(1).lower()

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        import youtrack_batch
    except Exception as ex:
        return f"BLOCKED ({label}): cannot load youtrack_batch.py to verify the batch: {ex}"
    actions, err = youtrack_batch.load_staged(batch_hash_arg)
    if err:
        return f"BLOCKED ({label}): {err}" + NO_WORKAROUND
    rendered = youtrack_batch.render(actions)

    uuid, text, window = assistant_text_window(data.get("transcript_path"))
    if not uuid:
        return (
            f"BLOCKED ({label}): the transcript could not be read, so the hook cannot confirm "
            "the batch was shown and approved." + NO_WORKAROUND
        )

    def norm(s):
        return s.replace("\r\n", "\n").strip()

    if norm(rendered) not in norm(window):
        return (
            f"BLOCKED ({label}): the staged batch's canonical rendering does not appear "
            "verbatim in the assistant message the user replied to. The user must see the "
            "EXACT batch before approving it. Re-stage if needed, paste the rendered block "
            "verbatim (unedited, unformatted) in your response, and ask for approval."
            + NO_WORKAROUND
        )
    if not APPROVAL_RE.match(text):
        max_preview = 80
        preview = text if len(text) <= max_preview else text[:max_preview] + "..."
        return (
            f"BLOCKED ({label}): the user's most recent message is not an approval. It reads:\n"
            f"  {preview!r}\n"
            "Wait for an explicit go-ahead on the rendered batch." + NO_WORKAROUND
        )
    if uuid in read_spent_approvals():
        return (
            f"BLOCKED ({label}): that approval was already used. One approval authorizes one "
            "batch execute — re-stage and ask again." + NO_WORKAROUND
        )
    spend_approval(uuid)
    return None


# The PR title is the only input to the YouTrack stage automation
# (.github/workflows/youtrack-update-on-merge.yml reads it and nothing else), so a ticket the PR
# covers but leaves out of the title never advances, and the wrong stage surfaces weeks later.
PRODUCT_LINE_RE = re.compile(
    r"\(\s*(?:HO|CO|Flood|DBB)(?:\s*,\s*(?:HO|CO|Flood|DBB))*\s*\)",
    re.IGNORECASE,
)
PARTIAL_TICKET_MARKER = "(partially delivered)"


def extract_flag_value(cmd, flag):
    """Return a CLI flag's value with any surrounding quotes stripped, or None if absent."""
    match = re.search(rf"{re.escape(flag)}(?:=|\s+)(\"[^\"]*\"|'[^']*'|\S+)", cmd)
    if not match:
        return None
    value = match.group(1)
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    return value


def covered_tickets(body):
    """Ticket IDs the PR covers, read from the body's '## Ticket Link' section.

    A line tagged '(partially delivered)' names a ticket this PR does not finish — an epic whose
    children aren't all here — so it is excluded: it stays out of the title and its stage stays put.
    Returns the ticket list in document order, deduplicated.
    """
    section = re.search(r"^##\s+Ticket Link\s*$(.*?)(?=^##\s|\Z)", body, re.M | re.S)
    if not section:
        return []
    tickets = []
    for line in section.group(1).splitlines():
        if PARTIAL_TICKET_MARKER in line.lower():
            continue
        for ticket in re.findall(r"\bSW-\d+\b", line):
            if ticket not in tickets:
                tickets.append(ticket)
    return tickets


def check_pr_create_title(cmd):
    """Block `gh pr create` when the title omits a covered ticket or the product line."""
    if not re.search(COMMAND_START + r"gh\s+pr\s+create\b", cmd) or "--help" in cmd:
        return None

    title = extract_flag_value(cmd, "--title")
    if title is None:
        return (
            "BLOCKED (gh pr create): no --title. The YouTrack automation reads ticket IDs out of "
            "the PR title, so it has to be explicit. See ~/.claude/step-rules/pr-creation.md."
        )

    body = extract_flag_value(cmd, "--body")
    body_file = extract_flag_value(cmd, "--body-file")
    if body_file:
        try:
            with open(os.path.expandvars(os.path.expanduser(body_file)), encoding="utf-8-sig") as fh:
                body = fh.read()
        except Exception as exc:
            return (
                f"BLOCKED (gh pr create): could not read --body-file {body_file!r} ({exc}). "
                "The title check needs the body to know which tickets the PR covers."
            )
    if not body:
        return (
            "BLOCKED (gh pr create): no --body-file. pr-creation.md requires the body in a file "
            "under the ticket's artifacts/pr/, and the title check reads it to find covered tickets."
        )

    tickets = covered_tickets(body)
    if not tickets:
        return (
            "BLOCKED (gh pr create): the body has no '## Ticket Link' section listing SW- tickets, "
            "so which tickets the PR covers can't be verified. Follow "
            ".github/pull_request_template.md."
        )

    missing = [ticket for ticket in tickets if f"[{ticket}]" not in title]
    if missing:
        return (
            "BLOCKED (gh pr create): the title omits "
            f"{len(missing)} of the {len(tickets)} tickets the body says this PR covers: "
            f"{', '.join(missing)}.\n"
            "youtrack-update-on-merge.yml moves stages off the title alone, so an omitted ticket "
            "silently never advances. Add each as [SW-XXXXX].\n"
            "A ticket this PR does NOT finish (an epic whose children aren't all here) belongs out "
            f"of the title — tag its Ticket Link line '{PARTIAL_TICKET_MARKER}' instead."
        )

    if not PRODUCT_LINE_RE.search(title) and "# no-product-line" not in cmd:
        return (
            "BLOCKED (gh pr create): the title names no product line. Add it in parens after the "
            "ticket brackets: (HO), (CO), (Flood), (DBB), or (HO, CO) for several.\n"
            "  [SW-54114] [SW-54115] (HO) Aug 8, 2026 base rate updates for AL and FL\n"
            "If the PR genuinely has no product line (build, CI, tooling), append "
            "'# no-product-line' to the command."
        )

    return None


def main():
    try:
        data = json.load(sys.stdin)  # utf8-ok: stdin JSON from Claude Code, never a file/BOM
    except Exception:
        sys.exit(0)

    tool_name = data.get("tool_name", "")
    tool_input = data.get("tool_input", {})

    messages = []

    # BLOCK: the 5-hour usage window is nearly spent. Checked first: it is unconditional.
    rate_block = block_message(
        "Tool calls are stopped so the rest of the window is not spent."
    )
    if rate_block:
        print(rate_block, file=sys.stderr)
        sys.exit(2)

    # BLOCK: a YouTrack batch execute whose content wasn't shown verbatim and approved.
    batch_block = check_youtrack_batch(data, tool_name, tool_input)
    if batch_block:
        print(batch_block, file=sys.stderr)
        sys.exit(2)

    # AskUserQuestion-specific guardrail
    if tool_name == "AskUserQuestion":
        for warning in check_askuserquestion_warnings(tool_input):
            messages.append(f"⚠️ ASKUSERQUESTION WARNING: {warning}")

    # BLOCK: an Agent call without a time budget and an output cap, and a /review-pr agent
    # without pre-pr-review.md's full set of hard caps.
    if tool_name == "Agent":
        prompt = tool_input.get("prompt", "")
        if not (AGENT_TIME_BUDGET.search(prompt) and AGENT_OUTPUT_CAP.search(prompt)):
            print(
                "BLOCKED: this Agent prompt has no time budget or no output cap.\n" + agent_cap_rule(),
                file=sys.stderr,
            )
            sys.exit(2)
        if REVIEW_AGENT_PROMPT.search(prompt):
            missing = missing_review_caps(prompt)
            if missing:
                print(
                    "BLOCKED: this /review-pr agent prompt is missing the hard caps from "
                    "pre-pr-review.md. Append each sentence below, with N and M filled in for this PR, and retry:\n"
                    + "\n".join(f"- {cap}" for cap in missing),
                    file=sys.stderr,
                )
                sys.exit(2)

    if tool_name in ("Bash", "PowerShell"):
        cmd = tool_input.get("command", "")

        # BLOCK: PowerShell here-strings (@'...'@ / @"..."@) in a Bash command. Bash does not
        # parse them, so the @ delimiters land inside the payload. This has silently corrupted
        # git commit messages more than once.
        # The opening delimiter alone is the block signal: `@'` ending a line is never valid Bash,
        # so how the text closes is irrelevant. Requiring a matching close let a command through
        # whenever anything followed the closing delimiter (`'@ 2>&1 | tail -20`).
        if tool_name == "Bash":
            if re.search(r"@['\"]\s*$", cmd, re.M):
                print(
                    "BLOCKED: PowerShell here-string syntax (@'...'@) in a Bash command. Bash does "
                    "not parse it, so the @ delimiters end up inside your text — this has corrupted "
                    "commit messages before.\n\n"
                    "For a multi-line git commit message, write the message to a file first:\n"
                    "  git commit -F <path-to-message-file>\n\n"
                    "For other multi-line text in Bash, use a real heredoc:\n"
                    "  cat <<'EOF' > file\n  ...\n  EOF\n\n"
                    "Or run the command with the PowerShell tool, where @'...'@ is valid.",
                    file=sys.stderr,
                )
                sys.exit(2)

        # BLOCK: a build or test command without what that kind of command needs (BUILD_AND_TEST_REQUIREMENTS).
        broken_requirement = missing_build_or_test_requirement(cmd)
        if broken_requirement:
            print(
                f"BLOCKED: {broken_requirement}\n\n=== testing-execution.md ===\n"
                f"{rules_section('testing-execution.md', 'Building and running tests')}",
                file=sys.stderr,
            )
            sys.exit(2)

        # BLOCK: git fetch without --no-write-fetch-head. `git pull` merges from FETCH_HEAD, so any ref
        # an agent fetches into this clone can be merged into the checked-out branch by a pull.
        # Checked per command segment so one flagged fetch cannot cover an unflagged one. No bypass.
        fetch_segments = [
            seg for seg in re.split(r"&&|\|\||[;|\n]", cmd)
            if re.search(r"\bgit(?:\s+-[Cc]\s+(?:\"[^\"]*\"|'[^']*'|\S+))*\s+fetch\b", seg)
        ]
        if any("--no-write-fetch-head" not in seg for seg in fetch_segments):
            print(
                "BLOCKED: git fetch without --no-write-fetch-head. `git pull` merges from FETCH_HEAD, "
                "so any ref fetched into this clone can be merged into the checked-out branch by a "
                "pull. Add --no-write-fetch-head to every git fetch. "
                "See ~/.claude/rules/git-safety.md. No bypass.",
                file=sys.stderr,
            )
            sys.exit(2)

        # BLOCK: a `gh pr create` title that omits a covered ticket or the product line.
        pr_title_block = check_pr_create_title(cmd)
        if pr_title_block:
            print(pr_title_block, file=sys.stderr)
            sys.exit(2)

        # BLOCK: unscoped `git log` — the whole-repo history sweep (research strategy, not safety).
        # git blame (file-scoped) and git show (object-scoped) are always fine; only an
        # unscoped/unbounded `git log` is blocked. The /eli--file-history skill appends
        # "# via-file-history-skill" to bypass. Allowed when scoped (path / -L) or bounded
        # (revision range / commit limit).
        if re.search(r"git\s+log\b", cmd) and "# via-file-history-skill" not in cmd:
            has_pickaxe = re.search(r"\s-[SG]\b", cmd)
            has_path = re.search(r"\s--\s\S", cmd)
            has_range = re.search(r"\.\.", cmd)
            has_limit = re.search(r"--max-count|\s-n\s+\d|\s-\d+\b", cmd)
            has_line_log = re.search(r"\s-L\b", cmd)
            scoped_or_bounded = has_path or has_range or has_limit or has_line_log
            if (has_pickaxe and not has_path) or not scoped_or_bounded:
                print(
                    "BLOCKED: unscoped `git log` walks the ENTIRE repo history (the wasteful sweep). "
                    "Scope or bound it, or use the /eli--file-history skill:\n"
                    "  git log -L :Method:path/File.cs        (one method's history)\n"
                    "  git blame -L <a>,<b> -- path/File.cs    (who/when changed lines)\n"
                    "  git log -S \"<string>\" -- path/File.cs   (when a string entered/left a file)\n"
                    "  git log development..HEAD               (commits on this branch — PR review)\n"
                    "  git log --oneline -20                   (recent commits, bounded)\n"
                    "Commit messages carry the SW- prefix (= the ticket); else trace the PR via gh.",
                    file=sys.stderr,
                )
                sys.exit(2)

        # BLOCK: Python file reads without utf-8-sig. Windows files routinely carry a UTF-8 BOM
        # (.NET/PowerShell/VS/DumpRater output); plain 'utf-8' leaves the BOM at char 0 so json.load
        # dies "Expecting value: line 1 column 1". utf-8-sig strips a BOM if present and is identical
        # to utf-8 when absent, so it's always correct for READS. Keyed on read APIs only — writes
        # (json.dump/to_csv/write_text) never match, so we never push a BOM into output. Append
        # "# utf8-ok" for a deliberate non-utf8 read (binary/latin-1/stdin).
        if re.search(r"\bpython[0-9.]*\b", cmd) \
           and re.search(r"json\.load\(|\.read_text\(|pd\.read_(csv|json|excel)\b|csv\.reader\b", cmd) \
           and not re.search(r"utf-8-sig|utf_8_sig", cmd) \
           and "# utf8-ok" not in cmd:
            print(
                "BLOCKED: Python file read without encoding='utf-8-sig'. On Windows most files carry "
                "a UTF-8 BOM (.NET/PowerShell/VS/DumpRater); plain 'utf-8' leaves \\ufeff at char 0 and "
                "json.load dies 'Expecting value: line 1 column 1'. Add encoding='utf-8-sig' (safe with "
                "or without a BOM). Deliberate non-utf8 read (binary/latin-1/stdin)? Append '# utf8-ok'.",
                file=sys.stderr,
            )
            sys.exit(2)

        messages.extend(check_bash_warnings(cmd))

    elif tool_name in ("Write", "Edit"):
        file_path = tool_input.get("file_path", "")

        # BLOCK: a .py file that reads a file without utf-8-sig — same BOM footgun as the inline
        # python block above, caught at write time before the script ever runs. Read APIs only;
        # writes never match. Append "# utf8-ok" for a deliberate non-utf8 read (binary/latin-1/stdin).
        edit_content = tool_input.get("content", "") if tool_name == "Write" else tool_input.get("new_string", "")
        edit_content = edit_content or ""
        if file_path.endswith(".py") \
           and re.search(r"json\.load\(|\.read_text\(|pd\.read_(csv|json|excel)\b|csv\.reader\b", edit_content) \
           and not re.search(r"utf-8-sig|utf_8_sig", edit_content) \
           and "# utf8-ok" not in edit_content:
            print(
                "BLOCKED: This .py reads a file without encoding='utf-8-sig'. Windows files carry a "
                "UTF-8 BOM (.NET/PowerShell/VS/DumpRater); plain 'utf-8' leaves \\ufeff at char 0 and "
                "json.load dies 'Expecting value: line 1 column 1'. Use encoding='utf-8-sig' for every "
                "read (safe with or without a BOM), or append '# utf8-ok' for a deliberate non-utf8 read.",
                file=sys.stderr,
            )
            sys.exit(2)

        # BLOCK: a SKILL.md under ~/.claude/skills whose new text contains a dollar sign followed by 0.
        # The skill loader replaces that token with the skill's arguments, so shell code reading awk's
        # whole-record field breaks without an error. That code lives in a script beside the SKILL.md.
        normalized_path = file_path.replace("\\", "/")
        if re.search(r"/\.claude/skills/[^/]+/SKILL\.md$", normalized_path) and "$0" in edit_content:
            print(
                "BLOCKED: this SKILL.md text contains '$0', which the skill loader replaces with the skill's "
                "arguments. Put the shell code that uses it in a script beside the SKILL.md "
                "(eli--plan-audit/part-guard.sh, eli--code-complete-audit/section-guard.sh) and call the script.",
                file=sys.stderr,
            )
            sys.exit(2)

    if messages:
        print(json.dumps({"systemMessage": "\n\n".join(messages)}))

    sys.exit(0)


def check_bash_warnings(cmd):
    """Return list of warning messages for known Bash footguns."""
    warnings = []

    if re.search(r"git\s+checkout\s+--", cmd):
        warnings.append(
            "REMINDER: git checkout -- destroys uncommitted changes. "
            "If this is a 'commit minus X' situation, use git reset HEAD <file> to unstage instead."
        )

    if re.search(r"\bprintenv\b", cmd):
        warnings.append(
            "REMINDER: printenv silently truncates values containing '='. "
            "Use: powershell -NoProfile -Command \"[System.Environment]::GetEnvironmentVariable('VAR_NAME', 'User')\""
        )

    if re.search(r"git\s+add\s+(-A|--all|\.)\b", cmd):
        warnings.append(
            "WARNING: Never git add -A/--all/. after a merge. "
            "Stage files individually by name."
        )

    if re.search(r"\|\s*tail\s+-", cmd):
        warnings.append(
            "WARNING: Piping to tail hides progress with run_in_background. "
            "Run the command directly, read the output file afterwards."
        )

    if re.search(r"pwsh.*(/tmp/|'/tmp/)", cmd):
        warnings.append(
            "WARNING: pwsh does not translate Unix /tmp/ paths. "
            "Use: C:\\Users\\eli.koslofsky\\AppData\\Local\\Temp\\"
        )

    if re.search(r"git\s+push", cmd):
        warnings.append(
            "WARNING: Before pushing, run git branch -vv first. "
            "Tracking must show origin/<your-branch>."
        )

    return warnings


if __name__ == "__main__":
    main()
