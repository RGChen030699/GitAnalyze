# /check-live v1, run 1: smoke test of production

**Date:** 2026-12-06 · **Skill:** [`versions/v1.md`](../../../.claude/skills/check-live/versions/v1.md) (commit `77da518`) · **Target:** https://gitanalyze-eta.vercel.app (commit `8401429` live)

## How it ran

Claude followed v1 step by step through the Playwright MCP server (`@playwright/mcp` 0.0.68, 22 tools). The browser ran in a Vercel Sandbox, because this cloud workspace's network blocks `vercel.app` and the sandbox doesn't. Claude drove the server over stdio with [`mcp_run.py`](mcp_run.py), which records each tool call and its result, the same calls Claude Code makes from `.mcp.json`. Setting it up took three tries: Playwright refused to install Chromium on the sandbox's Ubuntu 26.04 until the platform was overridden and the system libraries were installed with `install-deps`.

## The run, step by step

| # | v1 step | Tool call | Result |
|---|---|---|---|
| 1 | Open the home page | `browser_navigate` `https://gitanalyze-eta.vercel.app/` | Title "GitAnalyze Dashboard", **Console: 1 errors** |
| 2 | Check the rankings table has rows | `browser_snapshot` | Two table rows: the header and a "Loading rankings" row |
| 3 | Open a report | `browser_navigate` `/repo/anthropics/skills` | Title "GitAnalyze Repository Report" |
| 3 | Check it loads | `browser_snapshot` | `generic: Loading report`, empty `heading [level=1]` |
| 4 | README height before | `browser_evaluate` | `{"readmePx": 0, "note": ""}` |
| 4 | Click Load more | `browser_snapshot` → find button | **No "Load more" button in the snapshot**, click skipped |
| 4 | README height after | `browser_evaluate` | `{"readmePx": 0, "note": ""}` |
| 4 | Click Show less | `browser_snapshot` | "Load more" exists by now; **no "Show less"**, click skipped |
| 4 | README height after | `browser_evaluate` | `{"readmePx": 197, "note": "Showing about 7% of the README"}` |
| 5 | Console errors | `browser_console_messages` | `Total messages: 0 (Errors: 0, Warnings: 0)` |
| 6 | Screenshot | `browser_take_screenshot` | Saved `v1-report.png` |

Read literally, v1 would report **"passed"**: the home snapshot had table rows, the report page opened, and the console showed no errors. All three were wrong.

## Findings

1. **It checks before the page has loaded.** Both pages fetch their data after the HTML arrives. The home "rows" were the header and a loading row, and the report was still "Loading report", so the README controls didn't exist yet and step 4 tested nothing. v1 has no "wait until loaded" step.
2. **The console check looks at the wrong page.** `browser_console_messages` only covers the current page. The home page logged an error on load (step 1 says `Console: 1 errors`), but v1 reads the console only at the end, on the report page, which showed 0. A follow-up call on the home page showed the error:

   ```text
   [ERROR] Failed to load resource: the server responded with a status of 404 () @ https://gitanalyze-eta.vercel.app/favicon.ico
   ```

   The site ships no favicon, so every visit logs this 404.
3. **No window size.** The README first view came out at 197px, the small-window floor, because v1 left the browser at its default size. The README rules are defined relative to the window, so without a fixed viewport the numbers can't be checked against anything.
4. **No pass/fail criteria.** "Check the report loads" and "check the README grows" don't say what to measure or what counts as a pass, so the same run can be read either way.
5. **No timing or network check.** Investigating finding 1 showed the home page was still on "Loading rankings" after 4 seconds. `browser_network_requests` showed why:

   ```text
   16 requests: GET /api/rankings?sort=stars&archived=0&limit=100&page=1 … page=16, all 200
   ```

   The page downloads every ranked repository (about 1,600 rows, 270 KB) in 16 requests **one after another** before showing anything. Measured with `browser_evaluate` over three loads at 1280×800:

   ```json
   { "navToRowsMs": 5845, "rows": 20, "apiCalls": 16, "apiBytes": 271462 }
   { "navToRowsMs": 4805, "rows": 20, "apiCalls": 16, "apiBytes": 271397 }
   { "navToRowsMs": 5004, "rows": 20, "apiCalls": 16, "apiBytes": 271358 }
   ```

   That's about **5 seconds** of spinner for every visitor, from a fast data-centre connection, and it grows as the watch list grows. It's the most important thing this run found, and v1 wasn't designed to notice it.

## Outcome

v1 ran without errors and would have reported success while missing a console error, a 5-second load and the whole README check. Each finding became a v2 rule (see the [changelog](../../../.claude/skills/check-live/CHANGELOG.md)).
