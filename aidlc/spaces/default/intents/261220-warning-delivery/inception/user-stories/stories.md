# Shared branch warnings

These five Must Have stories cover the [approved requirements](../requirements-analysis/requirements.md) for [Harold](personas.md). Use disposable homes, settings and Git repositories. Never run a suggested command in a test. Build histories independently.

## US1.1 — See the warning on startup and resume

As a developer, I want a visible warning each time I return to Claude Code, so that I can act even if I missed the first reminder.

**Must Have** · FR1, FR2, FR3, NFR5 · No prerequisite.

- **AC1.1.1** In isolated Claude Code settings, a synchronous SessionStart command for startup and resume returns a single JSON object with the fixed warning in systemMessage. Harold sees identical text at startup and on two successive resumes. Any model context is factual and requires explicit approval for updates. Claude takes no action.
- **AC1.1.2** If any warning is missing, document the failure and ask Harold how to proceed before live Git trials. After fixed delivery succeeds, repeat all three events on a feature branch with a stale shared branch. Expect three visible warnings and no updates.
- **AC1.1.3** Record version, OS, shell, event, visibility and hook start and finish for each trial. Report duration separately from added wait after submission, excluding typing. Record zero wait if already finished and mark unavailable timing unmeasured. Separate automated evidence from Harold’s confirmation of visibility and acceptable delay.

## US1.2 — Catch a push after a clean check

As a developer, I want fresh comparisons every session, so that I learn about commits pushed since my last check.

**Must Have** · FR3, FR5, FR6, FR7, NFR3, NFR4 · Test independently with local remotes. Live delivery follows US1.1.

- **AC1.2.1** Contact only origin or, if absent, Git’s first listed remote. Without a repository or remote, exit silently. Compare only develop, dev, main and master in that order, regardless of checkout or repository size.
- **AC1.2.2** Use fully qualified refs to count commits unique to each side. Require both local and same-named remote branches confirmed by this fetch. Ignore absent branches and stale tracking refs after remote deletion. Never create local branches.
- **AC1.2.3** For equal, ahead-only and zero-pair histories, two same-day sessions each fetch and stay silent. After a clean check, a new remote-only commit triggers the next same-day warning. Ignoring it repeats the warning. An independent update that brings all branches current restores silence.
- **AC1.2.4** With custom refspecs, only selected remote tracking refs may change among branch and tag refs. Disable pruning, tag fetching and submodule recursion. Skip unsafe configurations. Verify unchanged local tips, index and working files.

## US1.3 — Choose a safe response

As a developer, I want guidance for each affected branch, so that I can decide whether to update or inspect it.

**Must Have** · FR6, FR8, FR9, NFR2, NFR4 · Use comparison examples from US1.2 or fixed inputs.

- **AC1.3.1** Combine affected branches in monitored order on one line, with singular or plural counts and guidance tied to each branch. Show both counts for divergence. Omit equal and ahead-only branches. Use ASCII when needed.
- **AC1.3.2** For verified fast-forwards only, suggest an explicit fast-forward-only pull naming the remote and branch for a clean current checkout, or a non-forced fetch into a branch checked out nowhere. Quote Bash arguments safely, including spaces and apostrophes. Never chain or execute suggestions.
- **AC1.3.3** For divergence, uncertain ancestry, a dirty checkout or an operation in progress, explain the condition and suggest inspection without an update command. For a branch checked out elsewhere, direct Harold to that worktree. Exclude private repository data and raw diagnostics.

## US1.4 — Skip today across worktrees

As a developer, I want one manual skip to cover all worktrees, so that I can defer reminders until tomorrow.

**Must Have** · FR4, FR7 · Use a warning fixture from US1.3 and an independent date fixture.

- **AC1.4.1** From nested paths and linked worktrees, each warning includes a Bash-safe manual command to write the local YYYY-MM-DD date to claude-daily-sync-check in the absolute common Git directory. Verify quoting with spaces and apostrophes. The hook never creates or edits this file.
- **AC1.4.2** With today’s date present, startup and resume are silent across worktrees with no remote contact. With a missing file or past date, including after local midnight, checks resume.

## US1.5 — Keep working through failures

As a developer, I want failed checks to end quietly and promptly, so that I can continue working and retry next session.

**Must Have** · FR3, FR4, NFR1, NFR2, NFR3, NFR4 · Test with simulated failures independently of live delivery.

- **AC1.5.1** Under a 15-second outer timeout, enforce a shorter overall deadline including subprocess cleanup. Limit fetch to five seconds and other Git calls to three seconds each, always capped by remaining time. Verify slow and inaccessible remotes let the session proceed.
- **AC1.5.2** For missing Git, denied credentials, timeouts, malformed Git output, partial comparison failure and unreadable, malformed or future skip dates, exit zero with empty stdout and stderr. Discard partial warnings, preserve state and retry next eligible session.
- **AC1.5.3** Invoke Git with argument arrays, closed input, disabled credential prompts and SSH batch mode. Verify no prompts or telemetry and no credentials, URLs, repository contents or raw diagnostics in logs, state or messages.

## INVEST assessment

Each story delivers one observable outcome that can be tested independently with fixed inputs or disposable repositories. The dependencies above sequence live verification. Bounded scenarios keep each story small and estimable. Wording and implementation remain negotiable within the safety and delivery criteria.
