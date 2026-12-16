# Sprint 3: A reliable daily job and better browsing

**Dates:** Fri Dec 11, 2026 · **Planned (PRD §5):** F5 compare and export, F7 top repositories, F0 daily job

## Standups

*Async updates Yue posted in the team chat, written up here on Dec 15 from the commits, PRs, run logs and skill logs they refer to. Richard adds his own rows.*

| Date | Who | Done since last update | Next | Blocked by |
|---|---|---|---|---|
| Fri Dec 11 (morning) | Yue | Found no successful daily refresh for Dec 9 and Dec 10 | Read the `refresh-rankings.yml` run logs and write a plan | The 02:45 run died with `SSL connection has been closed unexpectedly` |
| Fri Dec 11 (afternoon) | Yue | Plan in `docs/plans/f0-daily-job-reliability.md`: Neon closes the idle connection while the client sleeps for a quota reset, and a 30-minute timeout can't cover a reset wait | TDD the fix: `ensure_usable_connection`, reconnect after a sleep, log the wait | — |
| Fri Dec 11 (evening) | Yue | Five `[red]` → `[green]` pairs, timeout 30 → 90 minutes, PR #7 merged | Watch the next scheduled runs | — |
| Sat Dec 12 | Yue | First scheduled refreshes after #7 all succeeded (and every run through Dec 15) | Idea for later: alert when a refresh fails (now issue #19) | — |
| Fri Dec 11 (afternoon) | Richard | Skills/Rules filter on the rankings (F4/F7). Rows now carry the flag the filter reads | Tidy the other filters | The first version had no data, because the table rows never got the flag; fixed test first |
| Fri Dec 11 (late afternoon) | Richard | "Archived" became a Hide/Show switch, and the AI filter is now labelled "AI capabilities" (F7) | P3 hardening: CI, admin sign-in, security | — |

## Plan

*Written up after the sprint from PRD §5 and the issues; the plan itself was set at the start.*

- **Goal:** "Compare and browse".
- **Scope:**
  - F5 compare 2–3 repos and export
  - F7 top repositories with filters
  - F0 daily refresh job that survives quota waits
- **Done when:** Compare 2–3 repositories and export; browse top repositories with filters.

## Shipped

- **F0 daily refresh hardening** (PR #7, Yue): the refresh survives GitHub quota waits. It does this four ways:
  - the client logs the wait before sleeping;
  - commands reconnect to the database after long sleeps and before each repository;
  - `ensure_usable_connection` closes dropped connections;
  - the workflow timeout is 90 minutes.
- **F4/F7:** a "Skills/Rules" filter for repositories made for agent skills or rules files, and a fix so table rows carry the flag the filter needs.
- **F7:** archived repositories became a Hide/Show switch, and the AI filter is labelled "AI capabilities".

## Who

17 commits: Yue 11, Claude-assisted 6. 7 `[red]` commits.

## Against the plan

Met: the planned daily job became reliable here. F5 and F7 had shipped in sprint 1.

## Retro

**From the history:** the refresh-job fix came from a real failure. The daily run died during quota waits when the database connection dropped.

**For the team to answer:**
- How did you notice the refresh failing?
- Would an alert (issue #19) have caught it sooner?

**Richard:**

- How we noticed: Yue saw no refresh had succeeded on Dec 9 or 10 and read the Actions logs.
- Alert: yes. It would have flagged the first failed run the same day instead of two days later.

**Yue:**

- 
