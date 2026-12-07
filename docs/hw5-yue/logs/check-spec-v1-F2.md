# /check-spec v1: run log, F2 (Repository health summary)

- **Date:** 2026-12-06
- **Branch:** `hw5-yue`
- **Skill:** `.claude/skills/check-spec/SKILL.md` (v1, commit `12c92f6`)
- **Invocation:** `/check-spec F2`, in a fresh session after `/clear`
- **Model:** Claude Opus 5.5 in Claude Code

## 1. How the run went

Commands and reads, in order:

| # | Action | Result |
|---|---|---|
| 1 | `ls docs/prd/F2-*.md` and read the file | Exactly one match: `docs/prd/F2-health-summary.md` |
| 2 | Listed `backend/`, `backend/tests/`, `backend/health/` | Health tests are in `test_compute_status.py`, `test_health_rules.py`, `test_health_data.py`, `test_repo_detail_api.py` |
| 3 | `grep -n "def test_"` across those four files | Test names follow `test_S1_…`, `test_F2_M1_…`, `test_F2_C1_…` and similar |
| 4 | Read `backend/health/services.py` and all of `test_compute_status.py` and `test_health_rules.py` | Confirmed each test's assertions |
| 5 | Read `test_health_data.py` lines 1–320 | Integration tests for fetching, caching, pending stats, tags and provenance |
| 6 | Read the F2 tests in `test_repo_detail_api.py` (lines 140–270); listed `frontend/` | Frontend is plain HTML/JS with one node test file |
| 7 | Grepped `backend/repositories/serializers.py` and `ingest.py` for the rule call sites, `fork`, `parent`, `license`, `except` | No `fork`/`parent` handling, only `forks_count` |
| 8 | Grepped `frontend/repo.html`, `data.js`, `metrics.js` for the F2 strings ("Archived by its owner", "No license", "still calculating", "tag, not a formal", "Personal account", "100+" …) | Found string mismatches and the tag fallback being dropped |
| 9 | Read `repo.html:560-575`, `data.js:222-228`, `data.test.js` (the F2 tests) | Confirmed the frontend pending string, the `kind === 'release'` filter, and the frontend test assertions |
| 10 | `python -m pytest …` | **Failed: `command not found: python`**. Re-ran as `.venv/bin/python -m pytest` with the four test files: `71 passed in 0.28s` |
| 11 | `node --test frontend/tests/data.test.js` | `tests 40, pass 40, fail 0` |
| 12 | Read `views.py:20-40` and `health_fetch.py:100-115`; grepped for `RateLimited`, `exception_handler`, bare `except:` | The view catches only `RepoNotFound`; there are no bare excepts |
| 13 | `grep -n "^class " backend/github_client/*.py` | Found the exception class `RateLimitError` (CLAUDE.md calls it `RateLimited`) |
| 14 | Grepped `ingest.py` for `draft`, and the tests for `draft` | Found `test_S2_draft_release_is_ignored` at `test_refresh_rankings.py:419` (seen only in grep output; never opened or run) |

## 2. The report as delivered

### Requirements (§2 exact rules)

