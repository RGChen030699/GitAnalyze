# HW5 retrospective

## (a) How the custom skills changed my workflow

Before these skills, checking a feature against its spec meant asking Claude in a new way each time, and the answer had a different shape each time. Now I type `/check-spec F2` or `/check-api` and get one table with fixed columns, the commands that were run, and counts I can check.

Two runs showed me why fixed rules matter. `/check-spec` v1 reported "30 PASS, 6 WARN, 3 FAIL" on F2, but its own tables held 29 PASS. Nothing in v1 told it to recount, so v2 computes the counts from the table rows after writing it. After the v2 run, a recount of the table with a script matched the reported numbers exactly. The second case was AC7: the API returns the tag fallback correctly, but `frontend/data.js:224` keeps only `kind === 'release'`, so the page says "No releases." and the tag disappears. v1 found the bug, but it had no rule for "the backend is right and the page is wrong", so it marked V2, the same defect, as PASS. v2 splits each row into Tested and Shown, so AC7 became Tested WARN, Shown FAIL by rule, and V2 now points to AC7 instead of hiding it.

`/check-api` taught me something about the project's own setup. v1 sent 0 requests in two runs. Four `curl` calls were refused in 12 to 26 ms, with no prompt, because `.claude/settings.json` denies `Bash(curl:*)`, and a deny rule beats every allow. I redesigned the skill instead of the settings: in v2 I run a fixed `probe.sh` with `!`, and Claude only judges the output I paste back. That version worked on the first try, locally and on production. The production run found a limit in my own probe: it prints only the first 400 bytes of each body, and real rankings bodies put `results` past that point, so 10 rows had to be UNVERIFIED.

What I liked most was how visible the iteration was. Every version left a log, so I could point to the exact line where it went wrong: v1 of `/check-spec` said "30 PASS" when its own table had 29, and `/check-api` v1 sent zero requests because it ran into our own deny rule. None of these mistakes were wasted. Each one became a row in a CHANGELOG with its evidence, and the next version was built from it. The mistakes turned into experience that is written down, not just remembered.

## (b) What the GitHub MCP made possible

Before the MCP, a finding lived in the chat and was gone after `/clear`. With it, a verified FAIL becomes a tracked issue my teammate can see, with the requirement ID in the title and the spec quote and `file:line` in the body. Before each draft, the skill searched the repo's existing issues. In the F4 run, four `search_issues` calls returned no matches, so no duplicates were filed.

The explicit-yes rule held twice. When draft 1 was shown with "Create this issue? (yes / no)", I asked to save the log first, and no issue was created. Later I committed the log again before answering draft 2, and again nothing was created until I said yes. In the end there were exactly two `issue_write` calls: issues #3 and #4.

The biggest surprise was `allowed-tools`. I assumed it was a whitelist that limits what a skill can do. It is the opposite: it pre-approves the tools listed, and anything else still asks. So I kept `mcp__github__issue_write` out of it on purpose, and Claude Code still asks me before every issue.

## (c) Decisions I made myself

Some decisions were mine, not Claude's. I didn't loosen the team's `curl` deny rule, even though that would have been the quickest fix; I changed the skill so that I run the probe and Claude judges it. I filed only two issues, and I said no to a third draft because a missing test isn't something a user can see. I also added a note to issue #3 that commit `02f51a0` changed the scripts rule on purpose, so my teammate wouldn't read it as a plain bug.

## (d) What I'd build next

The v3 candidates are already written down in the two CHANGELOGs and logs:

- **`/check-spec`:** keep pointer rows (`SEE F2.x`) and data-only rows (`API`) out of the PASS counts, so PASS means a check that could have failed. Don't offer issues for Tested-only FAILs when Shown passes; list them as coverage gaps.
- **`/check-api`:** group FAILs by cause, since locally one missing token showed up as three FAILs. Mark a check UNVERIFIED when it was never reached, for example the unknown-repo wording behind a 500. Replace the 400-byte body with one `jq` summary line per rankings request, such as `has results: true, results length: 25`. Add `--file-issues`, using the same duplicate search and yes-per-draft flow as `/check-spec`.

Two more ideas fit these skills:

- **A hook.** A `PreToolUse` hook on `mcp__github__issue_write` that refuses the call unless the title starts with a requirement ID (like `F4.`) and the body has a `file:line`. Today the permission prompt is the only stop, and it relies on me reading the draft carefully.
- **A subagent.** A read-only recount subagent that gets only the finished table and returns the verdict counts. It hasn't seen the run, so it can't repeat the "30 PASS" mistake, and it could also flag rows whose note mentions a defect while the verdict says PASS.
