# /check-spec v2: run log, F2 (Repository health summary)

- **Date:** 2026-12-06
- **Branch:** `hw5-yue`
- **Skill:** `.claude/skills/check-spec/SKILL.md` (v2, commit `d0fbae6`)
- **Invocation:** `/check-spec F2` (no `--file-issues`)
- **Model:** Claude Opus 5.5 in Claude Code

## 1. How the run went

Commands and reads, in order:

| # | Action | Result |
|---|---|---|
| 1 | `ls docs/prd/F2-*` and read the file | Exactly one match: `docs/prd/F2-health-summary.md` |
| 2 | Listed `backend/`, `backend/health/`, `backend/tests/`, `frontend/`; grepped for the rule functions | Rules in `health/services.py`; called from `repositories/serializers.py` and `ingest.py` |
| 3 | Read all of `backend/health/services.py` | All F2 rules are pure functions; `now` is an argument where needed |
| 4 | Read all of `serializers.py`, and `ingest.py:150-230` | Serializer uses `maintainer_of` on stored commits; `last_release` provenance is the releases endpoint |
| 5 | Read all of `health_fetch.py`, and `ingest.py:80-110` | Drafts dropped at fetch; tags fetched only when there are no releases, with their own origin |
| 6 | Read all of `frontend/data.js` | `data.js:224` keeps only `kind === 'release'`; `commitSeries` turns an empty list into null; `det.contributors` is never read by `reportModel` |
| 7 | Grepped `repo.html` for each F2 field, then read `repo.html:358-396`, `540-700`, `776-890`, `932-950` | Hero, checks, KPIs, charts, releases list and the info popover |
| 8 | Grepped `metrics.js` keys and the F2 entries | `commit` (any branch) exists but is not attached on the report page; several sources disagree with the API |
| 9 | Read the bodies of `test_compute_status.py`, `test_health_rules.py`, `test_health_data.py:1-320`, `test_repo_detail_api.py:145-180`, `test_refresh_rankings.py:410-430`, `data.test.js:96-103, 186-320` | Assertions confirmed for each cited test |
| 10 | `.venv/bin/python -m pytest <5 cited files> -q` | `104 passed in 0.51s` |
| 11 | `node --test frontend/tests/data.test.js` | `pass 40`, `fail 0` |
| 12 | Grepped for `mirror`, `RELEASES_PAGE_SIZE`, `100+`, `metrics.js:14`, compare page contributors | No mirror handling; page size 100; no "100+" anywhere |

## 2. The report as delivered

The table and sections below are the run's output, unchanged.

