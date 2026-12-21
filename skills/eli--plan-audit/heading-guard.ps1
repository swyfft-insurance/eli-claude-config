#Requires -Version 7
# Prints a MISSING line for each heading of a rules file that the plan audit table never names.
# Usage: heading-guard.ps1 <ticket-folder> <rules file>
param(
    [Parameter(Mandatory)][string] $TicketFolder,
    [Parameter(Mandatory)][string] $RulesFile
)

$audit = Get-Content -LiteralPath "$HOME/.claude/tickets/$TicketFolder/artifacts/plan-audit.md" -Raw
Select-String -LiteralPath $RulesFile -Pattern '^##+ ' | ForEach-Object { $_.Line -replace '^##+ ', '' } |
    Where-Object { -not $audit.Contains($_) } | ForEach-Object { "MISSING: $RulesFile :: $_" }
