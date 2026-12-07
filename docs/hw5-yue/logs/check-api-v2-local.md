# /check-api v2: run on the local server

- **Date:** 2026-12-06
- **Skill version:** v2 (the user runs `probe.sh`; Claude judges the output)
- **Base URL:** `http://127.0.0.1:8000` (no argument given, so the local default)

## Command run by the user

```
!bash .claude/skills/check-api/probe.sh http://127.0.0.1:8000
```

## Full probe output

```
BASE http://127.0.0.1:8000
===== REQUEST
GET /api/rankings
status=200 type=application/json time=0.007265s bytes=133
--- body (first 400 bytes)
{"prepared":false,"tracked":0,"updated_at":null,"trending_updated_at":null,"count":0,"page":1,"limit":25,"languages":[],"results":[]}
===== REQUEST
GET /api/rankings?sort=gained
status=200 type=application/json time=0.001861s bytes=133
--- body (first 400 bytes)
{"prepared":false,"tracked":0,"updated_at":null,"trending_updated_at":null,"count":0,"page":1,"limit":25,"languages":[],"results":[]}
===== REQUEST
GET /api/rankings?window=30d
status=200 type=application/json time=0.001427s bytes=133
--- body (first 400 bytes)
{"prepared":false,"tracked":0,"updated_at":null,"trending_updated_at":null,"count":0,"page":1,"limit":25,"languages":[],"results":[]}
===== REQUEST
GET /api/rankings?period=daily
status=200 type=application/json time=0.001374s bytes=133
--- body (first 400 bytes)
{"prepared":false,"tracked":0,"updated_at":null,"trending_updated_at":null,"count":0,"page":1,"limit":25,"languages":[],"results":[]}
===== REQUEST
GET /api/rankings?trending=1
status=200 type=application/json time=0.001532s bytes=133
--- body (first 400 bytes)
{"prepared":false,"tracked":0,"updated_at":null,"trending_updated_at":null,"count":0,"page":1,"limit":25,"languages":[],"results":[]}
===== REQUEST
GET /api/rankings?lang=Python
status=200 type=application/json time=0.001392s bytes=133
--- body (first 400 bytes)
{"prepared":false,"tracked":0,"updated_at":null,"trending_updated_at":null,"count":0,"page":1,"limit":25,"languages":[],"results":[]}
===== REQUEST
GET /api/rankings?status=Active
status=200 type=application/json time=0.001676s bytes=133
--- body (first 400 bytes)
{"prepared":false,"tracked":0,"updated_at":null,"trending_updated_at":null,"count":0,"page":1,"limit":25,"languages":[],"results":[]}
===== REQUEST
GET /api/rankings?archived=0
status=200 type=application/json time=0.001374s bytes=133
--- body (first 400 bytes)
{"prepared":false,"tracked":0,"updated_at":null,"trending_updated_at":null,"count":0,"page":1,"limit":25,"languages":[],"results":[]}
===== REQUEST
GET /api/rankings?limit=10
status=200 type=application/json time=0.001488s bytes=133
--- body (first 400 bytes)
{"prepared":false,"tracked":0,"updated_at":null,"trending_updated_at":null,"count":0,"page":1,"limit":10,"languages":[],"results":[]}
===== REQUEST
GET /api/rankings?page=2
status=200 type=application/json time=0.001443s bytes=133
--- body (first 400 bytes)
{"prepared":false,"tracked":0,"updated_at":null,"trending_updated_at":null,"count":0,"page":2,"limit":25,"languages":[],"results":[]}
===== REQUEST
GET /api/rankings?sort=bogus
status=400 type=application/json time=0.000963s bytes=65
--- body (first 400 bytes)
{"detail":"sort must be one of: stars, gained, pushed, trending"}
===== REQUEST
GET /api/rankings?window=bogus
status=400 type=application/json time=0.000523s bytes=47
--- body (first 400 bytes)
{"detail":"window must be one of: 7d, 30d, 1y"}
===== REQUEST
GET /api/rankings?period=bogus
status=400 type=application/json time=0.000523s bytes=58
--- body (first 400 bytes)
{"detail":"period must be one of: daily, weekly, monthly"}
===== REQUEST
GET /api/rankings?trending=bogus
status=400 type=application/json time=0.001211s bytes=42
--- body (first 400 bytes)
{"detail":"trending must be one of: 0, 1"}
===== REQUEST
GET /api/rankings?status=bogus
status=400 type=application/json time=0.000525s bytes=68
--- body (first 400 bytes)
{"detail":"status must be one of: Active, Slowing, Quiet, Archived"}
===== REQUEST
GET /api/rankings?archived=bogus
status=400 type=application/json time=0.000638s bytes=42
--- body (first 400 bytes)
{"detail":"archived must be one of: 0, 1"}
===== REQUEST
GET /api/rankings?limit=3
status=400 type=application/json time=0.000524s bytes=50
--- body (first 400 bytes)
{"detail":"limit must be one of: 10, 25, 50, 100"}
===== REQUEST
GET /api/rankings?page=0
status=400 type=application/json time=0.000497s bytes=43
--- body (first 400 bytes)
{"detail":"page must be a positive number"}
===== REQUEST
GET /api/rankings?page=abc
status=400 type=application/json time=0.000621s bytes=43
--- body (first 400 bytes)
{"detail":"page must be a positive number"}
===== REQUEST
GET /api/repos/octocat/Hello-World
status=500 type=text/html; charset=utf-8 time=0.010562s bytes=96848
--- body (first 400 bytes)
<!DOCTYPE html>
<html lang="en">
<head>
  <meta http-equiv="content-type" content="text/html; charset=utf-8">
  <meta name="robots" content="NONE,NOARCHIVE">
  <title>MissingTokenError
          at /api/repos/octocat/Hello-World</title>
  <style>
    html * { padding:0; margin:0; }
    body * { padding:10px 20px; }
    body * * { padding:0; }
    body { font-family: sans-serif; background-color:#f
--- summary of the body above (computed locally, not a request)
not a JSON object with provenance
===== REQUEST
GET /api/repos/octocat/Hello-World
status=500 type=text/html; charset=utf-8 time=0.006040s bytes=96848
--- body (first 400 bytes)
<!DOCTYPE html>
<html lang="en">
<head>
  <meta http-equiv="content-type" content="text/html; charset=utf-8">
  <meta name="robots" content="NONE,NOARCHIVE">
  <title>MissingTokenError
          at /api/repos/octocat/Hello-World</title>
  <style>
    html * { padding:0; margin:0; }
    body * { padding:10px 20px; }
    body * * { padding:0; }
    body { font-family: sans-serif; background-color:#f
===== REQUEST
GET /api/repos/octocat/this-repo-does-not-exist-check-api
status=500 type=text/html; charset=utf-8 time=0.005822s bytes=97423
--- body (first 400 bytes)
<!DOCTYPE html>
<html lang="en">
<head>
  <meta http-equiv="content-type" content="text/html; charset=utf-8">
  <meta name="robots" content="NONE,NOARCHIVE">
  <title>MissingTokenError
          at /api/repos/octocat/this-repo-does-not-exist-check-api</title>
  <style>
    html * { padding:0; margin:0; }
    body * { padding:10px 20px; }
    body * * { padding:0; }
    body { font-family: sans-ser
===== REQUEST
GET /api/repos/only-owner
status=404 type=text/html; charset=utf-8 time=0.001581s bytes=4132
--- body (first 400 bytes)
<!DOCTYPE html>
<html lang="en">
<head>
  <meta http-equiv="content-type" content="text/html; charset=utf-8">
  <title>Page not found at /api/repos/only-owner</title>
  <meta name="robots" content="NONE,NOARCHIVE">
  <style>
    html * { padding:0; margin:0; }
    body * { padding:10px 20px; }
    body * * { padding:0; }
    body { font-family: sans-serif; background:#eee; color:#000; }
    body >
===== DONE
requests: rankings 19, repos 4
```

