# /check-live v2, run 3: a teammate runs it in Claude Code

**Date:** 2026-12-06, 2:06 PM ET · **Where:** Claude Code (Opus 5.5) on a laptop, `~/GitAnalyze`, auto mode · **Skill:** v2 (commit `b9a06cb`) · **MCP:** `playwright` from `.mcp.json`

This is the first run in the real setup: `/check-live` typed into Claude Code, with the Playwright MCP server approved from the repo's `.mcp.json`. Runs 1 and 2 drove the same server from a sandbox.

## What happened

Screenshot: [`../screenshots/check-live-run3-summary.png`](../screenshots/check-live-run3-summary.png)

```text
❯ /check-live
  Called playwright 6 times
● Home page checked: rankings load but take ~6.6 s (WARN); now moving to the report page.
  Called playwright 15 times · 1 failed
● Report page loaded fine and README Load more / Show less / Load all match; …
  Called playwright 4 times
● The live site works, with one warning: the home page takes 6.6 s to show its rankings …
```

| Check | Value | Result |
|---|---|---|
| Rankings rows | 20 rows | PASS |
| Time to rows | 6,594 ms | **WARN** |
| Freshness text | "Rankings updated today at 18:31 UTC" | PASS |
| `/api/` requests (home) | 16 requests, all 200 | PASS |
| Report loaded | true | PASS |
| Time to report | 335 ms | PASS |
| Heading | "anthropics / skills" | PASS |
| README first view | 225 px, "Showing about 9% of the README" | PASS |
| Load more | 225 → 785 px (+560), jump-to-end button shown | PASS |
| Show less | 785 → 225 px (−560) | PASS |
| Load all | 2,456 px, "Showing the whole README" | PASS |
| Show less after Load all | 1,896 px (2,456 − 560) | PASS |
| `/api/` requests (report) | 1 request, 200 | PASS |

Console errors: none on either page. **Result: WARN.** The report explained the slow home page from the network evidence: 16 pages of 100 rows, fetched one after another, the first arriving at about 1.0 s and the last at 6.5 s. It didn't rerun the check, because v2 only requires a rerun for a FAIL.

**Agreement with run 2:** every README number is identical to the pixel (225, 785, 225, 2,456, 1,896), on a different machine and network. Only the timing differs: 6,594 ms on a home connection against 5,211 ms from a data centre. Both are WARN.

## The failed call

Screenshot: [`../screenshots/check-live-run3-stale-ref-error.png`](../screenshots/check-live-run3-stale-ref-error.png)

```text
● playwright - Page snapshot (MCP)(target: "f1e330")
  ⎿ Error: ### Error
    Error: Ref f1e330 not found in the current page snapshot. Try capturing new snapshot.

● playwright - Page snapshot (MCP)(target: "#readmeNote >> xpath=../..")
  ⎿ - generic [ref=f1e330]:
      - button "Load more" [active] [ref=f1e332]
      - button "Load all" [ref=f1e335]
      - generic [ref=f1e338]: Showing about 32% of the README
      - generic [ref=f1e497]:
        - button "Show less" [ref=f1e498]
        - button "Close all" [ref=f1e501]

● playwright - Click (MCP)(target: "f1e498", element: "Show less button")
  ⎿ await page.getByRole('button', { name: 'Show less' }).click();
```

Claude had scoped a snapshot to the README controls by their ref (`f1e330`). After Load more re-rendered them, it asked for that ref again, and the server rejected it. Claude recovered by scoping the snapshot with a CSS selector instead, got fresh refs, and clicked Show less by the new one, so the measurements are sound. But the final report never mentioned the failure: the only trace was `1 failed` in Claude Code's call counter.

Both points became **v2.1** (see the [changelog](../../../.claude/skills/check-live/CHANGELOG.md)): never reuse a ref after the page changes, and list every errored tool call under the result table.
