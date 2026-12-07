---
name: check-spec
description: Read-only audit of one GitAnalyze feature against its spec in docs/prd/. Use when asked whether a feature (F0–F9) is fully tested, shown to the user, or follows the spec and CLAUDE.md rules, e.g. before opening a PR or after finishing a feature. Reports one table with separate Tested and Shown verdicts and file:line evidence. With --file-issues, drafts GitHub issues for verified failures and files each one only after the user says yes.
argument-hint: <F-id, e.g. F2> [--file-issues]
allowed-tools: Read, Grep, Glob, Bash(.venv/bin/python -m pytest:*), Bash(node --test frontend/tests/data.test.js), mcp__github__search_issues, mcp__github__issue_read, mcp__github__get_label
---

# /check-spec <F-id> [--file-issues] (v2)

Audit one feature against its spec. Earlier versions are in `versions/`; the reason for each change is in `CHANGELOG.md`.

## Hard rules
- Read-only: never edit, create or delete code, tests or docs. Never touch the database or the live GitHub API for app data.
- Run only these two commands, from the repo root, with no `POSTGRES_DB` exported:
  - `.venv/bin/python -m pytest <the test files you cite> -q`
  - `node --test frontend/tests/data.test.js` (only if you cite it)
- The only write allowed is creating an issue in `--file-issues` mode, one at a time, after an explicit yes for that issue.

## 1. Scope
Read `docs/prd/<F-id>-*.md` (stop if there is not exactly one match) and `CLAUDE.md`. Don't read other F-specs. Every item below gets its own row:
- **Requirement IDs**, qualified with the feature: `F2.L1`, not `L1` (F1 and F0 reuse letters).
- **Acceptance criteria**, as `F2.AC1`, `F2.AC2` … in spec order.
- **Field-table rows** (the "what it shows" table), as `F2.field:<name>`.
- **Edge cases**, as `F2.edge:<short name>`.
- **CLAUDE.md rules** that apply: `rule:N/A` (missing data is N/A, never 0), `rule:exceptions` (specific exceptions, each error path handled), `rule:provenance` (`source` and `fetched_at` kept), `rule:strings` (see §4). If one doesn't apply, give it a row saying why.

Items tagged `[ASSUMPTION]` or `[DEFAULT]` are **listed, not judged**, and so are rules that only encode an `[ASSUMPTION]` value (e.g. a threshold). Judge the rest of such a rule only if it has a clause that doesn't depend on the tagged value.

Judge **every clause** of a rule. "Dates in UTC **and** every rule takes `now`" is two clauses; one unchecked clause makes the column WARN, not PASS.

## 2. Verify before verdict
For each row, fill two columns:
- **Tested**: a test asserts this exact behaviour. Open the test, read the assertion, and run its file. Matching the test name isn't enough. The test must also belong to this feature: check its file and docstring, not just the ID in its name.
- **Shown**: follow the code path from the rule to where the user gets it: rule → serializer/API field → `frontend/data.js` → `frontend/repo.html` render. Cite the last link you read. If the spec describes display ("shows", "in amber", "on hover"), the page must deliver it. If the spec describes only data, the API is enough. If a criterion says "when I open it", judge Shown on the page.

Values for each column:
- `PASS`: you read it, and it fully does what the spec says.
- `WARN`: partly; the Note names the missing clause.
- `FAIL`: you read the code or the tests, and it isn't there or is wrong.
- `UNVERIFIED`: you didn't open the code or test, or didn't run the test. Never mark PASS or FAIL from a grep line or an inference.

A backend PASS with a frontend gap is `Tested PASS | Shown FAIL`. It never becomes PASS overall.

## 3. One row per finding
- Each defect appears in **one** row: the most specific ID it breaks. Other rows that share it say "see F2.x" in the Note, and their verdict doesn't count it again.
- A defect in another feature's code or spec (e.g. an F9 metric, an F1 view path) goes under **Related, out of scope**: one line with file:line. It isn't counted.

## 4. Strings (`rule:strings`)
Compare only user-facing strings that **this spec** quotes. Quote both sides, with file:line.
- Same words, punctuation or case only (e.g. `, check back` vs `. Check back`): **WARN**.
- Different words, or the string is missing: **FAIL**.
- Text not quoted in this spec (e.g. `metrics.js` definitions) isn't judged here. Put it under Related, out of scope if it contradicts the spec.

## 5. Output
One table, with these columns only:

| ID | Tested | Shown | Evidence | Note |
|---|---|---|---|---|
| F2.V2 | PASS | FAIL | backend/tests/test_health_data.py:208; frontend/data.js:224 | API returns the tag; page drops `kind: 'tag'` |

Then:
1. **Not judged ([ASSUMPTION]/[DEFAULT]):** each item with its spec line.
2. **Related, out of scope:** one line each, or "none".
3. **Commands run:** each command and its last output line (e.g. `12 passed in 0.3s`).
4. **Counts:** compute them from the table after writing it, by counting the rows, not from memory: `Tested: N PASS, N WARN, N FAIL, N UNVERIFIED · Shown: N PASS, N WARN, N FAIL, N UNVERIFIED · Rows: N`. Then name the most important FAIL.

## 6. --file-issues (only when the argument is given)
After the report, for each row with a FAIL in either column (never for WARN or UNVERIFIED):
1. Search for duplicates with `mcp__github__search_issues`, query `repo:RGChen030699/GitAnalyze is:issue <ID>` and again with 2–3 key words. If a matching issue exists, show its number and title and skip this row.
2. Show the draft:
   - **Title:** `<ID>: <what is wrong>`, e.g. `F2.AC7: tag fallback is dropped, Last release shows N/A`
   - **Body:** the spec quote (with spec file:line), Tested and Shown verdicts, file:line evidence, and the run's test command and result.
   - **Label:** `bug` when code behaves wrongly; `documentation` when only text or docs are wrong.
3. Ask: "Create this issue? (yes / no)". Create it with `mcp__github__issue_write` only after a yes **for this issue**. That tool is not in `allowed-tools`, so Claude Code's permission prompt follows as a second check. A yes covers only that one draft. Report the new issue's URL, then move to the next.
