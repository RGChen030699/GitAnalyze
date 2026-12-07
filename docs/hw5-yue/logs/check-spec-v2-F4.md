# /check-spec v2: run log, F4 (AI capabilities and trust signals)

- **Date:** 2026-12-06
- **Branch:** `hw5-yue`
- **Skill:** `.claude/skills/check-spec/SKILL.md` (v2, commit `d0fbae6`)
- **Invocation:** `/check-spec F4 --file-issues`
- **Model:** Claude Opus 5.5 in Claude Code

## 1. How the run went

Commands and reads, in order:

| # | Action | Result |
|---|---|---|
| 1 | `ls docs/prd/F4-*.md` and read the file | Exactly one match: `docs/prd/F4-ai-capabilities.md` (78 lines, no lettered requirement IDs) |
| 2 | Listed `backend/`, `backend/tests/`, `frontend/`; grepped for `skill` | Rules in `backend/ai_capabilities/rules.py`, I/O in `scan.py`; tests in `test_ai_rules.py`, `test_ai_scan.py`, `test_ai_api.py` |
| 3 | Read all of `rules.py` (377 lines) and `scan.py` (71 lines) | Pure rules + one tree request + raw reads; `name` falls back to the folder name (rules.py:207) |
| 4 | Read all of `test_ai_rules.py`, `test_ai_scan.py`, `test_ai_api.py` | Assertions confirmed for each cited test |
| 5 | Grepped `frontend/data.js` and `frontend/repo.html` for the AI panel; read `repo.html:890-935` and `data.js:205-250` | `renderAI` at repo.html:904; panel-wide scripts note at :916; "Follows it" wording at :921 |
| 6 | Read the fixture header for `academy-guide`, `repositories/ai_fetch.py`, the view's AI call, `about.html:240-265`, the popover (`repo.html:~941`), `data.test.js` matches | Folded `>` description present; no archived branch in the scan path; `/about#ai` exists; popover shows Rule and File |
| 7 | `.venv/bin/python -m pytest backend/tests/test_ai_rules.py backend/tests/test_ai_scan.py backend/tests/test_ai_api.py -q` | `72 passed in 0.28s` |
| 8 | `node --test frontend/tests/data.test.js` | `pass 40`, `fail 0` |

## 2. The report as delivered

