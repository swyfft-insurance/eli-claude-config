#Requires -Version 7
# Prints the code-complete audit's governing rule files, one per line, in pass order. Run from the repo root.
$repoRoot = (git rev-parse --show-toplevel).Trim()

function Test-AuditedByCodeComplete([string] $path) {
    $lines = Get-Content -LiteralPath $path
    if ($lines.Count -eq 0 -or $lines[0] -ne '---') { return $false }
    for ($i = 1; $i -lt $lines.Count -and $lines[$i] -ne '---'; $i++) {
        if ($lines[$i] -match '^audited-by:' -and $lines[$i] -match 'code-complete') { return $true }
    }
    return $false
}

foreach ($folder in "$HOME/.claude/rules", "$HOME/.claude/step-rules") {
    Get-ChildItem -LiteralPath $folder -Filter *.md -File | Sort-Object Name |
        Where-Object { Test-AuditedByCodeComplete $_.FullName } | ForEach-Object { $_.FullName }
}
Join-Path $repoRoot 'AGENTS.md'
$skipped = '^(frontend-.*|powershell\.md|teamcity\.md|openapi-spec\.md)$'
Get-ChildItem -LiteralPath (Join-Path $repoRoot '.claude/rules') -Filter *.md -File | Sort-Object Name |
    Where-Object { $_.Name -notmatch $skipped } | ForEach-Object { $_.FullName }
