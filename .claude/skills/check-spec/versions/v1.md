---
name: check-spec
description: Read-only audit of one GitAnalyze feature against its spec in docs/prd/. Use when asked whether a feature (F0–F9) is fully tested or follows the spec and CLAUDE.md rules, e.g. before opening a PR or after finishing a feature. Reports a PASS / WARN / FAIL table with file:line evidence. Never edits anything.
argument-hint: <F-id, e.g. F1>
---

# /check-spec <F-id>

Audit one feature against its spec. **Read-only.**

## Hard rules
- Never edit, create, or delete code, tests, or docs.
- Never touch the database: no `migrate`, no `manage.py shell`, no SQL.
- Never call the live GitHub API for app data. Read code and fixtures only.
- You may run `python -m pytest <paths> -q` (no `POSTGRES_DB` exported) to confirm tests exist and pass. Don't run anything else that has side effects.
- The test database is a temporary one created and dropped by pytest-django; it never touches backend/db.sqlite3 or production.

## Steps
1. Find the spec: `docs/prd/$ARGUMENTS-*.md`. If none or several match, stop and say so.
2. Read that spec and `CLAUDE.md`. Don't read other F-specs.
3. From the spec, list:
   - every requirement ID (e.g. `L1`, `C5`) from the requirements table,
   - every acceptance criterion (the `- [ ] Given … when … then …` lines),
   - every requirement or line marked `[ASSUMPTION]`; keep these out of the checks below.
4. **Test coverage.** For each requirement ID and acceptance criterion, Grep `backend/tests/` and the feature's app (and `frontend/` if the spec covers UI) for a test that exercises it, by name (`test_L1_…`) or by content. Open the test to confirm it actually asserts the behaviour.
   - PASS: a test clearly exercises it.
   - WARN: a test touches it only partly, or only by guesswork.
   - FAIL: no test found.
5. **CLAUDE.md rules** that apply to this feature's code (skip a rule if the feature has nothing it applies to, and say so):
   - Missing data is shown as "N/A", never `0`.
   - Views raise or catch specific exceptions (e.g. `RepoNotFound`, `RateLimited`) and handle each error path; no bare `except:`.
   - User-facing strings match the spec word for word (quote both sides when they differ).
   - Stored values keep provenance: `source` and `fetched_at`.
6. Report.

## Output
One table, then the assumptions list, then a one-line summary.

| Requirement / rule | Verdict | Evidence (file:line) | Note |
|---|---|---|---|
| L1 | PASS | backend/tests/test_lookup.py:12 | test_L1_accepts_git_ssh_url |

**[ASSUMPTION] items (not judged):** list each with its spec line.

**Summary:** N PASS, N WARN, N FAIL. Name the most important FAIL, if any.

Every verdict needs evidence. If you couldn't find something, say where you looked.
