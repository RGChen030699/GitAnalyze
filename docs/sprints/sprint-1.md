# Sprint 1: Check one repository (and most of the product)

**Dates:** Mon Nov 23 – Wed Nov 25, 2026 · **Planned (PRD §5):** F1, F2, F6 data fields · **Done when:** "paste a link → see a health summary with source and date on every number"

## Plan

*Written up after the sprint from PRD §5 and the issues; the plan itself was set at the start.*

- **Goal:** "Check one repository".
- **Scope:**
  - F1 lookup: paste a link or search (L1–L7)
  - F2 health summary and status rules
  - F6 source and fetch time on every number
- **Done when:** Paste a link and see a health summary with source and date on every number.

## Shipped

- **F1 lookup:** the parser's remaining criteria (PR #1 by Yue: L1; PR #2 by Richard: criteria 2–6), and pasted links and `owner/name` opening a report or comparison.
- **F0:** models with provenance, on-demand fetch with a 24-hour cache (L4), and the daily refresh commands (`refresh_rankings`, `refresh_trending`, `refresh_ai`).
- **F7 rankings:** filters, result limit and paging. The daily refresh covers 17 languages with `--limit 1000`, at 9:00 UTC with backup checks.
- **F2 health:** status, single maintainer, releases, commit chart and license rules, fetched on report open and cached 24h.
- **F8:** stars gained over 7/30/365 days, and GitHub Trending daily/weekly/monthly through the RSS feed.
- **F4:** AI capability detection with trust signals, and the report's AI and trust panel showing the rule and file behind each finding.
- **F3** star history chart, **F5** compare and export, **F6** source and fetch time on every metric, plus `/about`.
- **F9:** only the "Will my bug reports get answered?" rule; its inputs aren't collected (issue #20).
- Report page UI: README sections with Load more / Show less, spinners and filter layout.

## Who

273 commits: Richard 169, Claude-assisted 104. 102 `[red]` commits: this sprint was strict TDD.

## Against the plan

Far past the plan: sprints 2 and 3's features (F3, F4, F5, F7, F8) shipped here too.

## Retro

**From the history:**
- One very large burst: 184 commits on Nov 24 alone.
- The refresh time changed three times (12:00 → 8:00 → 9:00 UTC) before it settled.
- No pull requests except #1 and #2: most work went straight to `main`.

**For the team to answer:**
- Was the pace sustainable?
- What was hardest to review at this speed?
- Should future feature work go through PRs?

**Richard:**

- Pace: not really sustainable. About 270 commits in three days, most of them on Nov 24.
- Hardest to review: that much AI-written code, because it all went straight to main with no PRs.
- PRs: yes. From sprint 4 on, every change went through a PR with CI and a review, and that worked better.

**Yue:**

- 
