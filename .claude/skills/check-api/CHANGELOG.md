# /check-api changelog

`SKILL.md` is the current version (v2). Earlier versions are kept in `versions/`: [`v1.md`](versions/v1.md) and [`v2.md`](versions/v2.md). v2 adds [`probe.sh`](probe.sh).

## v2 (2026-12-06): I run the probe, Claude judges

Written from the two blocked v1 runs ([`docs/hw5-yue/logs/check-api-v1-run0-blocked.md`](../../../docs/hw5-yue/logs/check-api-v1-run0-blocked.md)). "Problem 1" and "Problem 2" refer to its "Problems with v1" list.

| # | Change | Why | Evidence |
|---|---|---|---|
| 1 | **Claude never sends requests.** It shows `!bash .claude/skills/check-api/probe.sh <base>`, ends its turn, and judges only the output pasted into the conversation. `curl` is dropped from `allowed-tools` (now `Read, Grep`) | `.claude/settings.json` denies `Bash(curl:*)`, and deny beats every allow, so v1 could not send a single request. The deny is kept on purpose: it stops Claude from sending data out with `curl`/`wget`. A command typed with `!` is the user's own, so it is outside Claude's permission check | Problem 2. Four denials in 12–26 ms across runs 0 and 1, with no prompt shown; `.claude/settings.json:40`, added in `64cd297` |
| 2 | **Fixed `probe.sh`:** one literal `get "<path>"` line per request, all through a single GET-only `curl` call; no loops, no request built from user input; base URL must be one of two exact values | v1 told Claude to send requests but not how, so run 0 built a script with variables, a shell function and loops. A fixed file can be read once and trusted, and each run sends the same requests | Problem 1: run 0, attempt 1 (the compound script) |
| 3 | **Hard stops inside the script**, not just in the prompt: `REFUSED` for any other base URL, `STOPPED` after 10 `/api/repos/` requests (the probe sends 4), `curl -q` so `~/.curlrc` can't add a header or token, no `-v`/`--trace`, no `env` output | v1's limits were instructions to Claude. With the user running the script, the script itself has to enforce them | v1 "Hard rules" (10-request cap, no token). Checked: `bash probe.sh https://evil.example` → `REFUSED`, exit 2, nothing sent |
| 4 | **Never suggest loosening settings** and never work around the deny (another client, a Python one-liner, a subagent) | Run 0 told the user to add `Bash(curl -s:*)` to `settings.local.json`. That was wrong, since an allow can't beat a deny, and it pointed at weakening a safety rule | Run 0's closing advice, corrected in the log's "Root cause" section |
| 5 | **Fixed known repo** `octocat/Hello-World` for P1/P2, instead of "the first `full_name` from request 1" | A request built from a server response can't be a literal line in the script. A fixed repo also makes runs comparable | v1 §2 step 3 |
| 6 | **Provenance and null-not-0 come from a local summary block.** After P1, the probe runs three `jq` filters on the full saved body and prints the field names that fail; no extra request | Only the first 400 bytes of each body are printed, and the repo detail JSON is much longer, so v1's provenance checks couldn't be judged from the body alone | v1 §3 "Provenance" and "Null, never 0". Filters checked offline on a sample body: they flagged `license` (missing `fetched_at`) and `forks` (0 with null provenance) |
| 7 | **`UNVERIFIED` verdict:** for a request missing from the output, or a body cut off before the needed part | When Claude judges pasted output, a missing block must not look like a pass | New with change 1 |
| 8 | **Expected-results table (R1–R19, P1–P4)** with one row per probe request; counts computed from the table rows | v1 gave the expectations as prose; the table lets every output block be matched to one row | v1 §2 |

### Kept from v1
- Same checks: status codes, JSON errors (HTML is always FAIL), the unknown-repo 404 in the F1 wording, provenance, null-not-0, time per request with WARN over 3 s.
- Same output: one table `Request | Expected | Actual | Verdict | Note`, then base URL, request counts, verdict counts, and the most important FAIL.

### Not in v2
- `--file-issues` (planned in `docs/hw5-yue/terminal-prompts.md`, step 6). Not part of this change; candidate for v3 once a v2 run has produced trustworthy FAILs.

## v1 (2026-12-06)

First version (commit `4b5487a`). Claude sends GET requests with `curl -s`. Never ran: both runs were blocked by the project deny rule on `Bash(curl:*)`. See [`docs/hw5-yue/logs/check-api-v1-run0-blocked.md`](../../../docs/hw5-yue/logs/check-api-v1-run0-blocked.md).