| ID | Tested | Shown | Evidence | Note |
|---|---|---|---|---|
| F4.AC1 | PASS | PASS | backend/tests/test_ai_rules.py:66,85; frontend/repo.html:915-919 | The recorded fixture gives 19 skills; `template/` is under possible skills; the table shows name and description |
| F4.AC2 | PASS | PASS | test_ai_rules.py:224,239; test_ai_api.py:68; repo.html:916,920 | One skill with `scripts/fill_form.py` shows the exact amber note. Multi-skill wording: see F4.field:Contains scripts |
| F4.AC3 | PASS | PASS | test_ai_rules.py:192; repo.html:918 | One skill, other path shown as "Also copied to …" |
| F4.AC4 | PASS | PASS | test_ai_rules.py:264; repo.html:923 | |
| F4.AC5 | PASS | PASS | test_ai_rules.py:300; repo.html:925 | |
| F4.AC6 | PASS | PASS | test_ai_rules.py:138; repo.html:912 | No skills and no possible skills; the page says nothing was found |
| F4.AC7 | PASS | PASS | test_ai_rules.py:168; repo.html:926 | Reason "No header found" (rules.py:59) |
| F4.AC8 | PASS | PASS | test_ai_rules.py:389; test_ai_api.py:90; repo.html:906,912; about.html:246 | "No AI capabilities found by our rules." with a link to `/about#ai` |
| F4.AC9 | PASS | PASS | test_ai_rules.py:92,270,305; repo.html:902,941 | The popover shows Rule and File for skills, agent files, MCP, possible skills and README |
| F4.field:AI skill (L1) | PASS | PASS | test_ai_rules.py:85; repo.html:915 | "Contains N AI skill(s)", with name, description and path |
| F4.field:Possible skills (L1b) | PASS | PASS | test_ai_rules.py:66,164,168; repo.html:926 | Each one is listed with its reason |
| F4.field:Set up for AI coding agents (L2) | PASS | PASS | test_ai_rules.py:274-286; repo.html:923 | All 7 file patterns are tested |
| F4.field:MCP server (L3) | PASS | PASS | test_ai_rules.py:300,310,315,328; repo.html:925 | All three clauses are tested, plus near misses |
| F4.field:README mentions (L4) | PASS | PASS | test_ai_rules.py:345,350; repo.html:927 | Case-insensitive; a hint only, so `has_ai` stays false |
| F4.field:Plugin manifest | PASS | PASS | test_ai_rules.py:364,369; repo.html:918 | String case: see rule:strings |
| F4.field:.mcp.json uses MCP | PASS | PASS | test_ai_rules.py:289; repo.html:924 | Shown as a note, not under level 3 |
| F4.field:Publisher | PASS | PASS | test_ai_rules.py:82,257; repo.html:910 | Both strings match the spec exactly |
| F4.field:Contains scripts | WARN | FAIL | test_ai_rules.py:407; rules.py:142-149; repo.html:916,920 | **Shown:** the note is one panel-wide line, not per skill. With more than one skill the words change: "All these skills include …" or "N of M skills include …". Each skill row gets only an amber "N scripts" chip. **Tested:** the spec says "or a `scripts/` folder", but a `scripts/` folder holding only data files (`.xsd`, `.txt`) gets no note, and the test asserts that narrower rule |
| F4.field:Standard format | WARN | FAIL | test_ai_rules.py:245,249; rules.py:207; repo.html:921 | **Shown:** "Follows it" / "Doesn’t fully follow it: …" vs spec "Follows the Agent Skills standard" / "Doesn't fully follow the standard: <reason>". **Tested:** if the header has no `name`, the folder name is used (rules.py:207), so the skill passes the name check with no name. No test covers this case |
| F4.field:Repository health | WARN | PASS | frontend/tests/data.test.js:96; repo.html:910 | The status tone is tested generically, but no F4 test checks that the panel carries the F2 label |
| F4.field:No score / safe label | PASS | PASS | test_ai_rules.py:397; repo.html:928 | |
| F4.detect:tree listing | WARN | PASS | test_ai_scan.py:35,60; scan.py:28,42 | One recursive request is tested. When the tree is truncated, the spec says "walk the subtrees non-recursively", but each subtree is fetched with `recursive=1`. That's a sensible reading, but it doesn't match the words; worth asking |
| F4.detect:vendored folders | PASS | PASS | test_ai_rules.py:116-135,138 | API-only rule |
| F4.detect:raw reading | PASS | PASS | test_ai_scan.py:35,50 | Files are read from raw with no Authorization header; one API call in total |
| F4.detect:tolerant YAML | PASS | PASS | test_ai_rules.py:96,150 | Byte-order mark, Windows line endings and folded `>` (fixture line 56) |
| F4.detect:duplicates by blob_sha | PASS | PASS | test_ai_rules.py:192,203; repo.html:918 | |
| F4.edge:truncated / Partial scan | PASS | PASS | test_ai_scan.py:81; repo.html:911 | Stops at 50 subtree requests |
| F4.edge:lower-case skill.md | PASS | PASS | test_ai_rules.py:179; repo.html:926 | |
| F4.edge:archived | FAIL | PASS | ai_fetch.py:18-23; views.py:31; test_ai_api.py:34 | The code has no archived branch, so archived repos are scanned normally. No test creates an archived repo (`make_repo` always sets `archived=False`) |
| rule:N/A | PASS | PASS | test_ai_api.py:103; repo.html:906,910 | Not scanned shows "AI capabilities: N/A"; no last-update date shows N/A |
| rule:exceptions | PASS | PASS | scan.py:56; ai_fetch.py:30; test_ai_scan.py:96; test_ai_api.py:103,165 | `GitHubError` is caught at each I/O boundary |
| rule:provenance | PASS | PASS | test_ai_scan.py:51; test_ai_api.py:116; repo.html:928 | |
| rule:strings | PASS | WARN | repo.html:918 vs spec F4:34 | Case only: spec "listed in plugin manifest", page "Listed in plugin manifest". The scripts and standard wording are counted in their field rows; every other quoted string matches |

1. **Not judged ([ASSUMPTION]/[DEFAULT]):**
   - The "Last updated" signal (F4:51). For reference only: the page renders "Repository last updated …" from `pushed_at` (repo.html:910).
