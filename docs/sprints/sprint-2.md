# Sprint 2: Skills, MCP and the product README (HW5)

**Dates:** Sat Dec 6 – Sun Dec 7, 2026 · **Planned (PRD §5):** F3 star history, F4 AI capabilities (both already shipped in sprint 1)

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
- Were the check-spec findings (#3, #4) a spec problem or a code problem? They're still open.
