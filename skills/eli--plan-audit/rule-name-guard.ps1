#Requires -Version 7
# Prints an UNNAMED line for each rule (bullet or numbered item) with no bold name, and a MISSING line for each named
# rule the plan audit table has no row for. Frontmatter and fenced code blocks are skipped; indented bullets count.
# Usage: rule-name-guard.ps1 <ticket-folder> <file>
param(
    [Parameter(Mandatory)][string] $TicketFolder,
    [Parameter(Mandatory)][string] $File
)

$lines = @(Get-Content -LiteralPath $File)
$body = [System.Collections.Generic.List[string]]::new()
$start = 0
if ($lines.Count -gt 0 -and $lines[0] -match '^---') {
    $start = 1
    while ($start -lt $lines.Count -and $lines[$start] -notmatch '^---') { $start++ }
    $start++
}
$inCode = $false
for ($i = $start; $i -lt $lines.Count; $i++) {
    if ($lines[$i] -match '^ *```') { $inCode = -not $inCode; continue }
    if (-not $inCode) { $body.Add($lines[$i]) }
}

$item = '^ *(- |[0-9]+\. )'
$body | Where-Object { $_ -match $item -and $_ -notmatch ($item + '\*\*') } | ForEach-Object { "UNNAMED: $File :: $_" }

$fileName = Split-Path $File -Leaf
$auditRows = @(Get-Content -LiteralPath "$HOME/.claude/tickets/$TicketFolder/artifacts/plan-audit.md" |
    Where-Object { $_.Contains($fileName) })
foreach ($line in $body) {
    $match = [regex]::Match($line, $item + '\*\*([^*]+)\*\*')
    if (-not $match.Success) { continue }
    $name = $match.Groups[2].Value
    if (-not ($auditRows | Where-Object { $_.Contains(":: $name") })) { "MISSING: $File :: $name" }
}
