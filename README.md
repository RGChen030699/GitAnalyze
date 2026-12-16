# GitAnalyze

[![CI](https://github.com/RGChen030699/GitAnalyze/actions/workflows/ci.yml/badge.svg)](https://github.com/RGChen030699/GitAnalyze/actions/workflows/ci.yml)
[![Security](https://github.com/RGChen030699/GitAnalyze/actions/workflows/security.yml/badge.svg)](https://github.com/RGChen030699/GitAnalyze/actions/workflows/security.yml)

GitAnalyze shows real GitHub data about open-source repositories and AI skills, so you can tell whether each one is alive, maintained and trustworthy before you adopt it. You can look up a repository, compare up to three side by side, and browse rankings. Every number is shown with its source and the time it was fetched.

**Live site:** https://gitanalyze-eta.vercel.app  
**Video walkthrough:** https://youtu.be/_Kz5biR2WbU  
**Blog posts:** [How to check an open-source repo or AI skill before you adopt it](https://dev.to/kmegamind/how-to-check-an-open-source-repo-or-ai-skill-before-you-adopt-it-in-2026-4omg) (Yue) · [Building GitAnalyze with Claude Code](https://dev.to/rgchen030699/building-gitanalyze-with-claude-code-58og) (Richard)

## Features

Specs are in [`docs/prd/`](docs/prd/). The status below comes from reading the code.

| Feature | Status | In the code |
|---|---|---|
| **F0** GitHub data foundation | Done | One GitHub client (`backend/github_client/`), models with provenance, and the daily refresh commands `refresh_rankings`, `refresh_trending` and `refresh_ai` |
| **F1** Repository lookup | Partial | Pasted links and `owner/name` open a report or comparison. Name suggestions search only the repositories already in the rankings, not all of GitHub |
| **F2** Health summary | Partial | Status, releases, contributors, license and archived are shown. Known gaps from the F2 audit: a tag-only repository shows "No releases.", and "Fork of" isn't built |
| **F3** Star history | Done | Weekly star history is stored and charted on the report and compare pages |
| **F4** AI capabilities and trust signals | Partial | Skill detection and trust signals are built. Open issues: [#3](https://github.com/RGChen030699/GitAnalyze/issues/3), [#4](https://github.com/RGChen030699/GitAnalyze/issues/4) |
| **F5** Compare and export | Done | `/compare` for 2–3 repositories, with CSV and Excel download |
| **F6** Metric provenance | Done | Source and fetch time on every metric. Definitions live in `frontend/metrics.js`, and `/about` is the glossary page |
| **F7** Top repositories | Done | Rankings with language, status and archived filters, a result limit, and paging |
| **F8** Stars-gained ranking | Done | Stars gained over 7 days, 30 days or 1 year, plus GitHub Trending (daily, weekly, monthly) |
| **F9** Issue and PR trends | Partial | Only the decision brief's "Will my bug reports get answered?" rule exists, and its inputs aren't collected yet, so it always shows N/A. Issue and PR counts and charts are not built |

## Architecture

```mermaid
flowchart LR
    visitor(["Visitor<br/>no account"])
    maintainer(["Maintainer<br/>staff login"])

    subgraph vercel_fe["Vercel: gitanalyze-frontend"]
        fe["Static pages<br/>index / repo / compare / about<br/>HTML + vanilla JS"]
    end

    subgraph vercel_be["Vercel: gitanalyze-backend (Django 5 + DRF)"]
        api["Public API<br/>GET /api/rankings<br/>GET /api/repos/owner/name"]
        limit["Refresh limit<br/>25 full refreshes / hour / IP"]
        admin["Admin /admin/<br/>login required<br/>out-of-schedule refreshes"]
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
    admin -.->|"Run full refresh now"| daily
    daily --> gh
    daily --> db
    ci -.->|"merge to main"| vercel_fe
    ci -.->|"merge to main"| vercel_be
    sec -.-> ci
```

How requests flow, the background jobs and the design decisions: [docs/architecture.md](docs/architecture.md).

## Security and access

**The dashboard is public by design.** Anyone can browse rankings, open reports and compare repositories without an account. The data is public GitHub data, so visitor accounts would add friction without protecting anything.

**Authentication protects the maintainer side.** The Django admin at [`/admin/`](https://gitanalyze-backend.vercel.app/admin/) needs a staff login; the **Admin** button in the dashboard header opens it. That gives two roles:

| Role | Can |
|---|---|
| Visitor (no account) | Browse rankings, open reports, compare, export |
| Maintainer (staff login) | Search and filter the watch list, queue AI rescans and health refetches, start a full refresh (at most once an hour) |

Maintainer accounts are created only from a terminal (`python backend/manage.py createsuperuser`), never through the web. In production, cookies are HTTPS-only, and GitHub data is read-only in the admin.

**Refresh limit.** Each IP address gets 25 full refreshes per hour. A full refresh is a lookup that sends the backend to GitHub. Opening an up-to-date repository is free, and over the limit, a stored repository is still shown with its last fetch time. This keeps one visitor from draining the shared GitHub token budget.

**Checks on every change.**
- `ci.yml`: lint, format, types, migrations on PostgreSQL 16, backend tests with a 95% coverage gate, frontend tests, and Playwright end-to-end tests.
- `security.yml`: gitleaks (secrets, full history), pip-audit (dependencies) and bandit (static analysis), also weekly.

**Docs and tools.**
- [OWASP Top 10:2025 checklist](docs/security/owasp-checklist.md), including the known gaps.
- [Definition of Done](docs/security/definition-of-done.md).
- A read-only `security-reviewer` Claude agent (`.claude/agents/`).
- Claude Code auto memory, on and in use: [docs/memory/](docs/memory/).
- Claude Code hooks that block edits to `.env` files and to committed migrations (`.claude/hooks/`).

## Data sources and non-goals

GitAnalyze reads only the GitHub REST and GraphQL APIs, `raw.githubusercontent.com`, and the GitHubTrendingRSS feed.

## Tech stack

- **Backend:** Python 3.12, Django 5, Django REST Framework
- **Database:** PostgreSQL, or SQLite locally when no database is configured
- **Frontend:** static HTML and JavaScript pages in `frontend/`, no build step
- **Testing:** pytest, pytest-django and `responses` for the backend, `node --test` for `frontend/data.js`
- **Quality:** ruff for lint and format, mypy for type checks

## Run it locally

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt       # includes requirements.txt

export GITHUB_TOKEN=<your token>          # classic or fine-grained; read-only access to public repositories is enough

python backend/manage.py migrate
python backend/manage.py runserver
```

Then open http://127.0.0.1:8000/. When `DEBUG` is on, which is the default off Vercel, Django serves the pages from `frontend/` at `/`, `/repo/<owner>/<name>`, `/compare` and `/about`, so the pages and `/api/` share one origin.

- **`.env` is not loaded automatically.** There is no dotenv dependency, so export variables in your shell. Without `GITHUB_TOKEN`, repository lookups fail with `MissingTokenError`.
- **Database:** with no `DATABASE_URL` or `POSTGRES_DB` set, the app uses SQLite at `backend/db.sqlite3`. Set `DATABASE_URL`, or `POSTGRES_DB` with `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST` and `POSTGRES_PORT`, to use PostgreSQL. The same applies to pytest.
- **Rankings start empty.** To fill them, run `python backend/manage.py refresh_rankings`, then `refresh_trending` and `refresh_ai`.

## Tests and quality

```bash
python -m pytest                          # all backend tests (use the venv's python)
python -m pytest -k parse_repo_input      # by name
python -m pytest --cov --cov-fail-under=95   # with the coverage gate CI uses
node --test frontend/tests/*.js           # frontend tests (the glob is required)

ruff check . && ruff format --check .
mypy backend

# end-to-end: start Django on :8000 and `python e2e/serve.py` on :8766 first
pip install -r requirements-e2e.txt && python -m playwright install chromium
python -m pytest -c e2e/pytest.ini -p no:django e2e
```

Turn on the pre-commit checks once per clone. They scan each commit for secrets with gitleaks before it is made:

```bash
pre-commit install
```

Tests use recorded GitHub responses in `backend/tests/fixtures/` and never call the live API. CI runs all of the above on every pull request (see [Security and access](#security-and-access)).

## Project structure

```
api/index.py           Vercel entry point for the Django app
backend/
  config/              settings, URLs, local frontend serving
  github_client/       the only code that talks to GitHub
  repositories/        models, on-demand fetch, report data, refresh commands
  rankings/            /api/rankings
  lookup/              parsing of pasted links and names (the pages parse input themselves)
  health/              status rule
  ai_capabilities/     AI skill detection rules
  templates/, static/   the maintainer admin's look (GitAnalyze tokens, light/dark)
  tests/               pytest suite and recorded fixtures
frontend/              static pages and scripts, plus their vercel.json
e2e/                   Playwright end-to-end tests, local server and seed
docs/prd/              PRD and feature specs F0–F9
docs/design.md         design tokens, components and copy
docs/architecture.md   architecture diagram and request flow
docs/claude/           CLAUDE.md modules (imported by CLAUDE.md)
docs/security/         OWASP checklist and Definition of Done
docs/sprints/          sprint summaries, plan vs actual
.claude/               Claude Code agents, skills, hooks and settings
.github/workflows/     CI, security gates and the daily rankings refresh
```

## Deployment

The app runs on Vercel as two parts:

- **Backend:** the root `vercel.json` builds `api/index.py` with `@vercel/python` and routes `/api/*`, `/admin/*` and `/static/*` to Django. `whitenoise` serves the admin's static files.
- **Frontend:** `frontend/vercel.json` serves the static pages, maps `/repo/:owner/:name`, `/compare` and `/about` to their HTML files, and forwards `/api/*` to `https://gitanalyze-backend.vercel.app`.

On Vercel, `DEBUG` is off by default, and `DJANGO_SECRET_KEY` must be set. Nothing runs migrations at build time: after a change adds one, run `python backend/manage.py migrate` against the production database from a terminal. The database is set with `DATABASE_URL` (the workflow describes it as a Neon connection URL).

**Daily refresh.** `.github/workflows/refresh-rankings.yml` runs at 9:00 UTC, with backup checks at 9:25 and 9:50 that run only if no refresh has succeeded that day. It can also be started by hand. It runs `refresh_rankings --limit 1000`, `refresh_trending` and `refresh_ai` against the production database, then `prune_refresh_counters` to delete expired refresh-limit rows. It needs the repository secrets `DATABASE_URL` and `GH_API_TOKEN`; the token is passed to the app as `GITHUB_TOKEN`, because GitHub doesn't allow secret names that start with `GITHUB_`.

## License

[MIT](LICENSE)