| Requirement / rule | Verdict | Evidence (file:line) | How the verdict was reached |
|---|---|---|---|
| R1 | PASS | test_compute_status.py:7, test_health_rules.py:18 | Saw that the tests use a fixed `NOW` and that `compute_status`, `single_maintainer` and `releases_last_12_months` take `now` (services.py:34, 67, 134) |
| R2 | PASS | test_compute_status.py:38, :54 | Read the assertions: day 30 counts as Active, day 30 plus 1 second is Slowing |
| R3 | PASS | test_compute_status.py:62, :70; test_health_rules.py:45, :135 | Read the boundary tests for 182 and 365 days |
| R4 | PASS | test_compute_status.py:79 | Parametrized test: `pushed_at=None` gives Quiet |
| S1 | PASS | test_compute_status.py:26, :30 | Read the assertions |
| S2 | WARN | test_refresh_rankings.py:419 | Grep found a draft test; no test seen for "prereleases count" or "tags don't count" |
| S3 | PASS | test_compute_status.py:34, :38, :42 | Read the assertions |
| S4 | PASS | test_compute_status.py:50–66 | Read the assertions |
| S5 | PASS | test_compute_status.py:70, :74 | Read the assertions |
| M1 | PASS | test_health_rules.py:40, :45 | Read the assertions |
| M2 | PASS | test_health_rules.py:49 | Read the assertions |
| M3 | PASS | test_health_rules.py:60, :65, :70 | Read the assertions (90%, 80%, 79%) |
| M4 | PASS | test_health_rules.py:75, :79 | Read the assertions |
| M5 | PASS | test_health_rules.py:83; data.test.js:287 | Read the assertions |
| L1 | PASS | test_health_rules.py:180; test_health_data.py:260 | Exact strings compared |
| L2 | PASS | test_health_rules.py:188 | Read the assertions |
| L3 | PASS | test_health_rules.py:196 | Read the assertions |
| V1 | PASS | test_health_rules.py:90, :101 | Read the assertions |
| V2 | PASS | test_health_rules.py:108, :119, :125; test_health_data.py:208 | Backend only |
| V3 | PASS | test_health_rules.py:131 | Read the assertions |
| V4 | PASS | test_health_rules.py:135; test_health_data.py:227 | Read the assertions |
| C1 | PASS | test_health_rules.py:149; test_health_data.py:174 | Exact note string compared |
| C2 | PASS | test_health_rules.py:157 | Read the assertions |
| C3 | PASS | test_health_rules.py:169 | Read the assertions |

### Acceptance criteria (§3)

| Criterion | Verdict | Evidence (file:line) | How the verdict was reached |
|---|---|---|---|
| AC1 Archived in red, with explanation | WARN | test_compute_status.py:26; data.test.js:96 | `statusTone('Archived') === 'bad'` is tested; the explanation text in `data.js:142` differs from the spec |
| AC2 Active | PASS | test_compute_status.py:34 | 10 days / 60 days gives "Active" |
| AC3 Quiet | PASS | test_compute_status.py:74 | 243 days gives "Quiet" |
| AC4 No license in amber | PASS | test_health_data.py:260; data.test.js:301 | Backend string is exact; frontend tone is `warn` |
| AC5 90% names the account | PASS | test_health_rules.py:60; test_health_data.py:146; data.test.js:273 | Read the assertions |
| AC6 Still-calculating message | WARN | test_health_data.py:174 | The backend passes. The frontend uses its own constant `repo.html:562` instead of the API note |
| AC7 Tag with note | FAIL | test_health_data.py:208; data.js:224 | Read `data.js:224`: `kind === 'release'` drops tag results. Grep of `frontend/` for "tag, not a formal" found nothing |
| AC8 Info icon: source and fetch time | WARN | test_health_data.py:286; test_repo_detail_api.py:215 | Read `repo.html:946`: the popover uses `metrics.js` sources and `DETAIL.fetched_at` |

### CLAUDE.md rules and spec strings

| Rule | Verdict | Evidence (file:line) | How the verdict was reached |
|---|---|---|---|
| N/A, not 0 | PASS | test_repo_detail_api.py:256; test_health_data.py:193; data.test.js:11, :165 | Read the assertions |
| Specific exceptions | WARN | health_fetch.py:109; views.py:27 | The view catches only `RepoNotFound`; inferred that a rate limit gives a 500 |
| Strings word for word | FAIL | services.py:22-26; data.js:142; repo.html:562, :644; metrics.js:20, :23 | Compared the grep hits to the spec text |
| "Fork of" field | FAIL | grep of serializers.py and frontend/ | No `fork`/`parent` found |
| Provenance | PASS | test_health_data.py:286; test_repo_detail_api.py:215 | Read the assertions |
| Edge: "100+" releases | WARN | grep of backend/ and frontend/ for "100+" | No hits |

**[ASSUMPTION] items (not judged):** the single-maintainer 80% threshold (§2 field table) and the status rule thresholds (§2 "Status rule").

