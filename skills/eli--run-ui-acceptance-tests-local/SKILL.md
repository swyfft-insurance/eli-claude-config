---
name: eli--run-ui-acceptance-tests-local
description: Run UI acceptance tests from swyfft_web on Eli's local machine in one command that stops the site, builds, starts the site, waits for it, runs the tests, and stops the site again. Takes a filter. Use this in interactive Claude Code when the test-runner MCP server is NOT running.
---

# Run UI Acceptance Tests (Local)

The site can't be running during the build, and it has to be running during the tests (`Swyfft.Web.Ui.AcceptanceTests/AGENTS.md`). One background Bash command does both and always stops the site.

A filter is required: the full suite takes hours. With none given, ask for one. The query is in `~/.claude/step-rules/testing-execution.md` § "Suites and filters".

```bash
stop_site() { pwsh -NoProfile -Command "Stop-Process -Name Swyfft.Web, bun -ErrorAction SilentlyContinue; exit 0"; }
stop_site
pwsh -NoProfile -File "$HOME/.claude/scripts/Test-LineLength.ps1" -Mode local && dotnet eng/build.cs && dotnet eng/ci.cs --target=DryRun || exit 1
trap stop_site EXIT
pwsh -NoProfile -File RunSwyfftWeb.ps1 > "$HOME/.claude/tickets/<TicketFolder>/artifacts/tests/website.txt" 2>&1 &
timeout 60 bash -c 'until curl -ksf -o /dev/null https://localhost:5001; do sleep 5; done' || exit 3
timeout 120 bash -c 'until curl -sf -o /dev/null http://localhost:5173/app/Page.tsx; do sleep 3; done' || exit 3
dotnet eng/ci.cs --suite=WebUi.Acceptance --filter="<query>" > "$HOME/.claude/tickets/<TicketFolder>/artifacts/tests/web-ui.txt" 2>&1
```

- The hook blocks the run without a `--filter`, or without `trap stop_site EXIT`, which stops the site however the command ends.
- Exit 3 means the site didn't come up. Read `website.txt`.
- The second wait is for Vite. It compiles the page on its first request, and the tests time out when they get there first.

## After the run

- On a failure, read `website.txt` too. Backend exceptions show up only there.
- A Playwright timeout saves a screenshot to `%TEMP%\test-failure-screenshots\`.
