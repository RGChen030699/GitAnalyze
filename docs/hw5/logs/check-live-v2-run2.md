# /check-live v2, run 2: confirm the favicon fix on production

**Date:** 2026-12-06 · **Skill:** [`SKILL.md`](../../../.claude/skills/check-live/SKILL.md) v2 (commit `b9a06cb`) · **Target:** https://gitanalyze-eta.vercel.app (commit `b9a06cb` live, production confirmed 18:57:09 UTC)

## The task

Run 1 found that every visit logged `404 … /favicon.ico`. The fix went in test-first:

- `440ed62` **[red]**: a static test requires every page to link an icon file that exists. It failed on all 4 pages: `index.html has no <link rel="icon">`.
- `b65a3f0` **[green]**: `frontend/favicon.svg` (the header logo, light and dark) plus a `<link rel="icon">` on all 4 pages. 524 backend tests and 40 frontend tests pass, and ruff, format, mypy and migrations are clean.

The question for `/check-live` v2: **is it fixed for real visitors, and is everything else still fine?**

## The run (24 MCP tool calls, Playwright MCP 0.0.68)

| v2 step | Tool call | Result |
|---|---|---|
| 0 | `browser_resize` 1280×800 | ok |
| 1.1 | `browser_navigate` `/` | ok |
| 1.2 | `browser_evaluate` (wait for rankings) | `{"rowsMs": 5211, "rows": 20, "apiCalls": 16, "apiKB": 265, "fresh": "Rankings updated today at 18:31 UTC"}` |
| 1.3 | `browser_console_messages` (home) | `Total messages: 0 (Errors: 0, Warnings: 0)` |
| 1.4 | `browser_network_requests` (home) | 16 × `GET /api/rankings?…&limit=100&page=1…16 => [200]` |
| 2.1 | `browser_navigate` `/repo/anthropics/skills` | ok |
| 2.2 | `browser_evaluate` (wait for report) | `{"loadedMs": 366, "loaded": true, "h1": "anthropics / skills"}` |
| 2.3 | `browser_console_messages` (report) | `Total messages: 0 (Errors: 0, Warnings: 0)` |
| 2.3 | `browser_network_requests` (report) | `GET /api/repos/anthropics/skills => [200]` |
| 3 | `browser_evaluate`, first view | `{"px": 225, "note": "Showing about 9% of the README", "arrowHidden": true}` |
| 3 | snapshot → `browser_click` "Load more" | `{"px": 785, "note": "Showing about 32%…", "arrowHidden": false}` |
| 3 | snapshot → `browser_click` "Show less" | `{"px": 225, "note": "Showing about 9%…", "arrowHidden": true}` |
| 3 | snapshot → `browser_click` "Load all" | `{"px": 2456, "total": 2456, "note": "Showing the whole README"}` |
| 3 | snapshot → `browser_click` "Show less" | `{"px": 1896, "note": "Showing about 77% of the README"}` |
| 4 | `browser_take_screenshot` | `check-live-2026-12-06.png` (105 KB) |

## The report v2 produced

| Check | Value | Result |
|---|---|---|
| Rankings rows | 20 | PASS |
| Time to rows | 5,211 ms (16 API calls, 265 KB) | **WARN** |
| Freshness text | "Rankings updated today at 18:31 UTC" | PASS |
| Home `/api/` requests | 16 × 200 | PASS |
| Home console | 0 errors | PASS (was 1, the favicon 404) |
| Report loaded | true, 366 ms | PASS |
| Report heading | "anthropics / skills" | PASS |
| Report `/api/` requests | 1 × 200 | PASS |
| Report console | 0 errors | PASS |
| README first view | 225 px | PASS (expected 225) |
| Load more | +560 px, jump-to-end button shown | PASS |
| Show less | −560 px | PASS |
| Load all, then Show less | 2,456 → 1,896 px (−560) | PASS |

**Result: WARN.** The favicon fix is confirmed on production: both pages now report 0 console errors. `/favicon.ico` itself still answers 404, but browsers no longer ask for it, because every page links `/favicon.svg` (which answers 200).

**Likely cause of the WARN, from the network evidence:** the home page fetches all ranked repositories in 16 requests one after another (`page=1` … `page=16`, 100 rows each) before rendering the first 20. Fixing it means loading page 1 first, or fetching the rest in parallel. That's a separate task, per v2's "don't fix during a check" rule.

## What v2 did that v1 couldn't

| | v1 (run 1) | v2 (run 2) |
|---|---|---|
| Page state when checked | Still loading (header plus "Loading" row; "Loading report") | Waited for data: rows after 5,211 ms, report after 366 ms |
| Console | Read once, on the wrong page, so it missed the favicon 404 | Read on each page: 0 and 0, confirming the fix |
| README | Never tested (`readmePx: 0`, no button) | 5 measurements, all equal to the rule at 1280×800 |
| Result | "Passed", but wrong | WARN, with the measured cause |