## Claude's report (as given in the session)

| Request | Expected | Actual | Verdict | Note |
|---|---|---|---|---|
| GET /api/rankings | 200 JSON results | 200 application/json 0.007s | PASS | `results: []`, `prepared: false` |
| GET /api/rankings?sort=gained | 200 JSON results | 200 application/json 0.002s | PASS | |
| GET /api/rankings?window=30d | 200 JSON results | 200 application/json 0.001s | PASS | |
| GET /api/rankings?period=daily | 200 JSON results | 200 application/json 0.001s | PASS | |
| GET /api/rankings?trending=1 | 200 JSON results | 200 application/json 0.002s | PASS | |
| GET /api/rankings?lang=Python | 200 JSON results | 200 application/json 0.001s | PASS | |
| GET /api/rankings?status=Active | 200 JSON results | 200 application/json 0.002s | PASS | |
| GET /api/rankings?archived=0 | 200 JSON results | 200 application/json 0.001s | PASS | |
| GET /api/rankings?limit=10 | 200 JSON results | 200 application/json 0.001s | PASS | Response shows `limit: 10` |
| GET /api/rankings?page=2 | 200 JSON results | 200 application/json 0.001s | PASS | Response shows `page: 2` |
| GET /api/rankings?sort=bogus | 400 JSON detail | 400 application/json 0.001s | PASS | "sort must be one of: stars, gained, pushed, trending" |
| GET /api/rankings?window=bogus | 400 JSON detail | 400 application/json 0.001s | PASS | "window must be one of: 7d, 30d, 1y" |
| GET /api/rankings?period=bogus | 400 JSON detail | 400 application/json 0.001s | PASS | "period must be one of: daily, weekly, monthly" |
| GET /api/rankings?trending=bogus | 400 JSON detail | 400 application/json 0.001s | PASS | "trending must be one of: 0, 1" |
| GET /api/rankings?status=bogus | 400 JSON detail | 400 application/json 0.001s | PASS | "status must be one of: Active, Slowing, Quiet, Archived" |
| GET /api/rankings?archived=bogus | 400 JSON detail | 400 application/json 0.001s | PASS | "archived must be one of: 0, 1" |
| GET /api/rankings?limit=3 | 400 JSON detail | 400 application/json 0.001s | PASS | "limit must be one of: 10, 25, 50, 100" |
| GET /api/rankings?page=0 | 400 JSON detail | 400 application/json 0.000s | PASS | "page must be a positive number" |
| GET /api/rankings?page=abc | 400 JSON detail | 400 application/json 0.001s | PASS | "page must be a positive number" |
| GET /api/repos/octocat/Hello-World | 200 JSON, summary lines empty | 500 text/html 0.011s | FAIL | Body starts `<!DOCTYPE html>`, title "MissingTokenError". Summary: "not a JSON object with provenance", so the provenance and null-not-0 checks couldn't run. |
| GET /api/repos/octocat/Hello-World (again) | 200, time ≤ first request | 500 text/html 0.006s | FAIL | Same `MissingTokenError` HTML page. It was faster, but both requests are errors, so the cache isn't tested. |
| GET /api/repos/octocat/this-repo-does-not-exist-check-api | 404 JSON detail, F1 wording | 500 text/html 0.006s | FAIL | Body starts `<!DOCTYPE html>`, title "MissingTokenError". Expected "We couldn't find a public repository at owner/name". |
| GET /api/repos/only-owner | 404 JSON body | 404 text/html 0.002s | FAIL | Body starts `<!DOCTYPE html>`, title "Page not found at /api/repos/only-owner" |