| ID | Tested | Shown | Evidence | Note |
|---|---|---|---|---|
| F2.AC1 | WARN | PASS | test_compute_status.py:26; data.test.js:100; data.js:142; repo.html:655-659 | Red "Archived" plus an explanation are shown. No test asserts the explanation text. Wording: see F2.field:Archived |
| F2.AC2 | PASS | PASS | test_compute_status.py:34 (10 d / 60 d → Active); repo.html:656 | |
| F2.AC3 | PASS | PASS | test_compute_status.py:74 (243 d → Quiet); repo.html:656 | |
| F2.AC4 | PASS | PASS | test_health_data.py:260; data.test.js:301; data.js:202; repo.html:659 | `warn` tone is amber; the one-line warning text is the `d` |
| F2.AC5 | PASS | PASS | test_health_rules.py:60; test_health_data.py:129; data.test.js:273; repo.html:806 | "alice made 90% of last year's commits." |
| F2.AC6 | PASS | PASS | test_health_data.py:174 (stars and contributors still served); repo.html:694 | Wording: see F2.C1 |
| F2.AC7 | WARN | FAIL | test_health_data.py:208; data.js:224; repo.html:885 | API returns `kind:'tag'` with its note. `reportModel` keeps only `kind==='release'`, so the page shows "No releases." and drops the tag and its note. No frontend test |
| F2.AC8 | WARN | FAIL | test_health_data.py:286; repo.html:946, 1029; data.js:265 | The API has per-field provenance. The popover's "Updated" is the newest time of all fields, not the field's own. Its "Source" is a static text. Last commit, contributors, publisher, created and forks have no info icon. It opens on click, not hover |
| F2.field:Status label | PASS | PASS | test_compute_status.py; repo.html:363; metrics.js:4 | The rule is shown next to the label in the status popover |
| F2.field:Last commit | PASS | WARN | test_repo_detail_api.py:147; data.test.js:136; repo.html:784 | The full date is always shown as inline `<small>`, not on hover |
| F2.field:Last release | PASS | PASS | repo.html:885 | Prerelease chip is shown. Tag fallback: see F2.AC7. "No releases": see F2.V3 |
| F2.field:Releases 12 months | PASS | PASS | test_health_data.py:227; repo.html:687 | Cap: see F2.edge:100+ releases |
| F2.field:Commits per week | PASS | PASS | test_health_data.py:129; repo.html:693-698 | Pending: see F2.C1. Empty list: see F2.C3 |
| F2.field:Contributors | PASS | FAIL | test_health_data.py:144 (`== 412`); data.js:208-251; repo.html | `det.contributors` is never read by `reportModel`. "About N contributors" appears nowhere on the report page |
| F2.field:Single-maintainer flag | PASS | PASS | see F2.AC5 | Threshold not judged |
| F2.field:Archived | WARN | FAIL | test_repo_detail_api.py:168; data.js:142 | The archived flag is tested; the badge text is not. Spec: "Archived by its owner: read-only, no further updates". Page: "Archived by its owner" + "Read-only. No one will fix bugs or answer issues." The words differ |
| F2.field:License | PASS | PASS | see F2.L1–L3 | |
| F2.field:Publisher | WARN | FAIL | test_repo_detail_api.py:167; ingest.py:59; repo.html:644, 813 | The raw `owner.type` is shown, so a personal account shows "User". Spec: "Personal account". No test for that mapping |
| F2.field:Stars, forks | WARN | FAIL | test_repo_detail_api.py:170; serializers.py:268; repo.html:680-687 | Stars have a KPI and a popover. The API serves `forks`, but the report page never renders it. No test for the tooltip |
| F2.field:Open issues and pull requests | WARN | PASS | test_repo_detail_api.py:171; repo.html:685 | Label: "Issues and pull requests together". The label is untested |
| F2.field:Created | WARN | PASS | test_health_data.py:246; repo.html:573, 644 | `ageLabel` gives "N years old". It is untested |
| F2.field:Fork of | FAIL | FAIL | serializers.py:259-281; repo.html | `fork` and `parent` are not serialized and not rendered. No test |
| F2.R1 | PASS | PASS | services.py:29, 67, 134; all rule tests pass a fixed UTC `NOW` | Both clauses hold: aware UTC datetimes, and `now` is an argument |
| F2.R2 | PASS | PASS | test_compute_status.py:38 (commit at day 30); test_health_rules.py:45, 135 | |
| F2.R4 | PASS | WARN | test_compute_status.py:79; metrics.js:8; repo.html data-info keys (363, 659, 689) | Missing `pushed_at` → Quiet is tested. The "any branch" tooltip exists as `commit` in metrics.js, but the report page never attaches it |
| F2.S1 | PASS | PASS | test_compute_status.py:26, 30 | |
| F2.S2 | WARN | PASS | test_refresh_rankings.py:419; ingest.py:87-94 | Drafts ignored: tested. "Tags don't count" holds by construction, since status never sees tags, but no test asserts it |
| F2.S3 | PASS | PASS | test_compute_status.py:38, 42, 46 | Structure judged (commit AND (release OR none)); thresholds not judged |
| F2.S4 | PASS | PASS | test_compute_status.py:50-66 | |
| F2.S5 | PASS | PASS | test_compute_status.py:70, 79 | |
| F2.M1 | PASS | PASS | test_health_rules.py:40, 45 | Data rule; the API is enough |
| F2.M2 | PASS | PASS | test_health_rules.py:49, 55 | |
| F2.M3 | PASS | PASS | test_health_rules.py:60-72 | Exactly 80% counts (integer compare, services.py:80) |
| F2.M4 | PASS | PASS | test_health_rules.py:75, 79 | |
| F2.M5 | PASS | PASS | test_health_rules.py:83; data.test.js:287; repo.html:790 | |
| F2.L1 | PASS | PASS | test_health_rules.py:180; data.test.js:301 | The string matches exactly |
| F2.L2 | PASS | PASS | test_health_rules.py:188; data.js:203 | |
| F2.L3 | PASS | PASS | test_health_rules.py:196; data.js:204 | |
| F2.V1 | PASS | PASS | test_health_rules.py:90, 101; repo.html:885 | |
| F2.V2 | PASS | PASS | test_health_rules.py:108-125; test_health_data.py:208 | Data rule; the API delivers it. Display: see F2.AC7 |
| F2.V3 | PASS | WARN | test_health_rules.py:131; repo.html:885 | Spec "No releases" vs page `No releases.` (repo.html:885) and `No releases yet.` (repo.html:884): punctuation, plus one extra line |
| F2.V4 | PASS | PASS | test_health_rules.py:135 (prerelease counted); repo.html:687 | |
| F2.C1 | PASS | WARN | test_health_rules.py:149; services.py:23 vs repo.html:562 | Spec `this, check back in a minute` vs page `this. Check back in a minute.`: punctuation and case only |
| F2.C2 | PASS | PASS | test_health_rules.py:157; repo.html:693 | |
| F2.C3 | PASS | FAIL | test_health_rules.py:169; data.js:168; repo.html:565, 694 | `commitSeries` turns an empty list into null, so the page shows "N/A: not collected for this repository yet." instead of "No commits in the last year" |
| F2.edge:monorepos | PASS | PASS | services.py:61; test_health_rules.py:40 | Only `c` (commits) is read |
| F2.edge:bots only | PASS | PASS | test_health_rules.py:79; data.js:195 | No flag is raised |
| F2.edge:mirrors | FAIL | PASS | ingest.py, serializers.py | No code path treats mirrors specially. No test uses a mirror |
| F2.edge:100+ releases | FAIL | FAIL | ingest.py:23; services.py:134; repo.html:687 | Shows "100", never "100+". No test |
| F2.edge:busy bot branches | FAIL | PASS | metrics.js:4 (status "can't tell you"); repo.html:363 | The limit is shown in the status popover. No test |
| rule:N/A | PASS | PASS | test_health_data.py:193; serializers.py:201; data.js:21-22 | |
| rule:exceptions | PASS | PASS | health_fetch.py:107-112; ingest.py:166-170; test_health_data.py:193 | Only `GitHubError` is caught, per part. No bare `except` |
| rule:provenance | FAIL | PASS | serializers.py:94; health_fetch.py:68 | For the tag fallback, `last_release` claims `/releases` as its source; the value came from `/tags`, whose stored origin goes unused. No test. Display: see F2.AC8 |
| rule:strings | PASS | PASS | services.py:22-26; repo.html:685 | Matching strings: status words, "No license", the L1 warning, "Custom or unrecognized license", "N years old". Each mismatch is counted in its own row: AC7, field:Contributors, field:Archived, field:Publisher, V3, C1, C3, edge:100+ releases |

