---
name: check-live
description: Smoke-test the live GitAnalyze site in a real browser with the Playwright MCP. Use after a deploy, or when the user asks whether the site works.
---

# /check-live (v1)

Open the live site in a browser and check that the main pages work.

## Steps

1. Open https://gitanalyze-eta.vercel.app/ with `browser_navigate`.
2. Take a `browser_snapshot` and check the rankings table has rows.
3. Open https://gitanalyze-eta.vercel.app/repo/anthropics/skills and check the report loads.
4. In the README section, click Load more, then Show less, and check the README grows and shrinks.
5. Read `browser_console_messages` and check there are no errors.
6. Take a screenshot with `browser_take_screenshot`.
7. Tell the user whether the site passed.

## Constraints

- Only read the site. Don't submit forms or change anything.
- Use the Playwright MCP tools, not `curl`.
