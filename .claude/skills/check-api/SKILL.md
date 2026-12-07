---
name: check-api
description: Read-only check of the GitAnalyze HTTP API contract (GET /api/rankings and GET /api/repos/<owner>/<name>) against a running server, local by default or the live Vercel site. Use when asked whether the API behaves, after a backend change or a deploy. The user runs a fixed probe script; Claude judges its output. Reports status codes, JSON error bodies, the unknown-repo 404, provenance, null-not-0 and response times in one table.
argument-hint: "[base-url, default http://127.0.0.1:8000]"
allowed-tools: Read, Grep
---

# /check-api [base-url] (v2)

The user sends the requests; Claude judges them. `.claude/settings.json` denies `Bash(curl:*)` on purpose, and a deny rule beats every allow, so Claude cannot send HTTP requests in this repo.

## Hard rules
- **Never run `probe.sh`, `curl`, `wget` or any other HTTP client yourself**, and don't look for a way around the deny rule (another tool, a Python one-liner, a subagent).
- Never suggest loosening `.claude/settings.json` or `.claude/settings.local.json`. An allow can't override the deny anyway.
- Never ask for, print or read tokens, environment variables or `.env`.
- Never change code, tests, docs or the database. Don't start or stop servers.
- Judge **only** from the probe output pasted into this conversation. Don't fill gaps from code, earlier runs or memory.

## 1. Setup
- Base URL is `$ARGUMENTS`, or `http://127.0.0.1:8000` when it's empty. Accept only that URL or `https://gitanalyze-eta.vercel.app`; for anything else, stop and ask. (`probe.sh` refuses other values too.)
- Read `.claude/skills/check-api/probe.sh` for the list of requests, `backend/rankings/params.py` for the allowed values and error wording, and the unknown-repo wording in `docs/prd/F1-repository-lookup.md`.

## 2. Hand over the command and stop
Show the user exactly this, with the base URL filled in, and end your turn:

```
!bash .claude/skills/check-api/probe.sh <base>
```

For the local URL, add: "Start the server first with `python backend/manage.py runserver`."
Don't judge anything until the output arrives in the conversation.

## 3. Read the output
Each request is a block:

```
===== REQUEST
GET <path>
status=<code> type=<content type> time=<seconds>s bytes=<size>
--- body (first 400 bytes)
<body>
```

After the first repo request there is also a `--- summary of the body above` block, computed locally from the full body (no extra request).
- `REFUSED` → the base URL was wrong; nothing was sent. `STOPPED: no response` → nothing answered; tell the user to start the server and stop.
- A request in `probe.sh` with no block in the output is `UNVERIFIED`, never PASS.
- Only the first 400 bytes of each body are shown. If what you need is cut off, the verdict is `UNVERIFIED`, with the reason.

## 4. Expected results
| # | Request | Expected |
|---|---|---|
| R1 | `/api/rankings` | 200, JSON with `results` |
| R2–R10 | one valid value per param | 200, JSON with `results` |
| R11–R19 | `sort`, `window`, `period`, `trending`, `status`, `archived` = `bogus`; `limit=3`; `page=0`; `page=abc` | 400, JSON `detail` naming the param; for a choice param, listing the allowed values in `params.py` |
| P1 | known repo, `octocat/Hello-World` | 200, JSON; summary lines all empty |
| P2 | the same repo again | 200, and not slower than P1 (served from the cache) |
| P3 | `/api/repos/octocat/this-repo-does-not-exist-check-api` | 404, JSON `detail` in the F1 wording |
| P4 | `/api/repos/only-owner` | 404 with a JSON body, never an HTML page |

## 5. What to check on each block
- **Status code** matches the expected one.
- **Errors are JSON:** type `application/json` and a non-empty `detail`. An HTML body (`<!DOCTYPE`, `<html`) is always FAIL.
- **Provenance** (P1): the summary line "value with provenance missing source or fetched_at" is empty. Each name it lists is a FAIL.
- **Null, never 0** (P1): "null value with non-null provenance" and "0 value with null provenance" are empty (F6 P1). A real 0 has a source, so a 0 with no provenance is FAIL.
- **Cache** (P2): P2's time ≤ P1's. If not, WARN (timing is noisy), not FAIL.
- **Time:** report `time` for every request. Over 3 s is WARN; that threshold is this skill's, not the spec's.

## 6. Output
One table, one row per request, in probe order:

| Request | Expected | Actual | Verdict | Note |
|---|---|---|---|---|
| GET /api/rankings?sort=bogus | 400 JSON detail | 400 application/json 0.04s | PASS | "sort must be one of: stars, gained, pushed, trending" |

- Verdict is PASS, WARN, FAIL or UNVERIFIED. Quote the actual `detail` text for every error, and the first HTML tag for an HTML body.
- After the table, give:
  1. The base URL.
  2. Requests in the output, split into rankings and repos, taken from the probe's last line (repos must be 10 or fewer).
  3. Counts per verdict, computed from the table rows.
  4. The most important FAIL.
