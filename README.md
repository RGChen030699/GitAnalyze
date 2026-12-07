# GitAnalyze

GitAnalyze shows real GitHub data about open-source repositories and AI skills, so you can tell whether each one is alive, maintained and trustworthy before you adopt it. You can look up a repository, compare up to three side by side, and browse rankings. Every number is shown with its source and the time it was fetched.

**Live site:** https://gitanalyze-eta.vercel.app

## Features

Specs are in [`docs/prd/`](docs/prd/). The status below comes from reading the code. Only F2 and F4 have been audited against their specs (see [`docs/hw5-yue/logs/`](docs/hw5-yue/logs/)).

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

## Data sources and non-goals

GitAnalyze reads only the GitHub REST and GraphQL APIs, `raw.githubusercontent.com`, and the GitHubTrendingRSS feed.

What it doesn't do (from [PRD §6](docs/prd/PRD.md)):

- **No scraping** of github.com pages. GitHub Trending is read only through the RSS feed.
- **No usage numbers.** GitHub has no usage data, so it shows adoption signals such as forks and contributors instead.
- **No quality score for AI skills.** It shows trust signals, never a verdict.
- No real-time data (rankings refresh daily), no 5- or 10-year ranking windows, and no use of the stargazer list endpoint, GH Archive, BigQuery, ClickHouse or OSS Insight data.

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
node --test frontend/tests/data.test.js   # frontend data layer

ruff check . && ruff format --check .
mypy backend
```

Tests use recorded GitHub responses in `backend/tests/fixtures/` and never call the live API. [TODO: no workflow in `.github/workflows/` runs the tests on push.]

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
  tests/               pytest suite and recorded fixtures
frontend/              static pages and scripts, plus their vercel.json
docs/prd/              PRD and feature specs F0–F9
docs/design.md         design tokens, components and copy
.github/workflows/     daily rankings refresh
```

## Deployment

The app runs on Vercel as two parts:

- **Backend:** the root `vercel.json` builds `api/index.py` with `@vercel/python` and routes `/api/*` to Django.
- **Frontend:** `frontend/vercel.json` serves the static pages, maps `/repo/:owner/:name`, `/compare` and `/about` to their HTML files, and forwards `/api/*` to `https://gitanalyze-backend.vercel.app`.

On Vercel, `DEBUG` is off by default, and `DJANGO_SECRET_KEY` must be set. The database is set with `DATABASE_URL` (the workflow describes it as a Neon connection URL). [TODO: the Vercel project settings, such as each project's root directory and environment variables, aren't in the repo.]

**Daily refresh.** `.github/workflows/refresh-rankings.yml` runs at 9:00 UTC, with backup checks at 9:25 and 9:50 that run only if no refresh has succeeded that day. It can also be started by hand. It runs `refresh_rankings --limit 1000`, `refresh_trending` and `refresh_ai` against the production database. It needs the repository secrets `DATABASE_URL` and `GH_API_TOKEN`; the token is passed to the app as `GITHUB_TOKEN`, because GitHub doesn't allow secret names that start with `GITHUB_`.

## Team

Yue and Richard Chen.
