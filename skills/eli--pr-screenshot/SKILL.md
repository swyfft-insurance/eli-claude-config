---
name: eli--pr-screenshot
description: Capture, outline and attach a screenshot to a PR, only when Eli asks for one. Covers web pages through Playwright MCP and the printed quote PDF, Eli's approval of the image, and the gh pr create --attach command.
---

# PR Screenshot

## A screenshot shows the change with a reasonable amount of the screen around it, outlined in red

- One screenshot per surface the change touches, showing enough of the screen to see where the change sits, usually its section of the page. Never crop to the element alone.
- Playwright MCP writes files only under the repo. Capture into `demos/` (gitignored), then copy to the ticket's `artifacts/pr/`.

### Build the subject with a throwaway test

A throwaway integration test creates the record a screenshot shows and saves it to the local database in the state the screenshot needs. The test prints each record's page URL, which is the page to capture. Run it in the build-and-run form of `testing-execution.md` § "Building and running tests", saved to `artifacts/tests/screenshot-subject.txt`, and read the URL from that file. The test is never committed.

### Web page (Playwright MCP)

1. Sign in, so agent-only elements render:
   - `browser_navigate`: `https://localhost:5001/sign-in?redirect=<url-encoded page path>`
   - `browser_fill_form`: `#email-address` = `testbucket@swyfft.com`, `#password` = `swyfftrocks2`
   - `browser_click`: `#submit`
2. `browser_wait_for` the changed element's label text.
3. Close any open dialog by clicking its OKAY button.
4. Resize the viewport to the document height, or the page background renders white below the original viewport (`.claude/rules/frontend-styling.md` § "Tile Backgrounds and Full-Page PR Screenshots"):
   - `browser_evaluate`: `() => ({ scrollH: document.documentElement.scrollHeight, innerH: window.innerHeight, dpr: window.devicePixelRatio })`
   - `browser_resize`: width `1920`, height `Math.ceil(scrollH * dpr)`
   - Measure again. Repeat until `innerH` ≥ `scrollH`, or the gap between them stops shrinking.
5. Outline and capture with `browser_run_code_unsafe`. For a quote-page element, the box covers its row and its label:
   ```js
   async (page) => {
     const elementDisplayName = '<element display name>';
     const marginAboveAndBelow = 450;
     const outlinePadding = 6;
     const box = await page.evaluate(({ elementDisplayName, outlinePadding }) => {
       const row = document.querySelector(`[role=radiogroup][aria-label="${elementDisplayName}"]`).closest('.comparison-row');
       const label = [...document.querySelectorAll('div,span,label,p')]
         .find(e => e.childElementCount === 0 && e.textContent.trim() === elementDisplayName);
       const rects = [row.getBoundingClientRect(), label.getBoundingClientRect()];
       const left = Math.min(...rects.map(r => r.left)), top = Math.min(...rects.map(r => r.top));
       const right = Math.max(...rects.map(r => r.right)), bottom = Math.max(...rects.map(r => r.bottom));
       const overlay = document.createElement('div');
       Object.assign(overlay.style, {
         position: 'absolute', pointerEvents: 'none', zIndex: '2147483647', boxSizing: 'border-box', border: '3px solid red',
         left: `${left + scrollX - outlinePadding}px`, top: `${top + scrollY - outlinePadding}px`,
         width: `${right - left + 2 * outlinePadding}px`, height: `${bottom - top + 2 * outlinePadding}px`,
       });
       document.body.appendChild(overlay);
       return { top, height: bottom - top, width: innerWidth, dpr: devicePixelRatio };
     }, { elementDisplayName, outlinePadding });
     const clip = {
       x: 0,
       y: Math.max(0, box.top - marginAboveAndBelow) * box.dpr,
       width: box.width * box.dpr,
       height: (box.height + 2 * marginAboveAndBelow) * box.dpr,
     };
     await page.screenshot({ path: 'demos/<name>.png', clip, scale: 'css' });
   }
   ```
6. `Read` the PNG and confirm the outline and its surroundings are in it.

### Printed quote (PDF)

1. On the Quote page, `browser_click` the `Print` button. The PDF downloads to `demos/`.
2. Render each page and dump the word positions:
   ```powershell
   pdftoppm -png -r 150 "demos/<pdf>" demos/printed-quote
   pdftotext -bbox-layout "demos/<pdf>" demos/printed-quote-bbox.html
   ```
