# F0 daily job reliability: plan

Goal: the daily refresh workflow finishes every day, even when it has to wait for the GitHub
quota to reset (F0 §3.4, C3).

## What the logs show

The runs of `refresh-rankings.yml` checked on 2026-12-11:

| Run | Started (UTC) | Result | Cause |
|---|---|---|---|
| 48696143580 | 12-11 02:11 | cancelled | `refresh_rankings` took 25 min, `refresh_trending` hit `timeout-minutes: 30` |
| 48700645552 | 12-11 02:45 | failed | `refresh_rankings` stopped at 03:12:22 with `psycopg.OperationalError: SSL connection has been closed unexpectedly` in `_store_history` |
| 48702010154 | 12-11 03:12 | success | 920 repositories, 2,758 + 1,078 + 1,403 requests |

UTC Dec 9 and Dec 10 had no successful run. All recent runs were scheduled, but started 12–18
hours after the 9:00 UTC cron, so the main run and its backups queue back to back.

## Cause

1. A full run sends about 5,240 requests. When the quota falls below the margin (C3), the client
   sleeps until the reset, which can be most of an hour. It logs nothing while it waits.
2. During that sleep the command holds an idle database connection. Neon closed it, and the
   next write failed. The 02:45 run failed at 03:12:22, right after the quota reset.
3. A run that has to wait for a reset cannot finish in 30 minutes. F0 §3.4 already budgets
   about 1.2 hours for a full run. A cancelled run also leaves less quota for the next one.

## Steps (TDD)

1. `repositories/db.py`: `ensure_usable_connection()` closes the database connection when it is
   no longer usable, so the next query opens a new one. Tests: a dead connection is closed; a
   live one, or no connection, is left alone.
2. `sleep_then_reconnect(seconds)` sleeps, then calls it. `refresh_rankings`, `refresh_trending`
   and `refresh_ai` pass it to `GitHubClient` as `sleep`. Tests: it checks the connection after
   sleeping; each command builds its client with it.
   - First version: a check before each repository. Dropped, because the quota sleep happens
     in the middle of a repository, between fetching and writing, so that check came too late.
     No GitHub call runs inside `transaction.atomic`, so closing after a sleep is safe.
3. `GitHubClient` logs a warning before it sleeps for a quota reset, with the resource and the
   number of seconds, so the Actions log shows the wait (C3).
4. `refresh-rankings.yml`: `timeout-minutes` 30 → 90. Config only, no test.

## Out of scope

- Persisting ETags (C6). Measured on 2026-12-11: a releases page is 180–790 KB, so storing raw
  responses for about 1,000 repositories would take hundreds of MB of the database. That needs
  its own plan.
- Changing the cron times or the backup checks.
- No new dependency and no migration.
