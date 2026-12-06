# HW5 Retrospective: the /check-live skill and Playwright MCP

GitAnalyze team · December 2026

We built one custom skill, `/check-live`, on top of one MCP server, Playwright. The skill smoke-tests the production site the way a visitor sees it: home rankings, a report page, the README controls, console errors, failed requests and load time. It ends with a PASS/WARN/FAIL table. We chose it because GitAnalyze is a dashboard, and most of its recent bugs only showed up in a browser.

## How the custom skill changed our workflow

Before `/check-live`, "does it work on the live site?" meant one of us opening the page, clicking around and reporting back. During the README work that took about fifteen rounds: a dropdown opening over its own box, a Show less that undid the wrong amount, a floating arrow that appeared too early. Each round depended on someone noticing, and on their window size.

Our first draft (v1) looked reasonable: open the home page, check the table has rows, open a report, click Load more and Show less, read the console, take a screenshot. Running it against production showed it was worse than no check, because it reported a pass that wasn't true.

- **It checked before the data arrived.** The "rows" it found were the header and a "Loading rankings" row, and the report was still showing "Loading report", so the README buttons didn't exist and the README check never ran.
- **It read the console on the wrong page.** The home page logged a favicon 404 on every visit, but v1 only read the console at the end, on the report page, which was clean.
- **It had no window size and no thresholds.** The README rules are defined relative to the window, so the 197px it measured couldn't be judged against anything.

v2 turned each failure into a rule:

- **Wait for data, not time.** It polls until the loading states are gone, with caps.
- **Read the console on each page.**
- **Fix the window at 1280×800**, so the expected values are exact: a 225px first view and ±560px steps.
- **Give every check a PASS, WARN and FAIL threshold**, including load-time budgets.

It also added two habits: rerun a failing check once before calling it flaky, and never fix during a check.

The second run showed the difference. We fixed the favicon test-first, and v2 confirmed it on production: 0 console errors on both pages. All five README measurements matched the rules to the pixel. It also returned a WARN we hadn't asked about: the home page takes **5.2 seconds** to show its first rows, because it downloads about 1,600 ranked repositories in 16 requests one after another.

A third run, in Claude Code on a laptop, matched run 2's README numbers to the pixel on a different machine. It also caught the skill hiding something. One Playwright call had failed: Claude reused an element reference after a click had re-rendered the controls. Claude recovered and every value was right, but the final report never mentioned the failure. v2.1 requires a fresh snapshot after every click and lists every errored tool call under the table. A fourth run, with v2.1, made 26 Playwright calls with none failing, and showed the rerun rule working: a first time-to-rows of 8.4 s (FAIL) was rerun once, came in at 6.1 s (WARN), and both numbers were reported.

What became easier:

- **"Is it live and working?" is now one command with a definite answer.** The table says exactly what was measured, so "it looks fine to me" is no longer the standard.
- **Checking UI rules no longer depends on someone's window.** The README rules took us several rounds of "what percentage is that?". Now they're numbers the skill checks.
- **Regressions show up as numbers.** The 5.2-second load is now a tracked value with a budget, not a vague feeling that the home page is slow.

## What MCP made possible

Without Playwright MCP, Claude could only read our code and our tests. Unit tests run in Node or Django, never in a browser, so they couldn't see a missing favicon, a slow page or a loading state. With the MCP server, Claude can open the real site, find buttons in the accessibility tree by role and name, click them, read element sizes and text, list network requests and read the console.

Two things stood out:

1. **The accessibility snapshot is the most useful tool.** Claude finds "button 'Show less'" by its accessible name, so every check doubles as a basic accessibility check, and a test can't pass by clicking an unlabelled element.
2. **Network and timing data turn a smoke test into a diagnosis.** v2 didn't just say "slow"; `browser_network_requests` showed sixteen `page=N` calls in sequence, which points straight at the fix (load page 1 first, or fetch in parallel).

There were limits. `browser_wait_for` has no timeout setting, so v2 waits with a capped `browser_evaluate` loop instead. Our cloud workspace blocks `vercel.app`, so Claude ran the browser in a Vercel Sandbox and drove the MCP server over stdio. That also meant getting Playwright's Chromium onto Ubuntu 26.04, which it doesn't officially support. On a laptop, `claude mcp add` and one approval are enough.

## What we would build next

1. **A `PostToolUse` hook on `git push`** that tells Claude to run `/check-live` once the new deploy is live. Hooks run shell commands, not slash commands, so the hook would add the instruction to Claude's context, and production would be checked after every push instead of when someone remembers.
2. **A `/check-live` baseline file.** Store each run's numbers (time to rows, README steps) in the repo and report changes between runs, not just thresholds, so a slow drift from 2 s to 5 s gets caught on the way.
3. **More pages.** Compare and the About page aren't covered yet, and a 390×844 phone pass would catch layout bugs the desktop size can't.
4. **A read-only `site-auditor` subagent** with only the Playwright tools, so checks run in a separate context from the agent that wrote the change and can't be biased by it.
5. **Fix the WARN.** Render the first page of rankings as soon as it arrives and load the rest in the background, then use `/check-live` to prove the time to rows drops under 3 seconds.
