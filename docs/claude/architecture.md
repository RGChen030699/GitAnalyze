<!-- Imported by CLAUDE.md. Edit here; keep it short: it loads into every session. -->

## Architecture

```
backend/
  config/            # Django settings, urls
  github_client/     # F0: the ONLY module that talks to GitHub
  repositories/      # models (repository, snapshots), on-demand fetch
  lookup/            # F1: input parsing + search endpoint
  health/            # F2
  ...                # one Django app per feature
  tests/fixtures/    # recorded GitHub JSON responses
frontend/
docs/prd/
```

Key decisions:
1. **One GitHub client.** All GitHub traffic goes through `github_client/`. It handles auth, rate limits, retries on 202/403/429, ETags, and redirects (F0 C1–C9). Views and other apps never call `requests`/`httpx` directly.
2. **Provenance travels with data.** Every client call returns `data`, `source` (the endpoint), `fetched_at`, and the request cost (F0 C8). Stored metrics keep these fields so F6 can display them.
3. **Pure logic stays separate from I/O.** Parsing, metric calculations, and ranking are pure functions in `services.py`/`parsing.py` modules that are unit-tested without the DB or network. Views stay thin.
4. **Cache-first.** Repos fetched less than 24h ago are served from Postgres (F1 L4). Rankings refresh daily, never in real time.
5. **Stable URLs.** `/repo/{owner}/{name}` and `/compare?repos=a/b,c/d` (F1 L7).
6. **Rules live on the backend.** `compute_status`, `single_maintainer`, `license_note`, and the star-spike rule are implemented in Django exactly per F2 and F8 G7. The frontend only renders their results and tones (design.md §16).
7. **One definitions file.** `metrics.yaml` drives info popovers, the `/about` dictionary, and verdict check explanations (F6). Don't hard-code metric descriptions anywhere else.
8. **PostgreSQL, not NoSQL.** The data is relational (repo → snapshots, releases, contributors) and queried as time series (window functions for stars gained). Raw GitHub payloads go in `JSONB` for flexibility.
