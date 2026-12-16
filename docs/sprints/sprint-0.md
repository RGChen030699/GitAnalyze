# Sprint 0: Foundation

**Dates:** Sun Nov 22, 2026 · **Planned (PRD §5):** repo setup, CLAUDE.md, CI, empty app deployed, F0 client and schema · **Done when:** "a test calls a mocked GitHub response through the client and saves it"

## Plan

*Written up after the sprint from PRD §5 and the issues; the plan itself was set at the start.*

- **Goal:** Foundation: a working repo, rules for Claude, and a GitHub client every feature can share.
- **Scope:**
  - Repo, PRD and specs F0–F9, CLAUDE.md
  - F0 GitHub client (C1–C9) and database schema
  - CI pipeline and an empty app deployed
- **Done when:** A test calls a mocked GitHub response through the client and saves it.

## Shipped

- Repository, PRD and feature specs F0–F9 (`docs/prd/`), design doc, CLAUDE.md from `/init`.
- **F0 GitHub client core** (`backend/github_client/`), test first: auth and headers with provenance on every response (C1, C8), rate limits, retries and 202 handling, ETag caching and raw-file reads.
- **F1 parser, first cases:** `https://github.com/...` URLs, without a scheme, with `www.`, and with extra `/tree/...` paths.
- Main page with sample data, before the API was wired.
- HW4 deliverables.

## Who

27 commits: Richard 20, Yue 3, Claude-assisted 4. Four `[red]` commits, so TDD started here.

## Against the plan

Met: client, tests with mocked responses, CLAUDE.md. Deferred: the CI pipeline (it arrived in sprint 4, #8). The empty app's deploy wasn't recorded as its own commit.

## Retro

**From the history:** the client went in with retry, rate-limit and ETag handling before any feature used it, which later let every feature share one client (architecture decision 1).

**For the team to answer:** how was work split between you this day? What would you set up differently on day one?

**Richard:**

- How work was split: I set up most of the base (20 of 27 commits: the GitHub client and specs), and Yue started the F1 parser.
- Day one, differently: set up CI and the security gates on day one. We planned them for sprint 0, but they didn't arrive until sprint 4.

**Yue:**

- 