**Summary as delivered:** "30 PASS, 6 WARN, 3 FAIL. The most important FAIL is AC7."

## 3. Problems with v1

Each item quotes evidence from this run. After the run I checked two things (marked **Checked after the run**); the skill itself never checked them.

### 3.1 Wrong or unverifiable verdicts

1. **The summary count was wrong.** The report said "30 PASS, 6 WARN, 3 FAIL". The tables have 23 + 4 + 2 = **29 PASS**, 1 + 3 + 2 = 6 WARN, and 1 + 2 = 3 FAIL. Nothing in v1 makes the model recount from the tables.

2. **S2 cited a test that was never opened or run.** The only evidence was a grep line: `backend/tests/test_refresh_rankings.py:419:def test_S2_draft_release_is_ignored() -> None:`. The pytest run covered four files only (`test_compute_status.py test_health_rules.py test_health_data.py test_repo_detail_api.py … 71 passed`), and `test_refresh_rankings.py` was not among them. This breaks the skill's own step 4 ("Open the test to confirm it actually asserts the behaviour"). **Checked after the run:** it passes (`1 passed in 0.09s`), but the run itself had no grounds for that verdict.

3. **The exceptions WARN asserted an unverified failure path.** The run said "a `RateLimitError` while fetching an uncached repo would surface as a 500" after reading only `views.py:27` (`except RepoNotFound as error:`). It never opened `get_or_fetch`. **Checked after the run:** `fetch.py:24-27` re-raises any non-404 `GitHubError` (`if error.status_code == 404: raise RepoNotFound(...)` then `raise`), so the claim holds. At the time it was a guess presented as a finding. The path also belongs to F1, which the report noted but still counted against F2.

4. **R1 PASS overstates the evidence.** The evidence was "tests use a fixed `NOW`". R1 has two parts: "All dates are compared in UTC" and "Every rule takes `now`". UTC was never checked. `last_release` and `license_note` take no `now`, which is correct because they need none, but the run never reasoned about it. At best this is a WARN, or a PASS with the second half unchecked.

5. **R4 PASS ignored half the rule.** R4 says: "This counts a push to any branch, not only the main one; the F6 tooltip says so." The run never checked the tooltip. The `metrics.js:4` status entry it did see says `cannot: 'Whether the code is any good, or whether a bot is the only one pushing.'` It doesn't say "any branch". This is likely a missed WARN.

6. **AC6 PASS for the backend overstates "every other field displays".** The run said the backend "passes, including other fields still displaying", but `test_health_data.py:185-186` asserts only two fields: `body["contributors"] == 412` and `body["stars"] == 100`. That is two fields, not every field.

7. **AC4 PASS rests on a partial frontend test.** `data.test.js:301` asserts `none.tone` equals `'warn'` and `none.d` equals the warning text. It does not assert the visible label `t: 'No license'` (`data.js:202`). The run also never checked that `warn` renders as amber (`repo.html:17 --warn:#955200` was in the output and went unremarked).

8. **AC1 and the strings row count the same mismatch twice, at different severities.** The Archived text mismatch (`data.js:142`: `'Archived by its owner'` / `'Read-only. No one will fix bugs or answer issues.'`) makes AC1 a WARN and is also part of the strings FAIL. The run also never confirmed a red *badge* exists. It confirmed only `statusTone('Archived') === 'bad'`, a data-layer value.

9. **The AC8 WARN claims a wrong time without showing one.** The run said the shown time "can be wrong", because the popover uses `DETAIL.fetched_at` (`repo.html:946`) while health data has its own `health_fetched_at`. It never demonstrated the two differ, though they plausibly do. It also missed a concrete, provable mismatch in the same popover: `metrics.js:16` gives the license source as `'GET /repos/{owner}/{repo}/license'`, but the API's provenance says `body["provenance"]["license"]["source"] == f"/repos/{FULL_NAME}"` (`test_health_data.py:255`).

