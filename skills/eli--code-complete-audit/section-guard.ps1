#Requires -Version 7
# Prints every rule section the latest audit run has no row for. Usage, from the repo root: section-guard.ps1 <ticket-folder>
param([Parameter(Mandatory)][string] $TicketFolder)

$auditPath = "$HOME/.claude/tickets/$TicketFolder/artifacts/code-complete-audit.md"
$auditLines = Get-Content -LiteralPath $auditPath
$lastRun = 0
for ($i = 0; $i -lt $auditLines.Count; $i++) { if ($auditLines[$i] -match '^## Run ') { $lastRun = $i } }
$run = ($auditLines[$lastRun..($auditLines.Count - 1)]) -join "`n"

function Test-HasAuditedBy([string] $path) {
    $lines = Get-Content -LiteralPath $path
    if ($lines.Count -eq 0 -or $lines[0] -ne '---') { return $false }
    for ($i = 1; $i -lt $lines.Count -and $lines[$i] -ne '---'; $i++) {
        if ($lines[$i] -match '^audited-by:') { return $true }
    }
    return $false
}

foreach ($folder in "$HOME/.claude/rules", "$HOME/.claude/step-rules") {
    Get-ChildItem -LiteralPath $folder -Filter *.md -File | Sort-Object Name | Where-Object { -not (Test-HasAuditedBy $_.FullName) } |
        ForEach-Object { "NO AUDITED-BY: $($_.Name)" }
}

# A row names its file as a whole name, so dotnet-testing.md's rows never count as testing.md's.
function Test-HasRow([string] $row) { $run -match ('(?<![\w.-])' + [regex]::Escape($row)) }

& (Join-Path $PSScriptRoot 'audit-files.ps1') | ForEach-Object {
    $name = Split-Path $_ -Leaf
    if (Test-HasRow "$name :: no file in the diff matches its paths") { return }
    $headings = @(Select-String -LiteralPath $_ -Pattern '^## ' | ForEach-Object { $_.Line.Substring(3) })
    if ($headings.Count -eq 0) { "NO SECTIONS: $name"; return }
    foreach ($heading in $headings) {
        if (-not (Test-HasRow "$name :: $heading")) { "MISSING: $name :: $heading" }
    }
}
