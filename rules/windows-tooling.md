---
audited-by: []
---

# Windows / Tooling

## The Bash tool is denied

`"Bash"` in `permissions.deny` in `~/.claude/settings.json` blocks the whole Bash tool, so every command runs through the PowerShell tool. This machine runs Windows, and Git Bash is here only because Git for Windows installs it. Commands, scripts and examples in rules and skills are PowerShell, and a new script is a `.ps1`.

## Background commands

- Never pipe a background command through `tail` or `Select-Object -Last`. Both buffer everything and hide progress.

## pwsh paths

- pwsh doesn't translate Unix paths. Give it Windows paths, and put work product in the ticket's artifacts, not Temp.
