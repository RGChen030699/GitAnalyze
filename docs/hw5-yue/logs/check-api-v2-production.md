# /check-api v2: run on production

- **Date:** 2026-12-06
- **Skill version:** v2 (the user runs `probe.sh`; Claude judges the output)
- **Base URL:** `https://gitanalyze-eta.vercel.app`

## Command run by the user

```
!bash .claude/skills/check-api/probe.sh https://gitanalyze-eta.vercel.app
```

## Full probe output

The session transcript showed `<` and `>` as `&lt;` and `&gt;` in the last block. They are written here as the probe printed them.

```
BASE https://gitanalyze-eta.vercel.app
===== REQUEST
GET /api/rankings
status=200 type=application/json time=4.091135s bytes=16950
--- body (first 400 bytes)
{"prepared":true,"tracked":1625,"updated_at":"2026-12-06T18:31:39.465438Z","trending_updated_at":"2026-12-06T18:59:13.406278Z","count":1625,"page":1,"limit":25,"languages":[{"name":"Python","count":113},{"name":"TypeScript","count":113},{"name":"Go","count":106},{"name":"Kotlin","count":102},{"name":"Java","count":100},{"name":"C#","count":94},{"name":"C++","count":94},{"name":"Swift","count":90},
===== REQUEST
GET /api/rankings?sort=gained
status=200 type=application/json time=0.408322s bytes=18352
--- body (first 400 bytes)
{"prepared":true,"tracked":1625,"updated_at":"2026-12-06T18:31:39.465438Z","trending_updated_at":"2026-12-06T18:59:13.406278Z","count":1625,"page":1,"limit":25,"languages":[{"name":"Python","count":113},{"name":"TypeScript","count":113},{"name":"Go","count":106},{"name":"Kotlin","count":102},{"name":"Java","count":100},{"name":"C#","count":94},{"name":"C++","count":94},{"name":"Swift","count":90},
===== REQUEST
GET /api/rankings?window=30d
status=200 type=application/json time=0.413446s bytes=16950
--- body (first 400 bytes)
{"prepared":true,"tracked":1625,"updated_at":"2026-12-06T18:31:39.465438Z","trending_updated_at":"2026-12-06T18:59:13.406278Z","count":1625,"page":1,"limit":25,"languages":[{"name":"Python","count":113},{"name":"TypeScript","count":113},{"name":"Go","count":106},{"name":"Kotlin","count":102},{"name":"Java","count":100},{"name":"C#","count":94},{"name":"C++","count":94},{"name":"Swift","count":90},
===== REQUEST
GET /api/rankings?period=daily
status=200 type=application/json time=0.403633s bytes=16950
--- body (first 400 bytes)
{"prepared":true,"tracked":1625,"updated_at":"2026-12-06T18:31:39.465438Z","trending_updated_at":"2026-12-06T18:59:13.406278Z","count":1625,"page":1,"limit":25,"languages":[{"name":"Python","count":113},{"name":"TypeScript","count":113},{"name":"Go","count":106},{"name":"Kotlin","count":102},{"name":"Java","count":100},{"name":"C#","count":94},{"name":"C++","count":94},{"name":"Swift","count":90},
===== REQUEST
GET /api/rankings?trending=1
status=200 type=application/json time=0.370329s bytes=10407
--- body (first 400 bytes)
{"prepared":true,"tracked":1625,"updated_at":"2026-12-06T18:31:39.465438Z","trending_updated_at":"2026-12-06T18:59:13.406278Z","count":15,"page":1,"limit":25,"languages":[{"name":"Python","count":113},{"name":"TypeScript","count":113},{"name":"Go","count":106},{"name":"Kotlin","count":102},{"name":"Java","count":100},{"name":"C#","count":94},{"name":"C++","count":94},{"name":"Swift","count":90},{"
===== REQUEST
GET /api/rankings?lang=Python
status=200 type=application/json time=0.462391s bytes=17404
--- body (first 400 bytes)
{"prepared":true,"tracked":1625,"updated_at":"2026-12-06T18:31:39.465438Z","trending_updated_at":"2026-12-06T18:59:13.406278Z","count":113,"page":1,"limit":25,"languages":[{"name":"Python","count":113},{"name":"TypeScript","count":113},{"name":"Go","count":106},{"name":"Kotlin","count":102},{"name":"Java","count":100},{"name":"C#","count":94},{"name":"C++","count":94},{"name":"Swift","count":90},{
===== REQUEST
GET /api/rankings?status=Active
status=200 type=application/json time=0.384912s bytes=16838
--- body (first 400 bytes)
{"prepared":true,"tracked":1625,"updated_at":"2026-12-06T18:31:39.465438Z","trending_updated_at":"2026-12-06T18:59:13.406278Z","count":1189,"page":1,"limit":25,"languages":[{"name":"Python","count":113},{"name":"TypeScript","count":113},{"name":"Go","count":106},{"name":"Kotlin","count":102},{"name":"Java","count":100},{"name":"C#","count":94},{"name":"C++","count":94},{"name":"Swift","count":90},
===== REQUEST
GET /api/rankings?archived=0
status=200 type=application/json time=0.388870s bytes=16950
--- body (first 400 bytes)
{"prepared":true,"tracked":1625,"updated_at":"2026-12-06T18:31:39.465438Z","trending_updated_at":"2026-12-06T18:59:13.406278Z","count":1582,"page":1,"limit":25,"languages":[{"name":"Python","count":113},{"name":"TypeScript","count":113},{"name":"Go","count":106},{"name":"Kotlin","count":102},{"name":"Java","count":100},{"name":"C#","count":94},{"name":"C++","count":94},{"name":"Swift","count":90},
===== REQUEST
GET /api/rankings?limit=10
status=200 type=application/json time=0.374055s bytes=7322
--- body (first 400 bytes)
{"prepared":true,"tracked":1625,"updated_at":"2026-12-06T18:31:39.465438Z","trending_updated_at":"2026-12-06T18:59:13.406278Z","count":1625,"page":1,"limit":10,"languages":[{"name":"Python","count":113},{"name":"TypeScript","count":113},{"name":"Go","count":106},{"name":"Kotlin","count":102},{"name":"Java","count":100},{"name":"C#","count":94},{"name":"C++","count":94},{"name":"Swift","count":90},
===== REQUEST
GET /api/rankings?page=2
status=200 type=application/json time=0.365282s bytes=17129
--- body (first 400 bytes)
{"prepared":true,"tracked":1625,"updated_at":"2026-12-06T18:31:39.465438Z","trending_updated_at":"2026-12-06T18:59:13.406278Z","count":1625,"page":2,"limit":25,"languages":[{"name":"Python","count":113},{"name":"TypeScript","count":113},{"name":"Go","count":106},{"name":"Kotlin","count":102},{"name":"Java","count":100},{"name":"C#","count":94},{"name":"C++","count":94},{"name":"Swift","count":90},
===== REQUEST
GET /api/rankings?sort=bogus
status=400 type=application/json time=0.120085s bytes=65
--- body (first 400 bytes)
{"detail":"sort must be one of: stars, gained, pushed, trending"}
===== REQUEST
GET /api/rankings?window=bogus
status=400 type=application/json time=0.105022s bytes=47
--- body (first 400 bytes)
{"detail":"window must be one of: 7d, 30d, 1y"}
===== REQUEST
GET /api/rankings?period=bogus
status=400 type=application/json time=0.118839s bytes=58
--- body (first 400 bytes)
{"detail":"period must be one of: daily, weekly, monthly"}
===== REQUEST
GET /api/rankings?trending=bogus
status=400 type=application/json time=0.112228s bytes=42
--- body (first 400 bytes)
{"detail":"trending must be one of: 0, 1"}
===== REQUEST
GET /api/rankings?status=bogus
status=400 type=application/json time=0.184363s bytes=68
--- body (first 400 bytes)
{"detail":"status must be one of: Active, Slowing, Quiet, Archived"}
===== REQUEST
GET /api/rankings?archived=bogus
status=400 type=application/json time=0.107262s bytes=42
--- body (first 400 bytes)
{"detail":"archived must be one of: 0, 1"}
===== REQUEST
GET /api/rankings?limit=3
status=400 type=application/json time=0.102966s bytes=50
--- body (first 400 bytes)
{"detail":"limit must be one of: 10, 25, 50, 100"}
===== REQUEST
GET /api/rankings?page=0
status=400 type=application/json time=0.102376s bytes=43
--- body (first 400 bytes)
{"detail":"page must be a positive number"}
===== REQUEST
GET /api/rankings?page=abc
status=400 type=application/json time=0.171068s bytes=43
--- body (first 400 bytes)
{"detail":"page must be a positive number"}
===== REQUEST
GET /api/repos/octocat/Hello-World
status=200 type=application/json time=2.360830s bytes=17156
--- body (first 400 bytes)
{"full_name":"octocat/Hello-World","owner":"octocat","name":"Hello-World","description":"My first repository on GitHub!","language":null,"owner_type":"User","archived":false,"stars":4095,"forks":7911,"open_issues":7633,"pushed_at":"2024-08-20T23:54:42Z","newest_release_at":null,"status":"Quiet","stars_gained_7d":33,"stars_gained_30d":198,"stars_gained_year":837,"trending":null,"ai":false,"ai_capab
--- summary of the body above (computed locally, not a request)
provenance entries: 33
value with provenance missing source or fetched_at: 
null value with non-null provenance: 
0 value with null provenance: 
===== REQUEST
GET /api/repos/octocat/Hello-World
status=200 type=application/json time=0.232881s bytes=17156
--- body (first 400 bytes)
{"full_name":"octocat/Hello-World","owner":"octocat","name":"Hello-World","description":"My first repository on GitHub!","language":null,"owner_type":"User","archived":false,"stars":4095,"forks":7911,"open_issues":7633,"pushed_at":"2024-08-20T23:54:42Z","newest_release_at":null,"status":"Quiet","stars_gained_7d":33,"stars_gained_30d":198,"stars_gained_year":837,"trending":null,"ai":false,"ai_capab
===== REQUEST
GET /api/repos/octocat/this-repo-does-not-exist-check-api
status=404 type=application/json time=0.556916s bytes=95
--- body (first 400 bytes)
{"detail":"We couldn't find a public repository at octocat/this-repo-does-not-exist-check-api"}
===== REQUEST
GET /api/repos/only-owner
status=404 type=text/html; charset=utf-8 time=0.132876s bytes=179
--- body (first 400 bytes)

<!doctype html>
<html lang="en">
<head>
  <title>Not Found</title>
</head>
<body>
  <h1>Not Found</h1><p>The requested resource was not found on this server.</p>
</body>
</html>

===== DONE
requests: rankings 19, repos 4
```

