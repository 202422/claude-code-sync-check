## Summary

- Builds: A fixed Claude Code warning trial followed by a read-only local branch comparison and safe Bash suggestions.
- Touches: adapters/claude-code/, core/, tests/, docs/DESIGN.md and CHANGELOG.md.
- Tests: 14 requirement-driven Python tests plus manual Claude Code startup and resume trials.

## Implementation steps

- [ ] Step 1. US1.1–US1.5. Configure Python standard-library unittest discovery in tests/ with isolated temporary homes, local remotes and disposable settings. Verify runner readiness.
- [ ] Step 2. US1.1 (FR1–FR2, NFR5). Create adapters/claude-code/probe.py for an isolated synchronous SessionStart hook with startup|resume matcher, timeout 15 and fixed JSON systemMessage. Capture event and monotonic start and finish times in disposable evidence only.
- [ ] Step 3. US1.1. Write and run tests/test_sync.py checks of the probe, JSON and settings. Document isolated launch and two resumes in docs/DESIGN.md. Obtain Harold’s visibility and timing observations before live Git verification. Stop for his decision if delivery fails.
- [ ] Step 4. US1.2, US1.4, US1.5 (FR4–FR5, FR7, NFR1–NFR4). Build core/daily-sync-check.py repository access. Resolve common directory and read only the manual skip date. Bound noninteractive Git subprocesses and cleanup by a shared deadline. Select one remote and fetch only confirmed monitored refs into its tracking namespace.
- [ ] Step 5. US1.2, US1.4, US1.5. Extend and run tests/test_sync.py for worktrees, dates, remotes, ref isolation, repeat fetches, timeouts and silent failures.
- [ ] Step 6. US1.2, US1.3 (FR6, FR8–FR9). Compare all four candidate pairs in order. Return branch, remote, local-only and remote-only counts, checkout and safety status for guidance. Discard partial results on failure.
- [ ] Step 7. US1.2, US1.3. Extend and run comparison and safety tests with independent histories and linked worktrees.
- [ ] Step 8. US1.1, US1.3, US1.4, US1.5 (FR1, FR3, FR7–FR9). Implement adapters/claude-code/session_start.py with literal Bash-safe guidance, skip command, ASCII fallback and silent error handling. Never execute suggestions.
- [ ] Step 9. US1.1–US1.5. Extend and run adapter and integration tests. After successful fixed delivery, run live stale, clean, slow and inaccessible trials. Record silence where expected, absence of automatic action and added wait separately from typing.
- [ ] Step 10. US1.1–US1.5. Update docs/DESIGN.md and CHANGELOG.md with evidence, limitations and unverified environments. Map all requirements to implementation and tests.

- [x] Step 11. US1.2. Address R-01 by preventing unrelated downloads when no monitored remote heads exist. Verify two silent fetches leave a unique unrelated commit absent.
- [x] Step 12. US1.1. Address R-02 by linking the fixed trial record and deferring only its missing raw timestamps.

## Testing Contract

```json
{
  "version": 1,
  "methodology": "test-after",
  "source": "org",
  "ordering": "implement each applicable testable layer, then write and run that layer's tests.",
  "scope": "poc",
  "test_strategy": "minimal",
  "project_type": "greenfield",
  "applicable_notes": [
    {
      "layer": "org",
      "text": "We treat tests as a first-class deliverable in every Bolt. The specific\nmethodology (TDD, BDD, ATDD, or classic test-after) is affirmed at\npractices-discovery and recorded in `team.md` under this heading with explicit\n`Methodology` and `Ordering` fields; Code Generation resolves those fields\nindependently from coverage, tooling, and scope notes.\n\nWhen no posture has been affirmed, our default per scope is:\n- **Methodology**: test-after\n- **Ordering**: implement each applicable testable layer, then write and run\n  that layer's tests.\n- `mvp`, `enterprise`, `feature`, `infra` add an 80% line-coverage\n  floor and CI execution before merge.\n- `bugfix`, `security-patch` add a targeted regression for the specific\n  bug/vulnerability and require the existing suite to remain green.\n- `express` uses the Minimal strategy: requirement-driven unit tests (one per\n  requirement, with a happy-path floor per component); existing tests remain\n  green.\n- `poc`, `refactor`, `workshop`, `classic` add no extra new-test floor and require the\n  existing suite to remain green.\n\nThe active `Test Strategy` still applies in every scope and determines test\nvolume/types. Scope floors are additive; they never reduce or replace the\nselected strategy.\n\nBuild and Test verifies defined coverage floors and affirmed quality targets;\nthey may not be weakened to make a step pass.\n\nAffirm a stricter posture in `team.md` if the team commits to one."
    }
  ],
  "obligations": {
    "strategy": "minimal",
    "strategy_volume": [
      "One verifiable test per requirement at the narrowest effective level.",
      "At least one happy-path unit test per component.",
      "Unit tests are the default; a bugfix/security scope floor may require an integration or E2E regression when that is the narrowest level that reproduces the defect."
    ],
    "scope_floor": [
      "Keep the existing test suite green.",
      "This scope adds no extra new-test floor beyond the selected test strategy."
    ],
    "combination_rule": "Apply every selected-strategy obligation and every scope-floor obligation; neither replaces the other, and a targeted scope regression may add the narrowest necessary test type beyond the strategy default."
  },
  "plan_profile": {
    "methodology": "test-after",
    "runner_step": "Bootstrap the minimal test runner/configuration and record the exact unit-scoped command.",
    "runner_ready_before_first_test": true,
    "testable_layers": [
      "Data model / database behavior",
      "Repository / data access",
      "Business logic",
      "API / endpoint",
      "Frontend behavior"
    ],
    "steps": [
      "Project structure and production configuration skeleton.",
      "Bootstrap the minimal test runner/configuration and record the exact unit-scoped command.",
      "Data model / database behavior - implement.",
      "Data model / database behavior - write and run its tests after implementation.",
      "Repository / data access - implement.",
      "Repository / data access - write and run its tests after implementation.",
      "Business logic - implement.",
      "Business logic - write and run its tests after implementation.",
      "API / endpoint - implement.",
      "API / endpoint - write and run its tests after implementation.",
      "Frontend behavior - implement.",
      "Frontend behavior - write and run its tests after implementation.",
      "Environment/build configuration.",
      "Documentation and traceability."
    ]
  },
  "input_sha256": "sha256:97bdefa0b0dfb6681c9f98e73e805644f4626c8f85c567117b7e777775aad8b5",
  "contract_sha256": "sha256:5b658c44eb383d5747fa81753fb83939c48af9b94d9994160fbfa50ef3dd5240"
}
```
