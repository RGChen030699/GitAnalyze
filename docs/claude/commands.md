<!-- Imported by CLAUDE.md. Edit here; keep it short: it loads into every session. -->

## Tech stack

- **Backend:** Python 3.12, Django 5, Django REST Framework
- **Database:** PostgreSQL 16 (raw GitHub payloads stored in `JSONB`)
- **Frontend:** static HTML + vanilla JavaScript (no build step), in `frontend/`; unit tests with `node --test`
- **Testing:** pytest + pytest-django; `responses` (or recorded fixtures) for HTTP mocking
- **Lint/format:** ruff (lint + format), mypy for type checks
- **Data sources:** GitHub REST/GraphQL API, `raw.githubusercontent.com`, GitHubTrendingRSS feed (only these)

## Commands

Run everything from the repo root.

```bash
# setup (requirements-dev.txt includes requirements.txt)
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

# run (manage.py lives in backend/)
python backend/manage.py migrate
python backend/manage.py runserver
python backend/manage.py makemigrations

# test (run before every commit); use `python -m pytest` so the venv's pytest is used
python -m pytest                                                  # all tests
python -m pytest backend/tests/test_smoke.py::test_project_settings_load  # one test
python -m pytest -k parse_repo_input                              # by name

# quality
ruff check . && ruff format --check .
mypy backend

# frontend unit tests (the glob is required; a bare directory runs none)
node --test frontend/tests/*.js

# coverage gate, as CI runs it (app code only; see .coveragerc)
python -m pytest --cov --cov-fail-under=95

# end-to-end: needs Django on :8000 and `python e2e/serve.py` on :8766 (see .github/workflows/ci.yml)
pip install -r requirements-e2e.txt && python -m playwright install chromium
python -m pytest -c e2e/pytest.ini -p no:django e2e
```

Claude Code hooks (`.claude/settings.json`, scripts in `.claude/hooks/`): before an edit, block
`.env` files and committed migrations; after a Python edit, run `ruff format` and `ruff check --fix`
and report anything left; before Claude finishes a turn that changed Python, run `python -m pytest -q -x`
and block finishing while it is red (`run_tests_on_stop.py`, uses `.venv/bin/python` if present).

CI (`.github/workflows/ci.yml`) runs all of the above on every pull request; `security.yml` adds
gitleaks, pip-audit and bandit. Run the checks locally before pushing.

### Environment gotchas (found by `/init`)

- `backend/` is the Python import root (`pythonpath` in `pytest.ini`; `manage.py` lives there). Import `config.settings`, **not** `backend.config.settings`.
- All settings live in `backend/config/settings.py` and come from environment variables listed in `.env.example`.
- **`.env` is not loaded automatically.** There is no dotenv dependency, so export variables in the shell.
- `POSTGRES_DB` selects the database: PostgreSQL when set, otherwise SQLite at `backend/db.sqlite3`. **This applies to pytest too.** An exported `POSTGRES_DB` makes tests hit Postgres.
- DRF renders JSON only (`DEFAULT_RENDERER_CLASSES`), so the browsable API is off.
- Tooling targets Python 3.12 with 100-character lines (`ruff.toml`, `mypy.ini`). There is no `pyproject.toml`: Vercel's Python builder would install from it instead of `requirements.txt`.
