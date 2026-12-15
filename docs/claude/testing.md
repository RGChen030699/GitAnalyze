<!-- Imported by CLAUDE.md. Edit here; keep it short: it loads into every session. -->

## Testing strategy (TDD)

- **Every acceptance criterion becomes at least one test.** Name tests after the requirement: `test_L1_accepts_git_ssh_url`.
- **Red → green → refactor, one criterion at a time:**
  1. Write the failing test. Run it and **confirm it fails for the right reason**. Commit: `test(F1): ... [red]`
  2. Write the **minimum** code to pass. Run the whole suite. Commit: `feat(F1): ... [green]`
  3. Clean up with all tests still green. Commit: `refactor(F1): ... [refactor]`
- **Never** modify a test to make it pass unless the test itself is wrong. If it is, say so explicitly first.
- **Never** write implementation code before its test exists.
- **CI never calls the live GitHub API.** Use recorded fixtures in `tests/fixtures/` and mock HTTP with `responses`.
- Unit tests for pure logic need no DB. Use `@pytest.mark.django_db` only where required.
