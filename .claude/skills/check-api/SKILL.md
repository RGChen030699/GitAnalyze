---
name: check-api
description: Read-only check of the GitAnalyze HTTP API contract (GET /api/rankings and GET /api/repos/<owner>/<name>) against a running server, local by default or the live Vercel site. Use when asked whether the API behaves, after a backend change or a deploy. Reports status codes, JSON error bodies, the unknown-repo 404, provenance, null-not-0 and response times in one table.
argument-hint: "[base-url, default http://127.0.0.1:8000]"
allowed-tools: Read, Grep, Bash(curl -s:*), Bash(jq:*), Bash(mktemp -d)
---

# /check-api [base-url] (v1)

## Hard rules
- GET only, with `curl -s`. Never send a token or an `Authorization` header. Never use `-v` or `--trace`.
- **At most 10 requests to `/api/repos/` per run**, because each one may spend GitHub quota. Count them as you go, and stop at 10.
- Never print tokens or environment variables (`env`, `printenv`, `echo $…`). Never read `.env`.
- Never change code, tests, docs or the database. Don't start or stop servers.

## 1. Setup
- Base URL is `$ARGUMENTS`, or `http://127.0.0.1:8000` when it's empty. Accept only that URL or `https://gitanalyze-eta.vercel.app`; for anything else, stop and ask.
- Read `backend/rankings/params.py` for the valid values, and read the unknown-repo wording in `docs/prd/F1-repository-lookup.md`.
- Store each body in a `mktemp -d` folder: `curl -s -o "$DIR/n.json" -w '%{http_code} %{content_type} %{time_total}\n' "<url>"`.
- If the first request fails to connect, stop. Tell the user to run `python backend/manage.py runserver`.

## 2. Requests
**Rankings** (no request cap):
1. No params, and one valid value for each param in `params.py`: expect 200 with JSON `results`.
2. One invalid value for each of `sort`, `window`, `period`, `trending`, `status`, `archived` and `limit`, plus `page=0` and `page=abc`: expect 400 with JSON `{"detail": …}` that names the param and its allowed values.

**Repo detail** (at most 10):
3. A known repo: the first `full_name` from request 1. Expect 200.
4. The same repo again. Expect 200 and a faster response, because it's served from the cache.
5. `/api/repos/octocat/this-repo-does-not-exist-check-api`. Expect 404 with JSON `detail` in the F1 wording.
6. A malformed path, `/api/repos/only-owner`. Expect a 404 with a JSON body, never an HTML page.

## 3. What to check on each response
- **Status code** matches the expected one.
- **Errors are JSON:** content type `application/json`, with a non-empty `detail`. An HTML body is always FAIL.
- **Provenance** (request 3): each non-null value with an entry in `provenance` has both `source` and `fetched_at`. Use `jq '.provenance | to_entries[] | select(.value != null and (.value.source == null or .value.fetched_at == null))'`.
- **Null, never 0** (request 3): a null value has a null provenance (F6 P1). A value of `0` with a null provenance is FAIL, because a real 0 has a source.
- **Time:** report `time_total` for every request. Over 3 s is WARN; that threshold is this skill's, not the spec's.

## 4. Output
One table:

| Request | Expected | Actual | Verdict | Note |
|---|---|---|---|---|
| GET /api/rankings?sort=bogus | 400 JSON detail | 400 application/json 0.04s | PASS | "sort must be one of: …" |

- Verdict is PASS, WARN or FAIL. Quote the actual `detail` text for every error.
- After the table, give:
  1. The base URL.
  2. Requests sent, split into rankings and repos (repos must be 10 or fewer).
  3. Counts per verdict.
  4. The most important FAIL.
