# Sprint 2: Skills, MCP and the product README (HW5)

**Dates:** Sun Dec 6 – Mon Dec 7, 2026 · **Planned (PRD §5):** F3 star history, F4 AI capabilities (both already shipped in sprint 1)

## Standups

*Async updates Yue posted in the team chat, written up here on Dec 15 from the commits, PRs, run logs and skill logs they refer to. Richard adds his own rows.*

| Date | Who | Done since last update | Next | Blocked by |
|---|---|---|---|---|
| Sun Dec 6 (morning) | Yue | HW5 kickoff: picked my two skills, `/check-spec` and `/check-api` | Write `/check-spec` v1, connect the GitHub MCP, run it on F2 | — |
| Sun Dec 6 (afternoon) | Yue | `/check-spec` v1 → v2 on F2. v1 said "30 PASS" but its table had 29, so v2 recounts from the rows and splits Tested from Shown. Ran v2 on F4 and filed #3 and #4 | `/check-api` v1 | `/check-api` v1 sent 0 requests: `Bash(curl:*)` is denied in `.claude/settings.json`. Kept the deny rule and redesigned the skill instead |
| Sun Dec 6 (evening) | Yue | `/check-api` v2: I run `probe.sh`, Claude judges the output. Worked locally and on production. Opened and merged PR #5 (HW5) and PR #6 (product README) | Hand #3 and #4 to Richard; v3 ideas are in the CHANGELOGs | The probe prints only 400 bytes per body, so 10 rankings rows stayed UNVERIFIED |
| Sun Dec 6 (early afternoon) | Richard | `/ship` skill v1 → v2, Playwright MCP added at project scope. Fixed null characters in the AI panel that Postgres couldn't store (`[red]` → `[green]`) | Make the skill confirm the production deploy, not a preview | Claude Code 2.1.337 has a built-in `/ship`, so I renamed mine to `/deploy` (v2.3) |
| Sun Dec 6 (afternoon) | Richard | `/check-live` v1 → v2 from a run against production. It found a missing favicon (404 on every visit), which I fixed test first | Run it again and log the runs with screenshots | Run 3 used a stale page reference; v2.1 adds a rule to re-read the page before clicking |
| Sun Dec 6 (late afternoon) | Richard | `/check-live` v2.1 run 4: 0 failed calls. HW5 retrospective cut to two pages, saved as a PDF with links | Fix #3 and #4 from Yue's `/check-spec` run | — |

## Plan

*Written up after the sprint from PRD §5 and the issues; the plan itself was set at the start.*

- **Goal:** "History and AI".
- **Scope:**
  - F3 star history
  - F4 AI capabilities and trust signals
  - HW5: /check-spec and /check-api skills, GitHub MCP, product README
- **Done when:** Star history chart and AI capability panel work on any public repository.

## Shipped

- **Richard (HW5):**
  - `/check-live`, which smoke-tests the live site in a real browser through the Playwright MCP (v1 → v2 → v2.1, with logs);
  - `/deploy`, the ship flow (renamed from `/ship` to avoid Claude Code's built-in command);
  - the HW5 retrospective.
- **Yue (HW5, PR #5):** `/check-spec`, which audits a feature against its spec and can file issues, and `/check-api`, the API contract check, with the GitHub MCP.
- **Product README** (PR #6, Yue).
- **Issues #3 and #4** filed by `/check-spec F4 --file-issues`: F4 wording and per-skill script notes.
- Fixes found by those checks: a favicon (stopped 404s in the logs), and null characters removed from the AI panel so Postgres can store it.

## Who

40 commits: Yue 21, Claude-assisted 19 (Richard's HW5 work). 2 `[red]` commits.

## Against the plan

The planned features were already done, so the sprint went to Claude Code tooling. That tooling then found real defects: #3, #4, the favicon, the null characters.

## Retro

**From the history:** the skills paid off at once, with two issues and two fixes in the same sprint. Both partners opened PRs (#5 and #6, by Yue).

**For the team to answer:**
- Which skill do you still use?
- Were the check-spec findings (#3, #4) a spec problem or a code problem? Yue closed both on Dec 15.

**Richard:**

- Skills still used: `/check-spec` and `/deploy`. `/check-live` is useful after a deploy.
- #3 and #4: a code problem. The code's wording had drifted from the spec, and the spec was right.

**Yue:**

- 