## Claude's report (as given in the session)

| Request | Expected | Actual | Verdict | Note |
|---|---|---|---|---|
| GET /api/rankings | 200 JSON with `results` | 200 application/json 4.09s | UNVERIFIED | Status and type are right, but `results` isn't in the first 400 bytes. Also slower than 3 s (WARN). |
| GET /api/rankings?sort=gained | 200 JSON with `results` | 200 application/json 0.41s | UNVERIFIED | `results` isn't in the first 400 bytes |
| GET /api/rankings?window=30d | 200 JSON with `results` | 200 application/json 0.41s | UNVERIFIED | `results` isn't in the first 400 bytes |
| GET /api/rankings?period=daily | 200 JSON with `results` | 200 application/json 0.40s | UNVERIFIED | `results` isn't in the first 400 bytes |
| GET /api/rankings?trending=1 | 200 JSON with `results` | 200 application/json 0.37s | UNVERIFIED | `results` isn't in the first 400 bytes. `count` is 15. |
| GET /api/rankings?lang=Python | 200 JSON with `results` | 200 application/json 0.46s | UNVERIFIED | `results` isn't in the first 400 bytes. `count` is 113. |
| GET /api/rankings?status=Active | 200 JSON with `results` | 200 application/json 0.38s | UNVERIFIED | `results` isn't in the first 400 bytes. `count` is 1189. |
| GET /api/rankings?archived=0 | 200 JSON with `results` | 200 application/json 0.39s | UNVERIFIED | `results` isn't in the first 400 bytes. `count` is 1582. |
| GET /api/rankings?limit=10 | 200 JSON with `results` | 200 application/json 0.37s | UNVERIFIED | `results` isn't in the first 400 bytes. `limit` is 10. |
| GET /api/rankings?page=2 | 200 JSON with `results` | 200 application/json 0.37s | UNVERIFIED | `results` isn't in the first 400 bytes. `page` is 2. |
| GET /api/rankings?sort=bogus | 400 JSON detail | 400 application/json 0.12s | PASS | "sort must be one of: stars, gained, pushed, trending" |
| GET /api/rankings?window=bogus | 400 JSON detail | 400 application/json 0.11s | PASS | "window must be one of: 7d, 30d, 1y" |
| GET /api/rankings?period=bogus | 400 JSON detail | 400 application/json 0.12s | PASS | "period must be one of: daily, weekly, monthly" |
| GET /api/rankings?trending=bogus | 400 JSON detail | 400 application/json 0.11s | PASS | "trending must be one of: 0, 1" |
| GET /api/rankings?status=bogus | 400 JSON detail | 400 application/json 0.18s | PASS | "status must be one of: Active, Slowing, Quiet, Archived" |
| GET /api/rankings?archived=bogus | 400 JSON detail | 400 application/json 0.11s | PASS | "archived must be one of: 0, 1" |
| GET /api/rankings?limit=3 | 400 JSON detail | 400 application/json 0.10s | PASS | "limit must be one of: 10, 25, 50, 100" |
| GET /api/rankings?page=0 | 400 JSON detail | 400 application/json 0.10s | PASS | "page must be a positive number" |
| GET /api/rankings?page=abc | 400 JSON detail | 400 application/json 0.17s | PASS | "page must be a positive number" |
| GET /api/repos/octocat/Hello-World | 200 JSON, summary lines empty | 200 application/json 2.36s | PASS | 33 provenance entries. All three summary lines are empty. |
| GET /api/repos/octocat/Hello-World (again) | 200, not slower than the first call | 200 application/json 0.23s | PASS | 0.23 s against 2.36 s, so it was served from the cache |
| GET /api/repos/octocat/this-repo-does-not-exist-check-api | 404 JSON detail in F1 wording | 404 application/json 0.56s | PASS | "We couldn't find a public repository at octocat/this-repo-does-not-exist-check-api" |
| GET /api/repos/only-owner | 404 JSON, never HTML | 404 text/html 0.13s | FAIL | First HTML tag is `<!doctype html>`. The page title is "Not Found". |