3. In `printed-quote-bbox.html`, find each item's `<word xMin yMin xMax yMax>` entries, in points on a 612 × 792 page. Pick a y-range and an x-range that enclose only that item's words.
4. Outline the items with the PowerShell tool, one `Get-WordsBox` call per item, with a 0-based page index:
   ```powershell
   Add-Type -AssemblyName System.Drawing
   $demos = "C:\Users\eli.koslofsky\Documents\GitHub\swyfft_web\demos"
   [xml]$bbox = (Get-Content "$demos\printed-quote-bbox.html" -Raw) -replace '<!DOCTYPE[^>]*>', ''
   $ns = New-Object System.Xml.XmlNamespaceManager($bbox.NameTable); $ns.AddNamespace('h', 'http://www.w3.org/1999/xhtml')
   $pages = $bbox.SelectNodes('//h:page', $ns)
   function Get-WordsBox($page, [double]$yFrom, [double]$yTo, [double]$xFrom, [double]$xTo) {
     $words = $page.SelectNodes('.//h:word', $ns) | Where-Object { [double]$_.yMin -ge $yFrom -and [double]$_.yMax -le $yTo -and [double]$_.xMin -ge $xFrom -and [double]$_.xMax -le $xTo }
     [pscustomobject]@{
       xMin = ($words | ForEach-Object { [double]$_.xMin } | Measure-Object -Minimum).Minimum
       yMin = ($words | ForEach-Object { [double]$_.yMin } | Measure-Object -Minimum).Minimum
       xMax = ($words | ForEach-Object { [double]$_.xMax } | Measure-Object -Maximum).Maximum
       yMax = ($words | ForEach-Object { [double]$_.yMax } | Measure-Object -Maximum).Maximum
     }
   }
   $pointsToPixels = 150 / 72; $paddingPoints = 4
   function Draw-Outlines($pngIn, $pngOut, $boxes) {
     $img = [System.Drawing.Image]::FromFile($pngIn); $g = [System.Drawing.Graphics]::FromImage($img)
     $pen = New-Object System.Drawing.Pen ([System.Drawing.Color]::Red), 4
     foreach ($b in $boxes) {
       $g.DrawRectangle($pen, [float](($b.xMin - $paddingPoints) * $pointsToPixels), [float](($b.yMin - $paddingPoints) * $pointsToPixels), [float](($b.xMax - $b.xMin + 2 * $paddingPoints) * $pointsToPixels), [float](($b.yMax - $b.yMin + 2 * $paddingPoints) * $pointsToPixels))
     }
     $g.Dispose(); $img.Save($pngOut, [System.Drawing.Imaging.ImageFormat]::Png); $img.Dispose()
   }
   Draw-Outlines "$demos\printed-quote-1.png" "$demos\<name>-page-1.png" @(Get-WordsBox $pages[0] <yFrom> <yTo> <xFrom> <xTo>)
   ```
5. `Read` each PNG and confirm the outlines sit on the items.

**Every PR screenshot is opened for Eli's approval before the PR is drafted.** In one PowerShell call, check the file's size is non-zero and its first eight bytes are the PNG signature (`89-50-4E-47-0D-0A-1A-0A`), then open it with `Start-Process "ms-photos:viewer?fileName=<full path>"`. A bare `Start-Process <path>` opens the Snipping Tool. The screenshot is a draft under Gate 2: it goes into the PR only after he approves the image itself, never a description of it.

## Referencing and attaching

Run the commands below verbatim from the repo root, changing only the image filename, the title and the ticket folder. The body references the image by bare filename and the flag gets `./<file>#<alt>`. An absolute path in `--attach` is not rewritten, and the body reference breaks.

```markdown
## User Interface

![Confirmation page with the new element outlined in red](systems-update-attestation.png)
```

```powershell
Copy-Item "$HOME/.claude/tickets/<ticket-folder>/artifacts/pr/systems-update-attestation.png" ./systems-update-attestation.png
gh pr create --base development --title "<title>" --body-file "$HOME/.claude/tickets/<ticket-folder>/artifacts/pr/body.md" --reviewer swyfft-insurance/dev --attach "./systems-update-attestation.png#<alt>"
Remove-Item ./systems-update-attestation.png
```
