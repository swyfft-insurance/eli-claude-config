---
name: eli--search-logs
description: Search SolarWinds Observability logs through Search-SolarWinds.ps1, saving every result to the ticket's artifacts. Use for every SolarWinds log search, such as tracing a quote ID or running a ticket's log query.
---

# Search SolarWinds Logs

## Required Arguments

The user must provide:
- **Search terms** — either directly, or a YouTrack ticket ID (from which you extract the SolarWinds query field)
- **Date or date range** — a single day or start/end range

## Rules

1. **No guessing search terms.** Terms must come from: the ticket, the C# code that writes the log, or the user. If you don't have terms, ask. Never try variations.
2. **Draft the query before executing.** Show the user the exact `Filter`, `StartDate`, `EndDate` (and `PageSize` when not the default) and wait for approval.
3. **Do not use the MCP tool or curl directly.** Always use the PowerShell script.
4. **A multi-word filter matches the words in any order, not as a phrase.** For a phrase, the filter's value must include the double quotes themselves (`"Invalid value for PolicyNumber"`) so they reach the API.

## Execution

After the user approves the query, run:

```
pwsh -NoProfile -File "$HOME/.claude/scripts/Search-SolarWinds.ps1" -TicketFolder "<SW-XXXXX-title>" -Filter "SEARCH_TERMS" -StartDate "YYYY-MM-DD" -EndDate "YYYY-MM-DD"
```

The script:
- Splits ranges into single-day chunks (the API returns empty on wide ranges)
- Paginates through all results per day
- Writes all logs to a file in the ticket's `artifacts/solarwinds/` area (`~/.claude/tickets/<TicketFolder>/artifacts/solarwinds/`)
- Writes each day's records to `days/<yyyy-MM-dd>.jsonl` and a line to `progress.txt` (day, log count, finish time) in that folder the moment the day finishes. The console prints only its header until every day is done.
- To check a running search, read `progress.txt`, never the console output.
- Prints a per-day summary to the console

## After Execution

1. **A zero is checked before it is reported.** If the filter should have matched a record already known to exist (on disk, in the ticket, or found by an earlier search), zero means the search is wrong. Stop and report the search as defective, never the zero as a finding.
2. Read the output file to answer the user's question
3. Report: how many logs found, which days, and the key content
4. Do NOT summarize or paraphrase log messages — show exact quotes
