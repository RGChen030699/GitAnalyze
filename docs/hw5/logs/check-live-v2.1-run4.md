# /check-live v2.1, run 4: the new rules in action

**Date:** 2026-12-06, about 2:30 PM ET · **Where:** Claude Code 2.1.337 (Opus 5.5) on a laptop, fresh context after `/clear` · **Skill:** v2.1 (commit `38a02dd`) · **MCP:** `playwright` from `.mcp.json`

Screenshots:
- [`../screenshots/check-live-run4-v2.1-report.png`](../screenshots/check-live-run4-v2.1-report.png): the run and its report.
- [`../screenshots/check-live-run4-browser-driven-by-mcp.png`](../screenshots/check-live-run4-browser-driven-by-mcp.png): the Chrome window the MCP server drove, caught while the home page was still on "Loading…". The banner about `--disable-blink-features=AutomationControlled` is Playwright's automation flag.

## What happened

```text
❯ /check-live
  Called playwright 5 times
● Home page loaded 20 rows, but rows took 8,418 ms (over the 8,000 ms FAIL line). … Rerunning that one check once, as the skill requires.
  Called playwright 2 times
● The rerun came in at 6,148 ms, which is a WARN. …
  Called playwright 17 times
● All four README steps matched the expected numbers. …
  Called playwright 2 times
● The live site works, but the home page is slow, so the run result is WARN.
```

| Check | Value | Result |
|---|---|---|
| Rankings rows | 20 rows | PASS |
| Time to rows | 8,418 ms on the first try, 6,148 ms on the rerun | **WARN** |
| Freshness text | "Rankings updated today at 18:31 UTC" | PASS |
| Home `/api/` requests | 16 requests, all 200 | PASS |
| Report loaded | true | PASS |
| Time to report | 423 ms | PASS |
| Heading | "anthropics / skills" | PASS |
| README first view | 225 px | PASS |
| README Load more | 225 → 785 px (+560), jump-to-end button appeared | PASS |
| README Show less | 785 → 225 px (−560) | PASS |
| README Load all, then Show less | 2,456 px, then 1,896 px (= 2,456 − 560) | PASS |
| Report `/api/` requests | `/api/repos/anthropics/skills`, 200 | PASS |

Console errors: none on either page.

## What this run shows about v2.1

1. **The rerun rule worked as written.** The first measurement crossed the FAIL line (8,418 ms > 8,000 ms). v2.1 says to rerun only that check once before reporting a FAIL, and to say so. Claude did both, and reported both numbers rather than just the better one.
2. **The stale-reference fix held.** 26 Playwright calls (5 + 2 + 17 + 2), **0 failed**. In run 3, under v2, one call failed on a reused ref. v2.1 takes a fresh snapshot before every click.
3. **Same answers, fourth time.** The README measurements are identical across runs 2, 3 and 4, on two machines and three networks.
4. **The slow home page is now a trend, not an anecdote.** Time to rows across runs: 5,211 ms (sandbox), 6,594 ms (laptop), then 8,418 and 6,148 ms (laptop). One try crossing 8 s is a sign the WARN is close to a FAIL for real visitors.
