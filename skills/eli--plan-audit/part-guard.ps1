#Requires -Version 7
# Prints a line for each Part of plan-mode.md that has no ## headings.
param([string] $PlanModePath = "$HOME/.claude/step-rules/plan-mode.md")
$part = $null
$headingCounts = [ordered]@{}
foreach ($line in Get-Content -LiteralPath $PlanModePath) {
    if ($line -match '^# Part') { $part = $line; $headingCounts[$part] = 0; continue }
    if ($part -and $line -match '^##') { $headingCounts[$part]++ }
}
$headingCounts.GetEnumerator() | Where-Object { $_.Value -eq 0 } | ForEach-Object { "NO HEADINGS: plan-mode.md :: $($_.Key)" }
