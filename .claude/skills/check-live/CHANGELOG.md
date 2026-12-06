# /check-live changelog

`SKILL.md` is the current version (v2.1). Earlier versions are kept in `versions/`: [`v1.md`](versions/v1.md) and [`v2.md`](versions/v2.md).

## v2.1 (2026-12-06)

Found on run 3, a teammate running v2 in Claude Code on a laptop ([`docs/hw5/logs/check-live-v2-run3.md`](../../../docs/hw5/logs/check-live-v2-run3.md)). The verdict matched run 2, but one Playwright call failed and the report didn't say so.

| # | Change | Why (evidence) |
|---|---|---|
| 1 | Refs are valid only until the page changes: take a new snapshot before each click, never reuse a ref (even a container's), and scope snapshots with a selector such as `#readmeMore` | Claude snapshotted the README controls as `f1e330`, clicked Load more (which re-renders them), then asked for `f1e330` again: `Error: Ref f1e330 not found in the current page snapshot. Try capturing new snapshot.` It recovered with `#readmeNote >> xpath=../..` and clicked Show less by the new ref `f1e498`. |
| 2 | List every errored MCP tool call under the table: tool, error, action taken, whether the retry worked | Claude Code showed `Called playwright 15 times · 1 failed`, but the final report said nothing about it. All the values were right, but the evidence was incomplete. |

## v2 (2026-12-06)

Written after running v1 against production ([`docs/hw5/logs/check-live-v1-run1.md`](../../../docs/hw5/logs/check-live-v1-run1.md)). Read literally, v1 would have reported "passed" while missing a console error, a 5-second load and the whole README check.

| # | Change in v2 | Why (evidence) |
|---|---|---|
| 1 | Wait for **data**, not the page: loops in `browser_evaluate` until "Loading rankings" and "Loading report" are gone, with caps (30 s and 20 s) | v1 run, finding 1: the home snapshot's "rows" were the header and a loading row, and the report was still "Loading report", so the README controls didn't exist yet (`readmePx: 0`, no "Load more" button). |
| 2 | Read `browser_console_messages` **on each page**, straight after it loads | Finding 2: the home page logged a favicon 404 (`Console: 1 errors`), but v1 read the console once, on the report page, which showed 0. |
| 3 | `browser_resize` to 1280×800 first | Finding 3: the README first view came out at 197px, the small-window floor, because the browser kept its default size. The README rules are relative to the window. |
| 4 | Expected values and PASS/WARN/FAIL thresholds for every check (225px first view, ±560px steps, load-time budgets) | Finding 4: "check the report loads" and "check the README grows" didn't define a pass, so the same run could be read either way. |
| 5 | Time to rows and to report, plus `browser_network_requests` (any `/api/` ≥ 400 fails) | Finding 5: the home page makes 16 requests one after another (about 270 KB) and shows nothing for about 5 seconds. v1 had no way to notice that. |
| 6 | Console errors sorted into site and third party; a failing check is rerun once before it's reported | A blocked font and a missing favicon shouldn't count the same, and "flaky" shouldn't be a guess. |
| 7 | Never fix during a check; report it and offer the fix separately | Keeps a check reproducible and read-only. In v1's run the temptation was real: the favicon is a one-line fix. |
| 8 | `browser_wait_for` replaced by a capped `browser_evaluate` loop for the report | The server's `browser_wait_for` has no timeout setting (`time`, `text`, `textGone` only), and a first look at a new repo can take over 10 s. |
| 9 | Metadata: a fuller `description` and an `argument-hint` for the repository to check | `/check-live denoland/deno` checks another report page without editing the skill. |