1. **Base URL:** http://127.0.0.1:8000
2. **Requests:** 19 to rankings and 4 to repos, within the limit of 10.
3. **Verdicts:** 19 PASS, 0 WARN, 4 FAIL, 0 UNVERIFIED. No request took more than 3 s.
4. **Most important FAIL:** `/api/repos/octocat/Hello-World` crashes with a 500 HTML page titled `MissingTokenError`. Two separate problems:
   - **The server can't reach GitHub.** The error name suggests the shell running `runserver` doesn't have `GITHUB_TOKEN` exported (`.env` isn't loaded automatically). Environment variables were not checked.
   - **Errors come back as HTML.** Even without a token, the API should answer with a JSON `detail`, not Django's HTML error page. The same goes for the `only-owner` 404.

The rankings database was empty (`prepared: false`, `tracked: 0`), so the valid-filter requests only show that each value is accepted, not that it filters correctly.

## Problems with v2

### 1. One root cause showed up as three separate FAILs

The three requests that reached the repo view all failed the same way: status 500 with the HTML title `MissingTokenError at /api/repos/...` (Hello-World twice, then `this-repo-does-not-exist-check-api`). The likely cause is that `GITHUB_TOKEN` wasn't exported in the shell running `runserver`. The table counts this as 3 of the 4 FAILs, which makes it look like three bugs. The fix is one export and a restart. The `only-owner` FAIL has a different cause, a URL route with no match.

**Change for v3:** after the table, group the FAILs by cause, for example "cause: MissingTokenError → P1, P2, P3", and count causes as well as rows.

### 2. The unknown-repo wording got FAIL when it was never tested

P3 expects a 404 with "We couldn't find a public repository at owner/name". The server raised `MissingTokenError` before it asked GitHub anything, so the code that handles a missing repo never ran. The run says nothing about whether the 404 or the F1 wording is right. Marking it FAIL claims something the output can't support.

**Change for v3:** if a request fails on an earlier error (500, or a missing-token or connection error) before the thing it checks can happen, give it UNVERIFIED and name that earlier error. Use FAIL only when the checked behaviour itself is visibly wrong.

### 3. The cache check had nothing to compare

P2 is only meaningful if P1 succeeded and stored the repo. P1 returned 500, so nothing was cached, and P2 just hit the same crash again. P2 was faster (0.006 s vs 0.011 s), but that is the second render of the same error page, not a cache hit. The provenance and null-not-0 checks on P1 couldn't run either: the summary said "not a JSON object with provenance".

**Change for v3:** P2 depends on P1. If P1 isn't 200 JSON, mark P2's cache check UNVERIFIED ("P1 failed, nothing to cache"), and mark P1's provenance and null-not-0 checks UNVERIFIED too, instead of folding them into one FAIL.

### 4. The only-owner FAIL rested on a rule that isn't written anywhere

P4 (`/api/repos/only-owner`) returned 404 `text/html` titled "Page not found". The skill's expected-results table says "404 with a JSON body, never an HTML page". But that comes only from the skill itself. Neither the F1 spec nor CLAUDE.md says that unmatched `/api/` paths must return JSON. The 404 status was correct. The FAIL came from a rule Claude applied that no project document backs up.

**Change for v3:** either add the rule to the project ("every `/api/` response, including unmatched routes, is JSON") and cite it, or check only the status for P4 and mark the HTML body WARN, with a note that no rule requires JSON there.
