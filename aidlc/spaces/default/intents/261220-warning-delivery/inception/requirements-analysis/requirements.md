# Claude Code warning delivery

## Intent Analysis

Harold wants to see when a local shared branch lacks remote commits, even while working on a feature branch. He decides whether to act. The experiment tests whether the warning reliably reaches him and how long he waits. See [intent statement](../../ideation/intent-capture/intent-statement.md), the confirmed requirements summary and the [implementation brief](../../../../../../../claude-code-sync-check-agent-brief.md) sections 3–6.

## Functional Requirements

### Delivery

- **FR1** Register a synchronous SessionStart command for startup and resume in isolated Claude Code settings. Return one JSON object with a visible systemMessage on warnings. Any model context must be factual and convey that updates require explicit approval.
- **FR2** Start with a fixed warning. Harold must see identical text on startup and two successive resumes. Record each outcome. If delivery fails, document the failure and ask Harold about the trade-off before proceeding to live Git verification.
- **FR3** Repeat with disposable Git histories, including a stale shared branch while on a feature branch, a clean check and slow or inaccessible remotes. Confirm repeated warnings, silence on clean checks and failures, and no automatic action by Claude.

### Eligibility and comparison

- **FR4** Resolve the absolute common Git directory from the session directory, including nested paths and linked worktrees. Read claude-daily-sync-check there. Missing or past local YYYY-MM-DD means due. Today means stop before network access. Treat unreadable, malformed or unexpected future dates as errors.
- **FR5** Prefer origin, otherwise the first remote Git lists. Quietly skip non-repositories and repositories without remotes. Fetch only from that remote and consider only branches confirmed present during this check. Ignore stale tracking refs for deleted remote branches.
- **FR6** Compare develop, dev, main and master in that order wherever local and same-named remote branches both exist. Count local-only and remote-only commits using fully qualified refs. Equal and ahead-only pairs stay quiet. Warn on every pair with remote-only commits. Discard all partial results on failure.
- **FR7** Fetch again on every eligible startup or resume, including on the same day after a clean check. For equal, ahead-only and zero-pair histories, verify two consecutive silent sessions each fetch. After a clean check, verify a new remote commit triggers a warning on the next same-day session. The hook never creates or updates the skip file. Show a Bash-safe command in warnings for the user to write today’s local date. Verify repeated warnings, rechecking after an external update, manual skip across worktrees and next-day rollover.

### User control

- **FR8** Combine affected branches in one line with correctly pluralized counts and separate guidance. For divergence show both counts. For divergence, uncertain ancestry, dirty or busy checkouts and branches checked out elsewhere, direct the user to inspect the relevant worktree or history and omit the update command.
- **FR9** Only for a verified fast-forward, suggest an explicit fast-forward-only pull for a clean current checkout or a non-forced fetch into a branch checked out nowhere. Quote actual Bash arguments safely. Never chain or execute suggestions.

## Non-Functional Requirements

- **NFR1** Set the outer timeout to 15 seconds. Enforce a shorter shared deadline including subprocess cleanup. Cap fetch at five seconds and other Git calls at three seconds each or the remaining budget, whichever is shorter.
- **NFR2** On any runtime error or timeout, exit zero with empty stdout and stderr, leave the date unchanged and allow retry. Test missing Git, denied credentials, malformed output, partial comparison failure and timeout. Use an ASCII fallback for limited consoles.
- **NFR3** Use argument arrays, closed input, noninteractive credentials and SSH batch mode. Restrict fetch destinations to the selected remote’s tracking refs. Disable tag fetching, pruning and submodule recursion. Skip unsafe configurations. Test custom refspecs and verify unchanged local tips, index and working files.
- **NFR4** Limit comparison to four branch names regardless of repository size. No telemetry. Keep credentials, URLs, repository contents and raw diagnostics out of output, logs and state.
- **NFR5** Record Claude Code version, OS, shell, event, visibility and hook start and finish times for each trial. Report hook duration separately from any wait caused by the hook after the user submits the first prompt. Exclude typing time. If the hook already finished at submission, record zero added wait. If dispatch timing is unavailable, mark it unmeasured. Separate automated results from Harold’s observations. Only Harold can confirm delivery and acceptable delay.

## Constraints

Use a standard-library Python 3 core with a thin Claude Code adapter. Check current official hook documentation before implementation. Use disposable homes, settings, repositories and remotes. Never execute a suggested update in tests. Harold verifies on Linux or WSL with Bash [Q1].

## Assumptions

A future date is treated as invalid because the manual skip command only writes today’s date. A fixed message isolates delivery from Git latency.

## Out of Scope

Automatic updates, feature branch comparisons, conflict prediction, file overlap analysis, packaging, real global installation, other agents and release publication.

## Open Questions

Will Harold see all three warnings and accept the measured delay? Keep the background delivery decision open until he reviews the evidence.
