# Build and Test Summary

## Readiness

Compiled 5 files. All 19 tests passed with zero failures or skips. Six smoke cases passed. No percentage floor applies. Build and test succeeded on Linux with Python 3.12.3 and Git 2.43.0. Deployment is outside this proof of concept.

## Timing evidence and final coverage

PASS. All 14 requirements and 15 acceptance criteria are covered. AC1.1.3 now points to the probe. See [repeat measurements](../../../../../../../docs/DESIGN.md#repeat-timing-evidence-for-ac113). Harold confirmed all three warnings. Finish minus start gives 0.278198, 0.114000 and 0.109039 ms. The repeat environment is assumed unchanged. Added prompt wait remains unmeasured. The original run still lacks raw timestamps.

## Target Verification Matrix

| Target ID | Source | Expected | Actual | Evidence | Owning Stage | Verdict |
|---|---|---|---|---|---|---|
| TC1 | ../code-generation/code-generation-plan.md § Testing Contract | All existing tests green | 19 passed of 19 | test-results.md § Suite | build-and-test | Met |
| TC2 | ../code-generation/unit-test-instructions.md § Expected coverage targets | At least one test per FR1–9 and NFR1–5 and component happy paths | 14 of 14 have passing tests including probe, core, adapter and launcher | test-results.md § Suite and ../code-generation/code-summary.md | build-and-test | Met |
| TC3 | ../code-generation/code-generation-plan.md § Testing Contract | CI before merge if planned | the plan runs no CI Pipeline | ../../aidlc-state.md | ci-pipeline | N/A |
