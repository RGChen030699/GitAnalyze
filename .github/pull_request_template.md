## What

<!-- One or two sentences. Link the issue ("Closes #N") and the requirement IDs (e.g. F1 L1). -->

## Why

## How it was tested

<!-- Red first? Which tests (named after requirement IDs)? Checked in a browser or on the live site? -->

- [ ] Meets the [Definition of Done](../docs/security/definition-of-done.md), including the security items

## AI disclosure

- **AI-generated:** <!-- e.g. ~90% -->
- **Tool:** <!-- e.g. Claude Code (Claude Opus 5.5) -->
- **Human review:** <!-- who reviewed what: read the diff, ran the tests, checked the live site -->

## Reviewer checklist (C.L.E.A.R.)

Reviewer: answer each in your review comment. The AI review (`ai-review.yml`) posts the same headings.

- [ ] **C: Context.** Is it clear what this is for and which requirement it serves?
- [ ] **L: Logic.** Is it correct, including edge cases, errors and "N/A, never 0"?
- [ ] **E: Evidence.** Does each touched acceptance criterion have a test named after its ID?
- [ ] **A: Architecture.** Does it fit CLAUDE.md (one GitHub client, provenance, cache-first, rules on the backend)?
- [ ] **R: Risk.** Any security, secret, dependency, migration or deploy risk?