**Not judged ([ASSUMPTION]/[DEFAULT]):**
- Single-maintainer 80% threshold: F2-health-summary.md:19
- Status thresholds (30 / 182 days): F2-health-summary.md:28
- R3, "6 months" = 182 days and "12 months" = 365 days: :47
- S2, "prereleases count": :55
- V2, fallback to the first listed tag when names aren't versions: :83 (it is still tested, at test_health_rules.py:119)

**Related, out of scope:**
- metrics.js:23 (F6): `releases_12m` says prereleases are excluded, which contradicts V4.
- metrics.js:20 (F6/F9): `open_issues` says "without pull requests", source `/search/issues`. This contradicts the KPI label on the same page.
- metrics.js:14 (F6): `maintenance` source says `GET /repos/{owner}/{repo}/commits`, an endpoint that is never called.
- metrics.js:16 (F6): `license` source says `/license`. The value comes from the repository payload (test_health_data.py:257).

**Commands run:**
- `.venv/bin/python -m pytest backend/tests/test_compute_status.py backend/tests/test_health_rules.py backend/tests/test_health_data.py backend/tests/test_repo_detail_api.py backend/tests/test_refresh_rankings.py -q` → `104 passed in 0.51s`
- `node --test frontend/tests/data.test.js` → `ℹ duration_ms 44.399125` (40 pass, 0 fail)