2. **Related, out of scope:** None.
3. **Commands run:**
   - `.venv/bin/python -m pytest backend/tests/test_ai_rules.py backend/tests/test_ai_scan.py backend/tests/test_ai_api.py -q` → `72 passed in 0.28s`
   - `node --test frontend/tests/data.test.js` → `ℹ pass 40 · ℹ fail 0`
4. **Counts:** Tested: 28 PASS, 4 WARN, 1 FAIL, 0 UNVERIFIED · Shown: 30 PASS, 1 WARN, 2 FAIL, 0 UNVERIFIED · Rows: 33.
   - **Most important FAIL:** `F4.field:Contains scripts`. The safety warning is the one place F4 tells people to be careful. It isn't shown per skill, and on multi-skill repos like `anthropics/skills` its wording differs from the spec.
   - None of the 33 rows checks the AI panel as it renders on the page. Shown verdicts come from reading the code, not from a test.

## 3. GitHub MCP calls (`--file-issues`)

Three rows have a FAIL: `F4.field:Contains scripts`, `F4.field:Standard format` and `F4.edge:archived`. Every GitHub MCP call made in the run, in order:

| # | Tool | Arguments | Result |
|---|---|---|---|
| 1 | `mcp__github__search_issues` | owner `RGChen030699`, repo `GitAnalyze`, query `F4 field Contains scripts amber note per skill includes scripts wording`, fields `number,title,state`, perPage 10 | `{"incomplete_results":false,"items":[],"total_count":0}` |
| 2 | `mcp__github__search_issues` | same repo, query `F4 Agent Skills standard Follows wording` | `{"incomplete_results":false,"items":[],"total_count":0}` |
| 3 | `mcp__github__search_issues` | same repo, query `F4 archived repository AI scan test` | `{"incomplete_results":false,"items":[],"total_count":0}` |
| 4 | `mcp__github__search_issues` | same repo, query `F4`, perPage 20 | `{"incomplete_results":false,"items":[],"total_count":0}` |

No duplicates were found, so all three rows went on to a draft.

The skill's search step asks for the query `repo:RGChen030699/GitAnalyze is:issue <ID>`. This server's `search_issues` uses semantic matching, takes `owner` and `repo` as parameters, and is already limited to issues. So the run passed owner and repo as parameters, ran keyword queries, and added a plain `F4` query to cover the ID search.

### Issue creation

At first no issue was created. Draft 1 was shown with "Create this issue? (yes / no)", and the reply asked to save the log instead (commit `473cfc3`). In the next turn the user answered each draft separately.

