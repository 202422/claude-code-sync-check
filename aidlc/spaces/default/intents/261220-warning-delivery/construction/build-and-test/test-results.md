# Test results

Compiled 5 files. All 19 tests passed with zero failures or skips. Six smoke cases passed. No percentage floor applies. Build and test succeeded on Linux with Python 3.12.3 and Git 2.43.0. Deployment is outside this proof of concept.

## Timing evidence and final coverage

PASS. All 14 requirements and 15 acceptance criteria are covered. AC1.1.3 now points to the probe. See [repeat measurements](../../../../../../../docs/DESIGN.md#repeat-timing-evidence-for-ac113). Harold confirmed all three warnings. Finish minus start gives 0.278198, 0.114000 and 0.109039 ms. The repeat environment is assumed unchanged. Added prompt wait remains unmeasured. The original run still lacks raw timestamps.

## Build

Exit 0

```text
python3 -B -c "from pathlib import Path; files = [*Path('core').glob('*.py'), *Path('adapters/claude-code').glob('*.py'), Path('tests/test_sync.py')]; [compile(p.read_bytes(), str(p), 'exec') for p in files]; print('Compiled', len(files), 'files')"
Compiled 5 files
```

## Suite

Exit 0

```text
python3 -B -m unittest discover -s tests -p 'test_sync.py' -v
test_fr3_live_events (test_sync.AdapterTests.test_fr3_live_events) ... ok
test_fr9_bash_ascii (test_sync.AdapterTests.test_fr9_bash_ascii) ... ok
test_nfr2_quiet_errors (test_sync.AdapterTests.test_nfr2_quiet_errors) ... ok
test_nfr5_probe_timing (test_sync.AdapterTests.test_nfr5_probe_timing) ... ok
test_fr6_mixed (test_sync.ComparisonTests.test_fr6_mixed) ... ok
test_fr7_no_monitored_heads_never_downloads_default_tip (test_sync.ComparisonTests.test_fr7_no_monitored_heads_never_downloads_default_tip) ... ok
test_fr7_recheck (test_sync.ComparisonTests.test_fr7_recheck) ... ok
test_fr8_checkout_safety (test_sync.ComparisonTests.test_fr8_checkout_safety) ... ok
test_nfr2_state_errors (test_sync.ComparisonTests.test_nfr2_state_errors) ... ok
test_nfr4_no_feature_or_remote_only (test_sync.ComparisonTests.test_nfr4_no_feature_or_remote_only) ... ok
test_follow_up_only_runs_stale_and_slow (test_sync.LiveTrialTests.test_follow_up_only_runs_stale_and_slow) ... ok
test_fr1_sync_settings (test_sync.ProbeTests.test_fr1_sync_settings) ... ok
test_fr2_identical_warnings (test_sync.ProbeTests.test_fr2_identical_warnings) ... ok
test_invalid_input_is_quiet (test_sync.ProbeTests.test_invalid_input_is_quiet) ... ok
test_fr4_shared_state (test_sync.RefreshTests.test_fr4_shared_state) ... ok
test_fr5_remote_selection (test_sync.RefreshTests.test_fr5_remote_selection) ... ok
test_fr7_repeat_refresh (test_sync.RefreshTests.test_fr7_repeat_refresh) ... ok
test_nfr1_deadlines (test_sync.RefreshTests.test_nfr1_deadlines) ... ok
test_nfr3_isolation (test_sync.RefreshTests.test_nfr3_isolation) ... ok

----------------------------------------------------------------------
Ran 19 tests in 12.695s

OK
```

## Smoke

Exit 0

```text
python3 -B adapters/claude-code/live_trial.py --smoke
1 startup stale
Monotonic ns 2937254370308 to 2937380978912, 126.609 ms, warning emitted True
2 resume stale
Monotonic ns 2937441991150 to 2937564526517, 122.535 ms, warning emitted True
3 resume stale
Monotonic ns 2937627217918 to 2937766785966, 139.568 ms, warning emitted True
4 resume clean
Monotonic ns 2937833394261 to 2937939536300, 106.142 ms, warning emitted False
5 resume slow
Monotonic ns 2938007301734 to 2943102258089, 5094.956 ms, warning emitted False
6 resume inaccessible
Monotonic ns 2943196266412 to 2943279898933, 83.633 ms, warning emitted False
```

## Target Verification Matrix

| Target ID | Source | Expected | Actual | Evidence | Owning Stage | Verdict |
|---|---|---|---|---|---|---|
| TC1 | ../code-generation/code-generation-plan.md § Testing Contract | All existing tests green | 19 passed of 19 | test-results.md § Suite | build-and-test | Met |
| TC2 | ../code-generation/unit-test-instructions.md § Expected coverage targets | At least one test per FR1–9 and NFR1–5 and component happy paths | 14 of 14 have passing tests including probe, core, adapter and launcher | test-results.md § Suite and ../code-generation/code-summary.md | build-and-test | Met |
| TC3 | ../code-generation/code-generation-plan.md § Testing Contract | CI before merge if planned | the plan runs no CI Pipeline | ../../aidlc-state.md | ci-pipeline | N/A |