10. **Part of the strings FAIL is out of scope or not a spec string.** `metrics.js:20` (open issues as a search count) concerns F9 data. The `metrics.js:23` releases_12m text is a definitions-file error about V4 behaviour, not a §12 or spec string. Mixing these with true spec-string mismatches ("Personal account", the archived badge text) makes the FAIL hard to act on.

### 3.2 Vague checks in the skill

11. **Requirement IDs collide across features.** F2 reuses `L1–L3` and `C1–C3`, which also exist in F1 (`L4`, seen in `test_L4_fresh_repo_served_from_database…`) and F0 (`test_C8_detail_gives_source_and_fetched_at…`). Step 4 says to grep "by name (`test_L1_…`)". A bare `test_L1` or `test_C1` grep would hit the wrong feature. The run got this right only because F2 tests happen to be prefixed `test_F2_`. The skill should require the feature prefix or a check of the test's file and docstring.

12. **What is in scope is unclear.** The skill checks "requirement IDs" and "acceptance criteria" only. The run invented two more categories: §2 field-table rows ("Fork of" FAIL) and §4 edge cases ("100+" WARN). Both were useful, but the skill gives no basis for them, so another run could skip them and score differently.

13. **[ASSUMPTION] versus [DEFAULT] is undefined.** The status thresholds are tagged `[ASSUMPTION: thresholds to tune with real data]`, yet S3–S5, which encode those same thresholds, were judged. R3, S2 and V2 are tagged `[DEFAULT]`, which the skill doesn't mention; the run judged them silently.

14. **"Backend PASS, frontend FAIL" has no rule.** For V2 versus AC7, the backend is right and the UI drops it. The run gave V2 PASS and AC7 FAIL. The skill doesn't say whether a criterion phrased "when I open it, then …" is judged on the API or on what the user sees.

15. **The allowed commands don't fit the repo.** The skill allows only `python -m pytest`. On this machine `python -m pytest` failed with `command not found: python`; the venv path was needed. The run also used `node --test frontend/tests/data.test.js`, which the skill doesn't allow ("Don't run anything else that has side effects"); it is harmless, but the rule is ambiguous.

16. **There is no rule for which tests to run.** The run picked four files by hand. That left out `test_refresh_rankings.py` (item 2) and included non-F2 tests: the "71 passed" includes `test_L4_…`, `test_F3_…`, `test_G5_…`. So "71 passed" says little about F2 specifically.

17. **The output format wasn't followed.** The skill says "One table". The run produced three tables (requirements, acceptance criteria, rules). That is easier to read, but it deviates from the format, so the skill should either allow it or the run should follow it.

### 3.3 What the report missed

18. **Most §2 display rows went unchecked.** None of these were reported, though some were visible in the run's own output:
    - "Last commit … Shown as '3 days ago', with the full date on hover". The only line seen, `repo.html:767`, is the no-data fallback; it shows `ago(...)` with `fDayY(...)` as small text. The main render path was never read. Not judged.
    - "Last release … 'No releases' if none; prereleases marked". The frontend shows `'N/A'` (`repo.html:859`), not "No releases". Missed.
    - "Contributors … 'About N contributors'". Wording never checked.
    - "Created … '4 years old'". Seen at `repo.html:572` (`ageLabel`) but not reported as a PASS.
    - "Open issues and pull requests … label it that way". Seen at `repo.html:685` (`'Issues and pull requests together'`) but not reported.
    - "The rule is displayed next to the label (F6)". There is an info button at `repo.html:363` (`data-info="status"`); not judged.

19. **The F6 tooltip claims in the §4 edge cases were not checked.** "Busy bot branches … Known limit, listed in F6". The run never confirmed it is listed (see item 5).

20. **The timestamp rule was skipped silently.** CLAUDE.md says "Timestamps are timezone-aware UTC". It applies to F2 (R1) but was neither checked nor marked "skipped: does not apply", although step 5 asks the run to say when it skips a rule.

21. **The frontend status tone for "Quiet" was not questioned.** `data.js:12` maps `Quiet: 'neutral'`. The spec gives no colour for Quiet, so this is probably fine, but the run didn't note it.
