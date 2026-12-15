# Sprint 3: A reliable daily job and better browsing

**Dates:** Thu Dec 11, 2026 · **Planned (PRD §5):** F5 compare and export, F7 top repositories, F0 daily job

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
