# Claude Code shared branch warnings

## Summary

Harold confirmed visible warnings on startup and two resumes, silence for clean and failed checks, and acceptable responsiveness in the slow trial. Keep synchronous delivery. No global installation was made.

## Files created or modified

- core/daily-sync-check.py checks four shared branches against fresh remote tracking refs and reads the common skip date.
- adapters/claude-code/session_start.py returns a warning and Bash suggestions without executing them.
- adapters/claude-code/probe.py and live_trial.py isolate interactive verification.
- tests/test_sync.py covers the core and launchers. docs/DESIGN.md records measurements and CHANGELOG.md summarizes behavior.

## Key implementation decisions

The hook runs synchronously with a 15-second outer limit. Git failures suppress partial results. Only a manual date suppresses same-day checks. The model receives an approval reminder while the user sees branch details.

## Test coverage

All 19 unittest cases passed, including test_fr7_no_monitored_heads_never_downloads_default_tip. Both the six-case smoke trial and focused follow-up ran. No written tests remain unexecuted.

| Requirements | Implementation | Tests in tests/test_sync.py |
| --- | --- | --- |
| FR1, FR2, NFR5 | probe.py, session_start.py | test_fr1_sync_settings, test_fr2_identical_warnings, test_nfr5_probe_timing |
| FR3 | live_trial.py | test_fr3_live_events, test_follow_up_only_runs_stale_and_slow |
| FR4, FR5 | daily-sync-check.py | test_fr4_shared_state, test_fr5_remote_selection |
| FR6, FR7 | daily-sync-check.py | test_fr6_mixed, test_fr7_repeat_refresh, test_fr7_recheck |
| FR8, FR9 | daily-sync-check.py, session_start.py | test_fr8_checkout_safety, test_fr9_bash_ascii |
| NFR1, NFR2 | daily-sync-check.py, session_start.py | test_nfr1_deadlines, test_nfr2_quiet_errors, test_nfr2_state_errors |
| NFR3, NFR4 | daily-sync-check.py | test_nfr3_isolation, test_nfr4_no_feature_or_remote_only |

## Revision after review

R-01 removes the fallback fetch of HEAD. When the remote has no monitored branches, a dry run with all heads excluded keeps the retry behavior without selecting an unrelated branch. The six smoke cases still passed.

R-02 tracks AC1.1.3 as deferred for the missing original fixed-warning timestamps. See the [trial evidence](../../../../../../../docs/DESIGN.md#fixed-warning-trial). The follow-up confirms user acceptance but cannot supply the original timestamps.

## Deviations and limitations

The initial fixed probe supplied durations only. Its original start and finish timestamps are unavailable. The live trial includes both timestamps. A two-session follow-up verified approval context and acceptance after the initial observation-only run. Added wait after submission remains unmeasured. Native Windows is unverified.