**Counts:** Tested: 40 PASS, 9 WARN, 5 FAIL, 0 UNVERIFIED · Shown: 41 PASS, 4 WARN, 9 FAIL, 0 UNVERIFIED · Rows: 54

**Most important FAIL:** F2.AC7. The API returns the tag fallback correctly, but `data.js:224` keeps only `kind === 'release'`. So a repository with tags but no releases shows "No releases." on the page, and the tag and "tag, not a formal release" never appear. Next most important: F2.C3 (an empty commit list shows as "not collected") and F2.field:Fork of (not built at all).

## 3. v1 vs v2

v1 quotes are from `check-spec-v1-F2.md` §2; v2 quotes are from §2 above.

### 3.1 The count

- **v1:** "30 PASS, 6 WARN, 3 FAIL." Its tables hold 23 + 4 + 2 = 29 PASS (v1 log §3.1 item 1).
- **v2:** "Tested: 40 PASS, 9 WARN, 5 FAIL, 0 UNVERIFIED · Shown: 41 PASS, 4 WARN, 9 FAIL, 0 UNVERIFIED · Rows: 54"
- **Checked after the run:** counting the table in §2 with a script gives exactly these numbers (§3.7). v2's rule "compute them from the table after writing it, by counting the rows" worked. The two-column format also stops one verdict from hiding the other. In v1, "AC7 … FAIL" left unclear which half failed.
- The totals aren't comparable across runs. v1 had 39 rows with one verdict each; v2 has 54 rows with two each. Most of the growth comes from rows v1 never had: field-table rows, edge cases and rules.

### 3.2 AC7 (tag fallback)

- **v1:** "AC7 Tag with note | FAIL | test_health_data.py:208; data.js:224 | Read `data.js:224`: `kind === 'release'` drops tag results." And separately: "V2 | PASS | … | Backend only".
- **v2:** "F2.AC7 | WARN | FAIL | … `reportModel` keeps only `kind==='release'`, so the page shows "No releases." and drops the tag and its note. No frontend test", with V2 marked "Data rule; the API delivers it. Display: see F2.AC7".
- **What changed:** both runs found the same bug. v2 also reports what the user sees instead ("No releases.", via `repo.html:885`). It notes that no frontend test covers it, and it links V2 to AC7 so the defect is counted once. v2 also found a second defect on the same path that v1 missed: the tag's provenance says `/releases` (rule:provenance).

### 3.3 R1 and R4

- **R1, v1:** "PASS | … Saw that the tests use a fixed `NOW` and that `compute_status`, `single_maintainer` and `releases_last_12_months` take `now`". The UTC clause was never checked (v1 log item 4).
- **R1, v2:** "PASS | PASS | … Both clauses hold: aware UTC datetimes, and `now` is an argument". The "judge every clause" rule made the run name both halves.
- **R4, v1:** "PASS | test_compute_status.py:79 | Parametrized test: `pushed_at=None` gives Quiet". The tooltip clause was ignored (v1 log item 5).
- **R4, v2:** "PASS | WARN | … The "any branch" tooltip exists as `commit` in metrics.js, but the report page never attaches it". This is the WARN that v1 log item 5 predicted. The "every clause" rule and the separate Shown column caught it.

### 3.4 S2

- **v1:** "S2 | WARN | test_refresh_rankings.py:419 | Grep found a draft test". The test was never opened or run (v1 log item 2).
- **v2:** "F2.S2 | WARN | PASS | test_refresh_rankings.py:419; ingest.py:87-94 | Drafts ignored: tested. "Tags don't count" holds by construction … but no test asserts it". v2 read `test_refresh_rankings.py:410-430` and put the file in the pytest run (the run count went from 71 to 104 tests). "Prereleases count" is now listed as "[DEFAULT]" under "Not judged" instead of counted against S2.
- Same verdict, but v2 has a grounded reason for it; v1's was a guess.

### 3.5 The strings rows

