# Sprint 4: Production hardening (P3)

**Dates:** Mon Dec 14 – Tue Dec 15, 2026 · **Planned (PRD §5):** F8 ranking and Trending, F6 glossary page, F9 trends (F8 and F6 already shipped; F9 moved to issue #20)

## Standups

*Async updates Yue posted in the team chat, written up here on Dec 15 from the commits, PRs, run logs and skill logs they refer to. Richard adds his own rows.*

| Date | Who | Done since last update | Next | Blocked by |
|---|---|---|---|---|
| Tue Dec 15 (morning) | Yue | Checked the repo against the P3 rubric: missing an AI PR review stage, a test-running Stop hook, human PR reviews and standups | Build the two missing pieces in parallel | Local `main` was 69 commits behind; pulled first |
| Tue Dec 15 (afternoon) | Yue | Two features in parallel, each in its own git worktree: #33 AI PR review workflow (`claude-code-action`, C.L.E.A.R. prompt) and #32 Stop hook that blocks finishing while pytest is red (`[red]` → `[green]`) | Review Richard's #8–#24 with C.L.E.A.R.; Richard reviews #32 and #33 | #33 needs a `CLAUDE_CODE_OAUTH_TOKEN` repo secret before the AI review can run |
| Tue Dec 15 (evening) | Yue | C.L.E.A.R. reviews on Richard's PRs | Video script, blog post, reflection | — |
| Mon Dec 14 (evening) | Richard | Maintainer-only admin sign-in, with the dashboard kept public. Restyled the admin to match the site, with the same light/dark mode | CI and security gates | `ModelAdmin` isn't subscriptable at runtime, which broke the admin typing; fixed |
| Mon Dec 14 (night) | Richard | CI (#8): lint, types, Postgres 16, 95% coverage gate, E2E. Security (#9): gitleaks, pip-audit, bandit. Split CLAUDE.md (#10), OWASP checklist and security-reviewer agent (#11), hooks (#12) | Limit public refreshes so no one can burn our GitHub token | — |
| Tue Dec 15 (early morning) | Richard | Refresh limit per IP (#14): counter row locked while it's updated, IPv6 grouped per /64. README security section (#15), sprint summaries (#31) | Pin the GitHub Actions to commit SHAs (#16) | Needed the real visitor IP behind Vercel, so I added a temporary probe first (#13). `test_AUTH2` went red because its fixed date fell behind the real clock (#23) |
| Tue Dec 15 (afternoon) | Richard | Admin button uses the accent fill (#40), Mermaid architecture diagram (#41) | Admin "Run full refresh now" | — |
| Tue Dec 15 (night) | Richard | Case-insensitive admin username (#42), "Run full refresh now" (#43), removable last repo on compare (#44), limit set to 25 per hour (#46) | Pre-commit secret scan, PR template | gitleaks flagged a fake test password; reviewed it and allowed that one finding (#42) |
| Wed Dec 16 (early morning) | Richard | Auto memory evidence (#48), gitleaks pre-commit (#50) and PR template (#51) built in parallel worktrees, parallel-dev doc and sprint plans (#52). C.L.E.A.R. reviews on Yue's #32, #33 and #47 | Blog, video, reflection | `GITHUB_DISPATCH_TOKEN` not set in Vercel yet, so the full refresh button shows a setup message |

## Plan

*Written up after the sprint from PRD §5 and the issues; the plan itself was set at the start.*

- **Goal:** Production hardening for P3.
- **Scope:**
  - CI with coverage, E2E and security gates (gitleaks, pip-audit, bandit)
  - Admin sign-in, refresh limit and OWASP review (issues #16–#19)
  - Hooks, agents, skills and the CLAUDE.md split
  - F8 / F6 glossary polish; F9 trends if time allows (moved to #20)
- **Done when:** Every PR runs CI and AI review green, and the live site passes the OWASP checklist.

## Shipped

**Auth and admin**
- Maintainer-only admin login: a public dashboard by design, with two roles (visitor and maintainer).
- The admin restyled to the site's look, with an Admin button, light/dark sync and the "Admin sign-in" page.

**Pull requests**
- **#8:** CI. Lint, format, types, migrations on PostgreSQL 16, tests with a 95% coverage gate (99% actual), frontend tests, and Playwright E2E.
- **#9:** security gates (gitleaks, pip-audit, bandit). bandit found a real issue: the Trending feed's XML is now parsed with `defusedxml`.
- **#10:** CLAUDE.md split into `@import` modules.
- **#11:** OWASP Top 10:2025 checklist, Definition of Done, and the `security-reviewer` agent.
- **#12:** Claude Code hooks that block `.env` and committed-migration edits and format edited Python.
- **#13 / #14:** refresh limit, 5 full refreshes per hour per IP. The `security-reviewer` agent found four problems in the first version, all fixed. The race fix was checked on PostgreSQL: 40 parallel requests let exactly 5 through.
- **#15:** README section on security and access.
- **#23:** fixed a test that started failing after a fixed date.
- **#24:** every GitHub Action pinned to a commit SHA, plus Dependabot. Built in a **git worktree**, and closes #16.

**Backlog:** issues #16–#22 filed with acceptance criteria (OWASP gaps, F1, F2, F9).

## Who

44 commits, Claude-assisted in Richard's sessions. 18 `[red]` commits. Every change went through a PR with green CI.

## Against the plan

The planned features were done. This sprint covered the P3 requirements: auth, CI/CD, security gates, hooks, agents, modular CLAUDE.md, issues and a worktree.

## Retro

**From the history:**
- CI paid for itself on day one. It caught an unformatted test, and later a time-bomb test that started failing after a fixed date (#23).
- The security review caught a race condition that sequential tests couldn't.
- PRs #8–#24 were merged without a human review.

**For the team to answer:**
- Yue: review #8–#24 (C.L.E.A.R.) and note anything you'd change.
- What should the next sprint take from issues #17–#22?

**Richard:**

- Next sprint: security first, a global hourly cap on full refreshes (#17) and locking out repeated failed admin logins (#18). Then F9 issue and PR trends (#20).

**Yue:**

- 
