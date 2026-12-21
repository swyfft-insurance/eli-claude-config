---
name: eli--run-ui-acceptance-tests-local
description: Run UI acceptance tests from swyfft_web on Eli's local machine in one command that stops the site, builds, starts the site, waits for it, runs the tests, and stops the site again. Takes a filter. Use this in interactive Claude Code when the test-runner MCP server is NOT running.
---

# Run UI Acceptance Tests (Local)

The site can't be running during the build, and it has to be running during the tests (`Swyfft.Web.Ui.AcceptanceTests/AGENTS.md`). One background PowerShell command does both and always stops the site.

A filter is required: the full suite takes hours. With none given, ask for one. The query is in `~/.claude/step-rules/testing-execution.md` § "Suites and filters".

```powershell
function Stop-Site { Stop-Process -Name Swyfft.Web, bun -ErrorAction SilentlyContinue }
function Wait-Url($url, $seconds) {
    $deadline = (Get-Date).AddSeconds($seconds)
    while ((Get-Date) -lt $deadline) {
        try { Invoke-WebRequest $url -SkipCertificateCheck -TimeoutSec 5 | Out-Null; return $true } catch { Start-Sleep -Seconds 3 }
    }
    return $false
}
Stop-Site
pwsh -NoProfile -File "$HOME/.claude/scripts/Test-LineLength.ps1" -Mode local && dotnet eng/build.cs && dotnet eng/ci.cs --target=DryRun
if ($LASTEXITCODE -ne 0) { exit 1 }
$testExit = 3
try {
    $null = Start-Process pwsh -ArgumentList '-NoProfile', '-File', 'RunSwyfftWeb.ps1' -WindowStyle Hidden `
        -RedirectStandardOutput "$HOME/.claude/tickets/<TicketFolder>/artifacts/tests/website.txt" `
        -RedirectStandardError "$HOME/.claude/tickets/<TicketFolder>/artifacts/tests/website-errors.txt"
    if ((Wait-Url 'https://localhost:5001' 60) -and (Wait-Url 'http://localhost:5173/app/Page.tsx' 120)) {
        dotnet eng/ci.cs --suite=WebUi.Acceptance --filter="<query>" > "$HOME/.claude/tickets/<TicketFolder>/artifacts/tests/web-ui.txt" 2>&1
        $testExit = $LASTEXITCODE
    }
}
finally { Stop-Site }
exit $testExit
```

- The hook blocks the run without a `--filter`, or without `finally { Stop-Site }`, which stops the site however the command ends.
- Exit 3 means the site didn't come up. Read `website.txt` and `website-errors.txt`.
- The second wait is for Vite. It compiles the page on its first request, and the tests time out when they get there first.

## After the run

- On a failure, read `website.txt` too. Backend exceptions show up only there.
- A Playwright timeout saves a screenshot to `%TEMP%\test-failure-screenshots\`.
