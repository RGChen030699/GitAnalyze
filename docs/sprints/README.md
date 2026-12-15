# Sprints

**How these were written:** reconstructed on 2026-12-15 from the git history (commit dates, conventional-commit scopes, `[red]` TDD commits), merged pull requests and issues. They record what shipped and when, not what was said in meetings. Standup notes and retro answers can't be recovered from git: the **Retro** section of each sprint has the facts the history shows, plus prompts for Richard and Yue to answer.

## Plan vs what happened

The PRD (§5) planned five 1-week sprints. The work came in five bursts instead:

| Sprint | Planned goal (PRD §5) | Actual dates | What actually shipped | Commits |
|---|---|---|---|---|
| [0](sprint-0.md) | Foundation: repo, CLAUDE.md, CI, deploy, F0 client + schema | Nov 22 | Repo, CLAUDE.md, GitHub client core (auth, rate limits, retries, ETags), first F1 parser cases, HW4 | 27 |
| [1](sprint-1.md) | Check one repository: F1, F2, F6 data | Nov 23–25 | Almost the whole product: F0 models and daily refresh, F1, F7 rankings, F2 health, F8 stars gained and Trending, F4 AI panel, F3, F5, F6, part of F9, live frontend | 273 |
| [2](sprint-2.md) | History and AI: F3, F4 | Dec 6 | HW5 skills (`/check-live`, `/deploy`, `/check-spec`, `/check-api`) with the Playwright and GitHub MCPs; product README; F4 issues #3 and #4 filed by `/check-spec` | 40 |
| [3](sprint-3.md) | Compare and browse: F5, F7, daily job | Dec 11 | Daily refresh hardened against quota waits (#7); Skills/Rules filter; archived Hide/Show switch | 17 |
| [4](sprint-4.md) | Trending and polish: F8, F6 glossary, F9 | Dec 14–15 | P3 hardening: maintainer-only admin auth, CI with coverage and E2E, security gates, OWASP checklist, hooks, CLAUDE.md modules, refresh limit, backlog issues #16–#22, a worktree PR | 44 |

Planned features were finished earlier than the plan (most in sprint 1), and the later sprints went to tooling, process and security. F9 and parts of F1 and F2 are still open as issues #20–#22.

## Template for the next sprint

```markdown
# Sprint N: <goal>
**Dates:** · **Planned:** <issues> · **Owner(s):**

## Standups
| Date | Who | Yesterday | Today | Blocked by |
|---|---|---|---|---|

## Shipped
- <PR #, what, which requirement IDs>

## Retro
- **Went well:**
- **Didn't:**
- **Change next sprint:**
```
