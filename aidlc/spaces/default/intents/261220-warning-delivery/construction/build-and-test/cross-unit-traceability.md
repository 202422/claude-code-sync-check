# Cross-unit traceability

## Verdict

PASS. No uncovered IDs. The repeat probe supplied the missing timestamps for AC1.1.3. See docs/DESIGN.md for measured values and limitations.

## Coverage by ID

All rows belong to code-generation. Requirement rows link through acceptance criteria to the files listed below. Source is `aidlc engine sensor-traceability --stage build-and-test`.

| ID | Result | Criteria or implementation |
|---|---|---|
| FR1 | Covered | AC1.1.1, AC1.1.2, AC1.1.3 |
| FR2 | Covered | AC1.1.1, AC1.1.2, AC1.1.3 |
| FR3 | Covered | AC1.1.1, AC1.1.2, AC1.1.3, AC1.2.1, AC1.2.2, AC1.2.3, AC1.2.4, AC1.5.1, AC1.5.2, AC1.5.3 |
| FR4 | Covered | AC1.4.1, AC1.4.2, AC1.5.1, AC1.5.2, AC1.5.3 |
| FR5 | Covered | AC1.2.1, AC1.2.2, AC1.2.3, AC1.2.4 |
| FR6 | Covered | AC1.2.1, AC1.2.2, AC1.2.3, AC1.2.4, AC1.3.1, AC1.3.2, AC1.3.3 |
| FR7 | Covered | AC1.2.1, AC1.2.2, AC1.2.3, AC1.2.4, AC1.4.1, AC1.4.2 |
| FR8 | Covered | AC1.3.1, AC1.3.2, AC1.3.3 |
| FR9 | Covered | AC1.3.1, AC1.3.2, AC1.3.3 |
| NFR1 | Covered | AC1.5.1, AC1.5.2, AC1.5.3 |
| NFR2 | Covered | AC1.3.1, AC1.3.2, AC1.3.3, AC1.5.1, AC1.5.2, AC1.5.3 |
| NFR3 | Covered | AC1.2.1, AC1.2.2, AC1.2.3, AC1.2.4, AC1.5.1, AC1.5.2, AC1.5.3 |
| NFR4 | Covered | AC1.2.1, AC1.2.2, AC1.2.3, AC1.2.4, AC1.3.1, AC1.3.2, AC1.3.3 |
| NFR5 | Covered | AC1.1.1, AC1.1.2, AC1.1.3 |
| AC1.1.1 | Covered | code-generation: adapters/claude-code/probe.py |
| AC1.1.2 | Covered | code-generation: adapters/claude-code/live_trial.py |
| AC1.1.3 | Covered | code-generation: adapters/claude-code/probe.py |
| AC1.2.1 | Covered | code-generation: core/daily-sync-check.py |
| AC1.2.2 | Covered | code-generation: core/daily-sync-check.py |
| AC1.2.3 | Covered | code-generation: core/daily-sync-check.py |
| AC1.2.4 | Covered | code-generation: core/daily-sync-check.py |
| AC1.3.1 | Covered | code-generation: adapters/claude-code/session_start.py |
| AC1.3.2 | Covered | code-generation: adapters/claude-code/session_start.py |
| AC1.3.3 | Covered | code-generation: adapters/claude-code/session_start.py |
| AC1.4.1 | Covered | code-generation: core/daily-sync-check.py |
| AC1.4.2 | Covered | code-generation: core/daily-sync-check.py |
| AC1.5.1 | Covered | code-generation: core/daily-sync-check.py |
| AC1.5.2 | Covered | code-generation: core/daily-sync-check.py |
| AC1.5.3 | Covered | code-generation: core/daily-sync-check.py |
