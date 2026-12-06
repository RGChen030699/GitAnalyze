---
name: check-live
description: Smoke-test the live GitAnalyze site (https://gitanalyze-eta.vercel.app) in a real browser through the Playwright MCP, covering home rankings, a report page, the README controls, console errors, failed requests and load time. Use after a deploy, or when the user asks whether the site works. Read-only.
argument-hint: "[owner/name to check, default anthropics/skills]"
---

# /check-live (v2.1)

Check production the way a visitor sees it, then report each check as **PASS**, **WARN** or **FAIL** with the measured value. Earlier versions are in `versions/` (v1, v2), and the reasons for every change are in `CHANGELOG.md`.

Use only the Playwright MCP tools (`browser_*`). If they aren't available, stop and tell the user to approve `playwright` from `.mcp.json` and check `/mcp`.

## 0. Set up

- `browser_resize` to **1280×800** before anything else. The README rules and the load budget below assume this size.
- Repository to check: `$ARGUMENTS` if given, otherwise `anthropics/skills`.
- Base URL: `https://gitanalyze-eta.vercel.app`.

## 1. Home page

1. `browser_navigate` to `/`. Note `Console: N errors` in the response.
2. Wait for data, not for time. Run this with `browser_evaluate`. It waits until the "Loading rankings" row is gone (30 s cap) and reports how long that took since navigation:

   ```js
   async () => {
     const t0 = performance.now();
     while (document.querySelector('#tblLoading:not([hidden]), tbody .loading') && performance.now() - t0 < 30000)
       await new Promise(r => setTimeout(r, 100));
     const api = performance.getEntriesByType('resource').filter(e => e.name.includes('/api/rankings'));
     return { rowsMs: Math.round(performance.now()), rows: document.querySelectorAll('tbody tr').length,
              apiCalls: api.length, apiKB: Math.round(api.reduce((a, e) => a + e.transferSize, 0) / 1024),
              fresh: document.getElementById('freshText')?.textContent };
   }
   ```

3. `browser_console_messages`: read it **now**, because it only covers the current page.
4. `browser_network_requests`: any request to `/api/` with a status of 400 or more is a failure.

| Check | PASS | WARN | FAIL |
|---|---|---|---|
| Rankings rows | ≥ 1 real row | | 0 rows, or still loading after 30 s |
| Time to rows (`rowsMs`) | ≤ 3,000 ms | 3,001–8,000 ms | > 8,000 ms |
| `fresh` text | "Rankings updated …" with a date | "Rankings updated N/A" | missing |
| `/api/` requests | all < 400 | | any ≥ 400 |

## 2. Report page

1. `browser_navigate` to `/repo/<owner>/<name>`.
2. Wait for the "Loading report" overlay to go. A first look can fetch from GitHub, so the cap is 20 s. `browser_wait_for` has no timeout setting, so use `browser_evaluate`:

   ```js
   async () => {
     const t0 = performance.now();
     while (!document.getElementById('pageLoading')?.hidden && performance.now() - t0 < 20000)
       await new Promise(r => setTimeout(r, 100));
     return { loadedMs: Math.round(performance.now()), loaded: !!document.getElementById('pageLoading')?.hidden,
              h1: document.querySelector('h1')?.textContent.trim() };
   }
   ```

3. `browser_console_messages` and `browser_network_requests` for this page, judged as in step 1.

| Check | PASS | WARN | FAIL |
|---|---|---|---|
| Report loaded (`loaded`) | true | | false after 20 s |
| Time to report (`loadedMs`) | ≤ 3,000 ms | 3,001–10,000 ms (first look fetches from GitHub) | > 10,000 ms |
| Heading (`h1`) | contains the repository name | | empty or a different name |

## 3. README controls (skip with a note if the repo has no README)

Read the state with `browser_evaluate`:

```js
() => ({ px: document.getElementById('readmeWrap').offsetHeight,
         note: document.getElementById('readmeNote').textContent,
         arrowHidden: document.getElementById('readmeEnd').hidden })
```

Find buttons in a fresh `browser_snapshot` by role and name (`button "Load more"`), then `browser_click` by `ref`. **A ref is only valid until the page changes.** Every click re-renders the README controls, so take a new snapshot before each click and never reuse a ref, including a container ref, from an earlier snapshot. If you scope a snapshot to save space, scope it with a selector (`#readmeMore`), not an old ref. At 1280×800 the rules give:

| Action | Expected |
|---|---|
| First view | `px` = 225 (28.125% of 800; never below 197) |
| Load more | `px` grows by 560 (70% of 800), the jump-to-end button appears |
| Show less | `px` shrinks by 560 |
| Load all, then Show less | note says "Showing the whole README", then `px` = total − 560 |

The last step may be smaller where it meets the first view or the end. If these numbers stop matching, check `readmeFirstView` and `readmeScreen` in `frontend/repo.html`; the rules may have changed on purpose.

## 4. Evidence

`browser_take_screenshot` of the report after the README checks. Save it as `check-live-<date>.png`.

## 5. Report

End with a table: check, value, PASS/WARN/FAIL. Then list every console error with its page, sorted into:

- **site**: the site's own code or files, such as a 404 for one of its files. Always report these.
- **third party**: fonts, analytics and so on. Report them, but they don't fail the run.

Then list every MCP tool call that returned an error (tool, error text, what you did, and whether the retry worked). Tool errors don't change a check's result if the retry measured it, but they must never be hidden.

The run's result is the worst row. For each WARN or FAIL, add one line on the likely cause, drawn from the network and console evidence, not guessed.

## Constraints

- Read-only: never submit forms, use the search box or change settings. Navigating and opening the README count as reading.
- No `curl` or `fetch` outside the browser. What matters is what a visitor's browser sees.
- If a check fails, rerun **only that check** once before reporting it, and say that you did. Never call something "flaky" without that rerun.
- If a tool call errors (for example `Ref … not found in the current page snapshot`), take a fresh snapshot and retry once. Report it under the table either way.
- Don't fix anything during a check. Report it, and offer the fix as a separate task.
