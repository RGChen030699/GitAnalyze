# Plan: maintainer-only authentication (Django admin)

**Why:** P3 requires authentication ("Auth.js/NextAuth, Clerk, or equivalent"). GitAnalyze is a public dashboard by design: anyone can use it without an account. So authentication protects the **maintainer** side instead, a Django admin that only the two team members can sign in to. Visitors never see a login.

**Roles:** visitor (public dashboard and API, no account) and maintainer (signed in, manages the watch list).

## Requirements

| Id | Requirement |
|---|---|
| AUTH1 | `/admin/` and every admin page redirect anonymous visitors to the login page. |
| AUTH2 | The public dashboard and `/api/*` never ask for a login. |
| AUTH3 | A signed-in maintainer sees the tracked repositories, searchable by name and filterable by status, language and archived. |
| AUTH4 | A maintainer can queue a fresh AI scan or health fetch for selected repositories; the data refreshes on the next report open or daily job (no GitHub calls inside the request). |
| AUTH5 | GitHub data in the admin is read-only, and repositories can't be added by hand (the daily job and lookups add them). |
| AUTH6 | In production, session and CSRF cookies are HTTPS-only, and Django trusts Vercel's HTTPS header so the login form's CSRF check passes. |
| AUTH7 | The backend's Vercel routes send `/admin/*` and `/static/*` to Django, and the admin's CSS and JS are served (whitenoise). |

## Not in scope

- Visitor accounts or sign-in on the dashboard (deliberately public).
- Login rate limiting. Django's password hashing applies; add `django-axes` if the admin URL gets abuse.

## Steps

1. Tests for AUTH1–AUTH7 (`[red]`). `test_H7_root_vercel_json_routes_api_to_the_entry_point_only` changes: it pinned the old API-only routes, and AUTH7 adds two.
2. `repositories/admin.py`, security settings, whitenoise, routes (`[green]`).
3. Each maintainer creates an account locally: `python backend/manage.py createsuperuser` against Neon. Never through chat or CI.