- **v1:** one row, "Strings word for word | FAIL | services.py:22-26; data.js:142; repo.html:562, :644; metrics.js:20, :23 | Compared the grep hits to the spec text". It mixed spec strings with `metrics.js` definitions and didn't separate punctuation from wording (v1 log item 10). The same Archived text also made AC1 a WARN (v1 log item 8), so one defect was counted twice.
- **v2:** each mismatch has its own row and severity:
  - punctuation only, WARN: C1 "`this. Check back in a minute.`", V3 "`No releases.`"
  - different words or missing, FAIL: field:Archived, field:Publisher ("User" vs "Personal account"), field:Contributors, C3, edge:100+ releases, AC7

  The `metrics.js` texts moved to "Related, out of scope". AC1 now says "Wording: see F2.field:Archived", so the defect is counted once.
- **New problem:** the summary row reads "rule:strings | PASS | PASS" even though eight string defects exist. The "one row per finding" rule left it nothing to count, so its verdict now looks like an all-clear. See §3.6 item 1.

### 3.6 What v2 still got wrong

1. **Pointer rows with a PASS verdict look clean when they aren't.** rule:strings shows "PASS | PASS" with eight mismatches in its note. rule:provenance shows "Shown PASS" with "Display: see F2.AC8", and AC8 is a FAIL. Someone scanning the verdicts reads these as passes. Pointer rows need their own value (e.g. `SEE F2.x`) that the counts exclude.
2. **AC6 repeats v1's overstatement.** v1 log item 6 said that `test_health_data.py:174` asserts only `contributors` and `stars`, not "every other field". v2 still gives it "Tested PASS" with the note "(stars and contributors still served)". It should be WARN.
3. **AC4 repeats v1's gap.** v1 log item 7 said that `data.test.js:301` doesn't assert the label `t: 'No license'`, and that amber was never checked against the tokens. v2 again writes "`warn` tone is amber" without reading `tokens.css` or the `--warn` value. AC1's "red" was likewise never checked against `--bad`.
4. **Shown PASS for data-only rules pads the count.** R1, R2 and M1–M4 get "Shown PASS" because "the spec describes only data". The skill allows that, but 6+ of the 41 Shown PASSes are display checks that couldn't fail. Data-only rows need a separate value (e.g. `API`).
5. **V2 and V3 are judged inconsistently.** Both are "return …" data rules. V2 gets "Data rule; the API delivers it". V3 gets "Shown WARN" for the page string "No releases.". By v2's own rule, V3 should be Shown PASS, and the "No releases." wording belongs under field:Last release, which quotes "No releases".
6. **"No test" Tested FAILs on edges that need no code are harsh.** For edge:mirrors ("treat as normal repositories"), a FAIL for "No test uses a mirror" calls missing work a defect. Its Shown PASS is also an inference from code that *doesn't* mention mirrors. By the skill's own wording ("Never mark PASS or FAIL … from an inference"), that should have been UNVERIFIED.
7. **v1's exceptions finding vanished.** v1 found "The view catches only `RepoNotFound`" (`views.py:27`). v1's after-run check found that `fetch.py:24-27` re-raises other errors, so a rate limit becomes a 500. That path belongs to F1, so v2 was right not to count it. But v2 never opened `views.py`, and it isn't under "Related, out of scope" either. v2 reports "rule:exceptions | PASS | PASS" from the health fetch layer only.
8. **The pytest count still isn't about F2.** "104 passed" includes every test in `test_refresh_rankings.py` and `test_repo_detail_api.py` (F0, F1, F3, F8 G5). v2's "run the test files you cite" fixed the missing-file problem (S2) but not this one. Running `-k` on the cited test names would make the number mean something.
9. **AC8 "hover" is unverified.** "It opens on click, not hover" comes from reading the `click` listener at `repo.html:936`. The run didn't check for any `mouseover`/`focus` handler elsewhere, though the grep for `data-info` and the popover block makes one unlikely.

### 3.7 Count check (after the run)

```bash
awk -F'|' '/^\| F2\.|^\| rule:/ {t[$3]++; s[$4]++; n++} END {for (k in t) print "Tested", k, t[k]; for (k in s) print "Shown", k, s[k]; print "Rows", n}' docs/hw5-yue/logs/check-spec-v2-F2.md
```

Output (sorted):

```
Rows 54
Shown FAIL 9
Shown PASS 41
Shown WARN 4
Tested FAIL 5
Tested PASS 40
Tested WARN 9
```

This matches the run's reported counts exactly. The script counts the table in §2; the awk program skips the quoted rows in §3 because they don't start with `| F2.` or `| rule:`.