| Draft | Row | Decision | Result |
|---|---|---|---|
| 1 | `F4.field:Contains scripts` | **Yes**, after adding a note to the body (below) | Created: https://github.com/RGChen030699/GitAnalyze/issues/3 |
| 2 | `F4.field:Standard format` | **Yes**, as drafted (answered after commit `e9bd7fa`) | Created: https://github.com/RGChen030699/GitAnalyze/issues/4 |
| 3 | `F4.edge:archived` | **No** (a missing test isn't a user-facing defect) | Not created; `issue_write` not called |

In total, two `issue_write` calls were made (calls 5 and 6 below) and two issues exist: https://github.com/RGChen030699/GitAnalyze/issues/3 and https://github.com/RGChen030699/GitAnalyze/issues/4.

**Draft 1 change before creating.** The user asked for this line in the body: "Note: commit 02f51a0 deliberately counts only code files as scripts, so the data-only scripts/ folder case is a spec-vs-code decision for the team, not necessarily a bug." Before adding it, the run checked that `02f51a0` exists: `fix(F4): count only code files as scripts; ignore a skill's own dependency files for MCP [green]`, which changes `backend/ai_capabilities/rules.py`.

**Draft 3 declined, and why.** The user said no because a missing test isn't a user-facing defect. Archived repositories are already scanned normally: the scan path has no archived branch (`ai_fetch.py:18-23`, `views.py:31`). Users see correct behaviour, so the row's Tested FAIL is a coverage gap, not a bug to track. This matches the v3 observation below: test-only gaps need their own rule.

| # | Tool | Arguments | Result |
|---|---|---|---|
| 5 | `mcp__github__issue_write` | method `create`, owner `RGChen030699`, repo `GitAnalyze`, title `F4.field:Contains scripts: amber note is panel-wide with different wording, not per skill`, labels `["bug"]`, body = draft 1 + the 02f51a0 note | `{"issue":{"id":"6837248506","url":"https://github.com/RGChen030699/GitAnalyze/issues/3"},"method":"create"}` |
| 6 | `mcp__github__issue_write` | method `create`, owner `RGChen030699`, repo `GitAnalyze`, title `F4.field:Standard format: wording differs from spec, and a header with no name passes the name check`, labels `["bug"]`, body = draft 2 as shown | `{"issue":{"id":"6837287157","url":"https://github.com/RGChen030699/GitAnalyze/issues/4"},"method":"create"}` |

**Draft 1, as created (issue #3)**

- **Title:** `F4.field:Contains scripts: amber note is panel-wide with different wording, not per skill`
- **Label:** `bug`
- **Body:**
  > **Spec** (docs/prd/F4-ai-capabilities.md:50): Contains scripts → Amber note: "This skill includes scripts that can run on your computer. Read them before installing." AC (F4:60): "that skill shows the amber 'includes scripts' note."
  >
  > **Tested:** WARN · **Shown:** FAIL
  >
  > - `frontend/repo.html:916` renders one panel-level alert. When there is more than one skill the text becomes "All these skills include …" or "N of M skills include …". Each skill row (repo.html:920) gets only an amber "N scripts" chip.
  > - `backend/ai_capabilities/rules.py:142-149` and `backend/tests/test_ai_rules.py:407`: a `scripts/` folder holding only data files gets no note. The spec says "or a `scripts/` folder" counts.
  >
  > Note: commit 02f51a0 deliberately counts only code files as scripts, so the data-only scripts/ folder case is a spec-vs-code decision for the team, not necessarily a bug.
  >
  > Either show the spec's note on each skill that has scripts, or update the spec to match the aggregated design.
  >
  > **Run:** `.venv/bin/python -m pytest backend/tests/test_ai_rules.py backend/tests/test_ai_scan.py backend/tests/test_ai_api.py -q` → 72 passed in 0.28s
  >
  > Found by `/check-spec F4 --file-issues` (v2), 2026-12-06.

**Draft 2, as created (issue #4)**

- **Title:** `F4.field:Standard format: wording differs from spec, and a header with no name passes the name check`
- **Label:** `bug`
- **Body:**
  > **Spec** (docs/prd/F4-ai-capabilities.md:52): Standard format → "`name` is 1–64 lowercase letters, digits or hyphens, matches the folder name, and `description` is 1–1,024 characters (Agent Skills specification)". Display: "Follows the Agent Skills standard" or "Doesn't fully follow the standard: <reason>".
  >
  > **Tested:** WARN · **Shown:** FAIL
  >
  > - **Wording:** `frontend/repo.html:921` shows "Follows it" / "Doesn’t fully follow it: <reason>" in a column headed "Agent Skills standard". The spec's words are "Follows the Agent Skills standard" / "Doesn't fully follow the standard: <reason>".
  > - **Missing name:** `backend/ai_capabilities/rules.py:207` uses the folder name when the header has no `name` (`name = header["name"] or basename(folder)`). `standard_problems` then sees a name that matches the folder, so a skill with no `name` is shown as following the standard. No test covers this case. `backend/tests/test_ai_rules.py:245,249` test only a present name.
  >
  > Expected: show the spec's wording, and report a missing `name` as a standard problem. The folder name can still be used as the display name.
  >
  > **Run:** `.venv/bin/python -m pytest backend/tests/test_ai_rules.py backend/tests/test_ai_scan.py backend/tests/test_ai_api.py -q` → 72 passed in 0.28s
  >
  > Found by `/check-spec F4 --file-issues` (v2), 2026-12-06.

## 4. Observations for v3

- The skill's search query syntax (`repo:… is:issue <ID>`) doesn't fit this MCP server's semantic `search_issues`. v3 should say to pass `owner` and `repo` as parameters.
- `F4` has no lettered requirement IDs, so the run made up `F4.detect:*` row IDs for the §3 detection rules. v3 should say how to name rows for a spec with no requirement IDs.
- A FAIL for a missing test, with no code defect (`F4.edge:archived`), fits neither `bug` nor `documentation`. The user declined to file it because a missing test isn't a user-facing defect. v3 should not offer issues for Tested-only FAILs when Shown passes, or should list them separately as coverage gaps.
- Tested was judged on backend data, because no test renders `renderAI`. The skill doesn't say whether display-only clauses ("it says …") need a frontend test for Tested PASS.
