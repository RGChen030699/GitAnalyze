# MCP setup: Playwright

GitAnalyze is a dashboard, so most bugs show up in a browser rather than in a unit test. The Playwright MCP server lets Claude Code open a real browser, click through a page, read what is on screen and take screenshots. Before, someone had to do those checks by hand.

## What it enables

- **Click-through checks after a change.** Claude can open a report page, press Load more and Show less, and confirm that each step moves the same amount (the README rule from the last sprint).
- **Accessibility snapshots.** Playwright returns the page as an accessibility tree (roles, names and states), so Claude can check button labels, `hidden` states and focus without guessing from a picture.
- **Screenshots for evidence.** A screenshot of the exact state Claude tested can go into a PR or a homework log.
- **Console errors.** Claude can read the browser console and catch JavaScript errors that tests in Node never see.

## Setup (how to reproduce)

You need Node 18 or newer (`node --version`) and Claude Code.

1. From the repo root, add the server with project scope so it is saved in the repo:

   ```bash
   claude mcp add --scope project playwright -- npx @playwright/mcp@latest
   ```

   Output:

   ```text
   Added stdio MCP server playwright with command: npx @playwright/mcp@latest to project config
   File modified: /home/claude/gitanalyze/.mcp.json
   ```

2. That writes `.mcp.json`, which is committed. It holds no secrets:

   ```json
   {
     "mcpServers": {
       "playwright": {
         "type": "stdio",
         "command": "npx",
         "args": ["@playwright/mcp@latest"],
         "env": {}
       }
     }
   }
   ```

3. Start `claude` in the repo. Claude Code asks whether to trust the project's MCP servers; choose **Use this MCP server** ([screenshot](screenshots/mcp-approval-prompt.png)). Until then, `claude mcp list` shows it as `⏸ Pending approval (run claude to approve)`. If `git pull` seems to bring nothing, check you're on `main`: on another branch, the pull updates `origin/main` but not your files, so `.mcp.json` never appears. That happened during setup.

4. Run `/mcp` inside Claude Code. `playwright` should show as connected under **Project MCPs** ([screenshot](screenshots/mcp-playwright-connected.png)), with tools such as `browser_navigate`, `browser_click`, `browser_snapshot` and `browser_take_screenshot`. `@latest` currently exposes 25 tools; version 0.0.68, used in the cloud runs, has 22.

5. The first run downloads the package through `npx`. If Playwright says no browser is installed, run `npx playwright install chrome` once.

Anyone who clones the repo gets the same server from `.mcp.json`; they only repeat steps 3–5.

## Demonstrated workflows

- [`logs/mcp-demo.md`](logs/mcp-demo.md): Claude drives the Playwright MCP server to test the README controls on a report page, recording every tool call, its result and a screenshot.
- [`logs/check-live-v1-run1.md`](logs/check-live-v1-run1.md) and [`logs/check-live-v2-run2.md`](logs/check-live-v2-run2.md): the `/check-live` skill runs on top of this server against production. It found a 404 on every visit, confirmed the fix, and measured a 5.2-second home-page load.

## Safety

- The server runs a local browser. It gets no tokens or passwords, and `.mcp.json` contains none.
- `.claude/settings.json` still denies `curl` and `wget`, so web access goes through the browser tool, where each call is visible in the session.