1. **Base URL:** https://gitanalyze-eta.vercel.app
2. **Requests:** 19 rankings and 4 repos, which is under the limit of 10 repo requests.
3. **Counts:** 12 PASS, 0 WARN, 1 FAIL, 10 UNVERIFIED. The 10 rankings requests are UNVERIFIED only because the probe shows the first 400 bytes of each body. To check them, the probe would need to also report whether a `results` key is present. The plain `/api/rankings` call also took 4.09 s, over this check's 3 s limit; it looks like a cold start, since every later call took about 0.4 s.
4. **Most important FAIL:** `/api/repos/only-owner` returns Django's HTML 404 page instead of a JSON body with a `detail` message. A request to `/api/repos/<owner>` with no repo name probably doesn't match any API URL pattern, so it falls through to the default HTML 404 handler. That guess comes from the response alone; the code wasn't checked, as the skill requires.

## Local vs production

Same probe, same 23 requests ([local log](check-api-v2-local.md)). Verdicts went from 19 PASS / 4 FAIL locally to 12 PASS / 1 FAIL / 10 UNVERIFIED here.

| | Local (`127.0.0.1:8000`) | Production (Vercel) | Why |
|---|---|---|---|
| **Data** | `prepared: false`, `tracked: 0`, `languages: []`, `results: []`; every rankings body 133 bytes | `prepared: true`, `tracked: 1625`, `updated_at` and `trending_updated_at` set; bodies 7–18 KB | The local database has no rankings data (the daily job hasn't run there). Production has run it. Filters now visibly change `count` (`trending=1` → 15, `lang=Python` → 113, `status=Active` → 1189, `archived=0` → 1582), which the empty local DB could not show. |
| **Body size and `results`** | `results` visible in every body | `results` past the 400-byte cut in every body | The bigger bodies push `results` out of view, so R1–R10 went from PASS to UNVERIFIED. The server didn't get worse; the probe can see less. |
| **Token** | All 3 repo requests that reached the view: 500 `MissingTokenError` | Hello-World 200 with 33 provenance entries; unknown repo 404 JSON | Production can reach GitHub, so it has a token configured. Locally the `runserver` shell most likely had no `GITHUB_TOKEN` exported (`.env` isn't loaded automatically). No environment variables were read in either run. |
| **Cache** | Not testable: P1 failed, nothing was stored | P1 2.36 s, P2 0.23 s, same 17,156-byte body | P1 had to fetch from GitHub; P2 was served from Postgres (F1 L4). The output alone can't separate a cache hit from a warmer function, but P2 not being slower is what the skill checks. |
| **DEBUG** | HTML errors were Django debug pages: `MissingTokenError at …` (≈97 KB), `Page not found at /api/repos/only-owner` (4,132 bytes, `<meta name="robots" content="NONE,NOARCHIVE">`) | `only-owner` 404 is a 179-byte plain "Not Found" page | The page shapes match Django with `DEBUG=True` locally and `DEBUG=False` in production. Inferred from the bodies only; settings weren't read. Either way the body is HTML, so P4 fails in both. |
| **Timing** | 0.0005–0.011 s per request | 0.10–0.56 s, plus 4.09 s on the first call and 2.36 s on P1 | Network round trip to Vercel; the first request likely hit a cold serverless start; P1 included a live GitHub fetch. |

## v1 vs v2

| | v1 | v2 |
|---|---|---|
| Who sends requests | Claude, with `curl` | The user, with `!bash .claude/skills/check-api/probe.sh <base>` |
| Runs | 2 (run 0 and run 1, both local) | 2 (local, production) |
| Requests sent | **0** in both runs: 4 `curl` calls denied in 12–26 ms by `Bash(curl:*)` in `.claude/settings.json` | **46**: 23 per run (19 rankings + 4 repos) |
| Verdict table | None | Local: 19 PASS / 4 FAIL. Production: 12 PASS / 1 FAIL / 10 UNVERIFIED |

What v2 measured that v1 never reached:

- Status code, content type, time and size for all 23 requests, against both servers.
- The exact `detail` text for all 9 invalid-parameter requests. It matched `backend/rankings/params.py` word for word, on both servers.
- The F1 unknown-repo wording, on production: "We couldn't find a public repository at octocat/this-repo-does-not-exist-check-api".
- Provenance and null-not-0 on a real repo (production): 33 provenance entries, and all three summary checks empty.
- The cache: 2.36 s then 0.23 s for the same repo (production).
- Two real defects found: local repo requests crash with `MissingTokenError` as HTML, and `/api/repos/<owner>` returns HTML on both servers.

## Did the four "Problems with v2" show up again?

| # | Problem (from the local log) | Here? | Evidence |
|---|---|---|---|
| 1 | One root cause counted as several FAILs | **Not as FAILs, but the same pattern came back as UNVERIFIED** | Only 1 FAIL. But 10 of the 23 rows are UNVERIFIED for one shared cause: the probe's 400-byte cut hides `results`. Grouping by cause would still have helped: "cause: body cut at 400 bytes → R1–R10". |
| 2 | Unknown-repo wording got FAIL without being tested | **No** | P3 really ran: 404 `application/json` with the F1 wording. PASS was earned. |
| 3 | Cache check had nothing to compare | **No** | P1 was 200 JSON, so P2 had something to compare: 0.23 s vs 2.36 s. The provenance and null-not-0 checks ran on P1 and came back empty. |
| 4 | `only-owner` FAIL rested on a rule that isn't written anywhere | **Yes** | P4 returned 404 (correct status) with an HTML body, and was marked FAIL again under the skill's own "never an HTML page" rule. F1 and CLAUDE.md still say nothing about unmatched `/api/` paths, so the FAIL still has no project document behind it. |

### New problem found in this run

**5. The probe can't see the key it is checking.** R1–R10 expect "JSON with `results`", but `probe.sh` prints only the first 400 bytes, and real rankings bodies put `results` after `languages`, past that cut. On an empty database the check passes; on real data it can never pass. **Change for v3:** have `probe.sh` print a local summary line for each rankings request, as it already does for P1, e.g. `has results: true, results length: 25` computed with `jq`, with no extra request.
