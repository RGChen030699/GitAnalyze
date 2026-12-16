# Architecture

```mermaid
flowchart LR
    visitor(["Visitor<br/>no account"])
    maintainer(["Maintainer<br/>staff login"])

    subgraph vercel_fe["Vercel: gitanalyze-frontend"]
        fe["Static pages<br/>index / repo / compare / about<br/>HTML + vanilla JS"]
    end

    subgraph vercel_be["Vercel: gitanalyze-backend (Django 5 + DRF)"]
        api["Public API<br/>GET /api/rankings<br/>GET /api/repos/owner/name"]
        limit["Refresh limit<br/>50 full refreshes / hour / IP"]
        admin["Admin /admin/<br/>login required"]
        gh["github_client<br/>the only module that calls GitHub<br/>auth, rate limits, retries, ETags"]
    end

    db[("Neon PostgreSQL 16<br/>repositories, snapshots,<br/>refresh_counter, auth")]

    subgraph github_src["GitHub (data sources)"]
        rest["REST API"]
        raw["raw.githubusercontent.com"]
        rss["GitHub Trending RSS"]
    end

    subgraph actions["GitHub Actions"]
        daily["Daily refresh<br/>rankings, trending, AI scan,<br/>prune counters"]
        ci["CI on every PR<br/>ruff, mypy, pytest 95% gate,<br/>node tests, Playwright E2E"]
        sec["Security gates<br/>gitleaks, pip-audit, bandit"]
    end

    visitor -->|HTTPS| fe
    fe -->|"/api rewrite"| api
    maintainer -->|"Admin button"| admin
    api --> limit
    limit -->|"cache miss or stale"| gh
    api -->|"cache-first, 24h"| db
    admin --> db
    gh --> db
    gh --> rest
    gh --> raw
    gh --> rss
    daily --> gh
    daily --> db
    ci -.->|"merge to main"| vercel_fe
    ci -.->|"merge to main"| vercel_be
    sec -.-> ci
```

## How a request flows

1. **A visitor** opens the dashboard on the frontend project. It's static HTML and JavaScript, with no build step.
2. The pages call `/api/...` on their own domain. The frontend's `vercel.json` rewrites that to the **backend project** (Django REST Framework). Vercel still passes the visitor's real IP address through, which the refresh limit relies on.
3. **Cache-first:** a repository fetched within 24 hours is served straight from **Neon PostgreSQL**, with the source and fetch time of every number (F6).
4. A lookup that has to go to GitHub (new or stale) counts as a **full refresh**: 50 per hour per IP address. It then goes through `github_client/`, the only code that talks to GitHub. The client handles auth, rate limits, retries on 202/403/429, and ETags.
5. **Maintainers** use the **Admin** button to reach the Django admin (staff login). From there they search the watch list and queue AI rescans or health refetches.

## Background work

- **Daily refresh** (`.github/workflows/refresh-rankings.yml`): rankings for 17 languages, GitHub Trending, AI capability scans, and pruning of expired refresh-limit counters, all against the production database.
- **On every pull request:** CI (`ci.yml`) runs lint, types, migrations on PostgreSQL 16, tests with a 95% coverage gate, frontend tests, and Playwright end-to-end tests. Security gates (`security.yml`) run gitleaks, pip-audit and bandit.
- **Deploys:** Vercel builds a preview for every branch, and deploys to production when a PR merges to `main`.

## Design decisions

See the key decisions in [`docs/claude/architecture.md`](claude/architecture.md): one GitHub client, provenance with every value, pure logic kept apart from I/O, cache-first, stable URLs, rules on the backend, one definitions file, and PostgreSQL.
