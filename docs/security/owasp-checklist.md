# OWASP Top 10:2025 checklist for GitAnalyze

How GitAnalyze handles each OWASP Top 10:2025 category, with evidence in the code or CI. **Gap**
marks a known, accepted risk and what would close it. Review this when a change touches auth,
settings, outbound requests, parsing of outside data, or dependencies. The `security-reviewer`
agent checks changes against this file.

Threat model in one line: the dashboard and API are public and read-only; the only secrets are the
GitHub token, the database URL and the Django secret key; the only accounts are the two
maintainers' admin logins.

| # | Category | Status |
|---|---|---|
| A01 | Broken Access Control (incl. SSRF) | Covered |
| A02 | Security Misconfiguration | Covered |
| A03 | Software Supply Chain Failures | Covered |
| A04 | Cryptographic Failures | Covered |
| A05 | Injection | Covered |
| A06 | Insecure Design | Covered, one gap |
| A07 | Authentication Failures | Covered, one gap |
| A08 | Software or Data Integrity Failures | Covered |
| A09 | Security Logging and Alerting Failures | Partly covered |
| A10 | Mishandling of Exceptional Conditions | Covered |

## A01 Broken Access Control (incl. SSRF)

- The public API is GET-only: no view defines a write method, and CORS allows only `GET, OPTIONS` from `FRONTEND_ORIGIN` (`backend/config/cors.py`).
- Every admin page requires a staff login; visitors are redirected to the sign-in page (`test_AUTH1_*`). "Run full refresh now" is a CSRF-protected POST for maintainers only, refused while a run is active or within an hour of the last; it uses its own token limited to starting this repo's workflows (`GITHUB_DISPATCH_TOKEN`, `test_FR1_*`–`test_FR9_*`). Repositories can't be added by hand, and GitHub data is read-only in the admin (`test_AUTH5_*`).
- SSRF: outbound requests only go to fixed hosts (`api.github.com`, `raw.githubusercontent.com`, the Trending feed). User input only fills URL path segments, which are percent-encoded (`github_client/client.py`), and the forbidden stargazers endpoint is blocked in the client (F0 C10).

## A02 Security Misconfiguration

- DEBUG defaults to off on Vercel, and the app refuses to start without `DJANGO_SECRET_KEY` when DEBUG is off (`config/settings.py`).
- `ALLOWED_HOSTS` is explicit; DRF renders JSON only (no browsable API); responses carry `X-Frame-Options: DENY` and `X-Content-Type-Options: nosniff`.
- Settings come from environment variables; `.env` is git-ignored, Claude is denied reading it (`.claude/settings.json`), and a hook blocks any edit to it.

## A03 Software Supply Chain Failures

- `pip-audit` checks runtime and dev requirements on every PR, on every push and weekly (`.github/workflows/security.yml`).
- New dependencies need a stated reason (CLAUDE.md), and each one in `requirements.txt` carries its reason as a comment.
- gitleaks is pinned to an exact version and scans the full history.
- Every GitHub Action is pinned to a full commit SHA with its version in a comment, so a moved tag can't change what CI runs (`test_A03_*`, #16). Dependabot (`.github/dependabot.yml`) proposes weekly updates for the pins and for pip requirements, as PRs that CI and the security gates check.

## A04 Cryptographic Failures

- HTTPS everywhere: Vercel serves HSTS (`max-age=63072000; includeSubDomains; preload`).
- Session and CSRF cookies are `Secure` in production, and Django trusts Vercel's `X-Forwarded-Proto` (`test_AUTH6_*`).
- Admin passwords are hashed by Django (PBKDF2); the hosted database connection is forced to `sslmode=require` (`config/settings.py`).

## A05 Injection

- SQL: all queries go through the Django ORM; there is no raw SQL (`.raw`, `cursor()`, `.extra`, `RawSQL`) anywhere in `backend/`.
- XSS: READMEs from strangers are rendered to HTML and cleaned with an allow-list sanitizer (`nh3`, `repositories/readme_render.py`); Django templates auto-escape.
- XML: the third-party Trending feed is parsed with `defusedxml`, which refuses entity tricks (`test_SEC_parse_rejects_xml_entity_tricks`, bandit B314).
- YAML: SKILL.md headers use `yaml.safe_load` only (`ai_capabilities/rules.py`).

## A06 Insecure Design

- No visitor accounts by design: there is no personal data to protect, and nothing to take over.
- Cache-first: a looked-up repository is served from the database for 24 hours (F1 L4), and rankings refresh once a day, never per request.
- Refresh limit: each IP address gets **25 full refreshes per hour** (IPv6 counts per /64 block, since one visitor usually holds a whole /64). A full refresh is a lookup that goes to GitHub: a new or stale repository, or a stale health or AI panel. Opening an up-to-date repository is free. Over the limit, a stored repository is served as it is, and an unknown one gets a `429` with `Retry-After` (`repositories/refresh_limit.py`, `test_RL1`–`test_RL12`).
- One counter row per address in the database (`refresh_counter`), locked with `select_for_update` while it is checked and bumped, so parallel requests queue instead of all passing, and the limit holds across every serverless instance. It keys on `x-real-ip`, which Vercel overwrites, so a client can't fake it; this was measured through the dashboard's `/api` proxy. Addresses are stored only as a salted HMAC. Expired rows are deleted by the daily job (`prune_refresh_counters`).
- The limit fails open only if its table is missing (migration not yet run); any other database error propagates.
- **Gap:** the limit is per address, with no global ceiling, so a client with many addresses could still spend the GitHub budget. Close it with a global hourly cap on full refreshes.

## A07 Authentication Failures

- Django's password validators are on: similarity, minimum length, common passwords and numeric-only.
- Maintainer accounts are created only from a terminal (`createsuperuser`), never through the web or CI; the E2E maintainer password is random per run and masked in logs.
- **Gap:** no lockout after failed admin logins. With two accounts and strong passwords the risk is low. Close it with `django-axes` if the admin URL draws attempts.

## A08 Software or Data Integrity Failures

- Every change to `main` goes through CI: lint, types, migrations on PostgreSQL 16, tests with a 95% coverage gate, and E2E (`.github/workflows/ci.yml`).
- Committed migrations are never edited (CLAUDE.md), and a Claude Code hook blocks the edit (`.claude/hooks/protect_files.py`).
- Every number carries its source endpoint and fetch time (F0 C8 / F6), so stale or wrong data is visible.

## A09 Security Logging and Alerting Failures

- Admin actions are recorded in Django's admin log (`django_admin_log`); Vercel keeps request and runtime logs.
- **Gap:** no alerting on failed logins or error spikes. Acceptable for a two-person class project; for production, add `django-axes` logging and a Vercel log drain with alerts.

## A10 Mishandling of Exceptional Conditions

- Specific exceptions only (`InvalidRepoInput`, `RepoNotFound`, `RateLimited`); no bare `except:` (CLAUDE.md, enforced by ruff).
- Fails closed: a missing secret key stops the app; admin pages without a session redirect to login; an unknown repository returns a JSON 404.
- With DEBUG off, users never see tracebacks; the GitHub client retries 202/403/429 with backoff and never sleeps inside a web request.
- Missing data shows as "N/A", never as `0` (CLAUDE.md), so a failed fetch can't pass for a real value.
