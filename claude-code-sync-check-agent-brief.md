# Claude Code branch sync check

**Implementation brief for v0.1.0** · Owner Harold · Working repository name `claude-code-sync-check`

> Warn me when a local shared branch is missing remote commits, even while I’m working on a feature branch. Show me how to update it safely. Leave the decision to me.

## 1. Why build it

A merge request was blocked after changes landed on `develop` in files Harold was editing. An earlier warning that his local `develop` was stale could have prompted him to refresh it before starting work.

The hook answers one question. **Which local shared branches are missing commits from their remote counterparts?** If local `develop` is current but a feature branch was cut last week, the hook can be silent while that feature branch still has conflicts. Updating `develop` alone does not update an existing feature branch.

The goal is a small public project that developers can inspect, install and remove with confidence. Prioritize reliable warnings, clear limits, tests and honest documentation. A community listing is optional and has no bearing on release readiness.

## 2. First release

Deliver one Python 3 core using only the standard library and one Claude Code adapter. The first milestone is a visible, repeatable warning on a real Claude Code installation. Verify delivery before investing in packaging or other agents.

**Example experience.** Harold opens Claude Code on `feature/login`. Local `develop` is four commits behind, has no unique commits and is not checked out in any worktree. For this example the repository’s common Git directory is `/work/app/.git` and the shell is POSIX-compatible.

```text
Sync check — develop is 4 commits behind origin/develop. Suggested update: `git fetch origin develop:develop` (skip today: `date +%F > '/work/app/.git/claude-daily-sync-check'`)
```

This is illustrative output. The hook displays both actions and executes neither. If Harold ignores it, the next eligible session checks again. After he updates the branch, clean checks stay silent and every eligible startup or resume checks again. If he skips, the hook stays quiet in every worktree until tomorrow.

Automatic synchronization, feature-branch comparisons, file overlap analysis, conflict prediction and a separate Claude Skill are outside v0.1.0.

## 3. Decisions reserved to Harold

Keep these decisions in effect unless Harold explicitly approves a change. The implementation proposals in section 4 do not change this table.

| Topic | Decision |
| --- | --- |
| Architecture | One agent-neutral core and a thin adapter per agent. The core has no agent dependencies. |
| Agent support | Claude Code is the reference integration. Codex CLI, Gemini CLI and Cursor are future candidates. Verify each against current official documentation and a real installation. |
| Scope | Register globally in the agent’s user settings. For Claude Code, use `~/.claude/settings.json`. The hook applies across repositories. |
| Branches | Compare local `develop`, `dev`, `main` and `master` with the same names on the chosen remote, only where both exist. The checked-out branch does not determine this list. |
| Check frequency | Fetch on every eligible startup and resume, even after a clean check earlier that day. Only a manual skip suppresses checks until tomorrow. |
| While behind | Warn on every eligible startup or resume until the branches are current or the user skips. No warning limit. |
| Skip today | Writing today’s local date to the shared state file silences checks until tomorrow. |
| Remote | Prefer `origin`, otherwise use the first remote returned by Git. Skip quietly if none exists. |
| Failure | On error or timeout, produce no output, exit successfully and allow the session to proceed. |
| Name | Use `claude-code-sync-check` while Claude Code is the main target. Revisit when a second adapter ships. |

## 4. Resolve warning delivery first

The original design assumes that a background hook can show the same warning to the user on every resume and that Claude Code enforces its 15-second timeout. The [Claude Code hooks reference](https://code.claude.com/docs/en/hooks#run-hooks-in-the-background) documents different behavior.

| Mode | What the user can expect |
| --- | --- |
| Synchronous | The user can type while the hook runs. Claude Code waits for it to finish before sending the first prompt. A JSON `systemMessage` can display a warning. |
| Asynchronous | Claude Code can proceed immediately. The result reaches Claude on a later turn. Neither message field is shown directly to the user, identical output can be suppressed on resume, and the background process must enforce its own timeout. |

**Proposed for Harold’s approval.** Test a synchronous `SessionStart` command first. This prioritizes a visible warning at the cost of a possible delay before the first prompt is sent. Keep the original background preference open until Harold has seen the timing and delivery results. Do not silently weaken the repeat-warning requirement.

### Verification on a real installation

1. In an isolated test setup, register a command hook with matcher `startup|resume`. Start with a fixed warning so network timing cannot mask a delivery problem.
2. Return one JSON object. Put the user-facing line in `systemMessage`. If Claude needs the result, use `hookSpecificOutput.hookEventName` set to `SessionStart` and `hookSpecificOutput.additionalContext` for a short factual summary. Plain stdout alone supplies model context.
3. Start a session and resume it twice with identical input. Confirm Harold sees the warning each time. Check that Claude receives the intended context and waits for explicit approval before any update. A suggestion is never authorization.
4. Repeat with the actual Git check, including a slow or inaccessible remote. Record the Claude Code version, OS, shell, warning visibility and observed delay. Confirm a clean result and a failure both produce silence.
5. If the experiment fails, document what happened and ask Harold to choose the trade-off before treating the adapter as verified.

Use a 15-second hook timeout as an outer limit for synchronous execution. Enforce a shorter overall deadline inside the program, including subprocess cleanup. A sequence of individual Git timeouts must fit within that budget.

## 5. Git behavior and safety

### 5.1 Find the repository and check the date

Resolve the repository from the session working directory. Use Git to locate the absolute common Git directory, including from nested directories and linked worktrees. A worktree’s `.git` can be a file.

Read `<git-common-dir>/claude-daily-sync-check`. The filename stays stable so worktrees and future adapters share one date. Use local `YYYY-MM-DD`. A missing file means the check is due. Handle unreadable or malformed state as a runtime error. Today’s date means exit before contacting the remote. A previous date means check again.

### 5.2 Fetch without user interaction

- Skip non-repositories and repositories without remotes quietly. Contact only the selected remote. A global hook can cause network activity whenever someone opens an eligible repository. Explain this during installation.
- Limit the fetch to five seconds and other Git calls to three seconds each, subject to the overall deadline. Disable terminal and graphical credential prompts, use SSH batch mode and close subprocess input. Test missing credentials and unreachable hosts.
- Constrain fetch destinations to the selected remote’s tracking refs. Inspect the effect of custom refspecs, tags, pruning and submodule recursion. A plain `git fetch --quiet <remote>` follows repository configuration and cannot guarantee that scope on its own. Skip safely if the destination cannot be constrained.
- Compare only remote branches confirmed by this check. A deleted remote branch can leave a stale tracking ref. A failed or incomplete fetch cannot establish freshness.
- Invoke Git with argument arrays. Treat remote names, paths and Git output as data. Never evaluate them as shell instructions or copy raw diagnostics into agent context.

**Trust boundary.** The hook can download Git objects and update remote-tracking refs and Git metadata. It only reads the manual skip file. It must leave local branch tips, the index and working files untouched. It never runs a pull, merge, rebase, reset, checkout or suggested update. No telemetry. Keep credentials, remote URLs, repository contents and raw Git output out of logs, state and messages.

### 5.3 Classify each pair

Use fully qualified refs. With `git rev-list --left-right --count <local>...<remote-tracking>`, the first count is local-only commits and the second is remote-only commits. Require reliable ancestry before suggesting a fast-forward.

| Local only | Remote only | Meaning | Action |
| --- | --- | --- | --- |
| 0 | 0 | Equal | Stay quiet. |
| Positive | 0 | Ahead | Stay quiet. No push advice. |
| 0 | Positive | Behind | Show the missing count and a safe next step. |
| Positive | Positive | Diverged | Show both counts and advise manual review. Never suggest a routine update. |
| Either ref absent | — | No pair | Skip it. Never create a branch. |

Evaluate the entire list before emitting a result. If a comparison fails, discard partial results and leave the date unchanged. An ahead-only branch has no missing remote commits. A diverged branch does.

### 5.4 Suggest a safe next step

Combine affected branches in one line, in section 3 order. Use correct singular and plural forms. Prefer plain text and fall back to ASCII if necessary. Keep each suggestion tied to its branch. Render commands as literal text. Never chain update commands.

| Situation | Guidance for the adapter |
| --- | --- |
| Behind, checked out here, clean working tree, no operation in progress | Suggest an explicit fast-forward-only update for the verified remote and branch, for example `git pull --ff-only origin develop` while on `develop`. Avoid bare `git pull`, which follows configured upstreams. |
| Behind, checked out nowhere | Suggest a non-forced update such as `git fetch origin develop:develop` only after confirming a fast-forward is possible. |
| Checked out in a different worktree | Direct the user to that worktree for review. Do not suggest updating its checked-out branch from here. |
| Diverged, dirty checkout, ongoing Git operation or uncertain safety | Explain the relevant condition and recommend inspection. Omit the update command. |

Commands are examples for human review only. Use the actual remote and branch, quote for the supported shell and never suggest force. Recheck the branch and worktree before acting on a previous warning. Show a shell-appropriate skip command targeting the absolute common state path. A POSIX command is unsuitable for native PowerShell.

### 5.5 Finish the check

| Result | Output | Date file |
| --- | --- | --- |
| Explicitly skipped today | Silent | Unchanged |
| At least one matching pair, all current or ahead after a successful fetch and complete check | Silent | Unchanged. Check again next session, even on the same day. |
| Successful fetch confirms no matching pairs | Silent | Unchanged. Check again next session, even on the same day. |
| Any behind or diverged | One warning | Unchanged |
| No repository, no remote, error or timeout | Silent | Unchanged |

If Git cannot establish whether a pair exists, treat the check as incomplete and leave the date unchanged.

A new push after a clean check can trigger a warning on the next startup or resume that day. A silent hook does not prove the repository is current. It can also mean the check was skipped or unavailable.

## 6. Implementation boundaries

| Component | Responsibility |
| --- | --- |
| `core/daily-sync-check.py` | A single Python 3 script. Discover Git state, fetch, compare, decide, read the manual skip date and return a structured result. Keep Claude-specific JSON and UI wording outside the core. |
| `adapters/claude-code/` | Register the hook, call the core and render its result for Claude Code. Own shell-specific suggestions and quoting. |
| `tests/` | Use isolated temporary repositories, local test remotes, temporary home directories and disposable settings. Build fixture histories independently of the hook. Never execute a suggested update in tests or automated examples. |
| `docs/DESIGN.md` | Keep the approved brief, safety decisions and verification notes here. |

The original POSIX launch command, `python3 "$HOME/.claude/hooks/daily-sync-check.py"`, can remain the installed entry point if it launches the adapter. Document where both files go and verify the command from outside the project directory. Check the launcher separately on Windows.

Offer documented copy-and-register steps or a reversible installer. Preserve every unrelated setting and hook. Reinstalling must not duplicate entries. If settings are malformed, leave them intact and explain the issue during installation. Uninstall removes only this tool’s entries and files. Installation errors should be visible even though runtime checks fail quietly.

Only install adapters the user selects. Before writing or changing an adapter, read the agent’s current official documentation. Record any discrepancy in the pull request and confirm real behavior. Harold must verify each new adapter on a real installation before it is marked tested. Keep dependencies in the Python standard library unless Harold approves an exception. If the brief and implementation disagree on a material decision, ask Harold before changing that behavior.

## 7. Release checklist for v0.1.0

### Engineering checks

- [ ] Test equal, ahead, behind, diverged, mixed results, absent local or remote refs, deleted remote branches and a feature branch checked out during the check.
- [ ] Test `origin`, fallback remote, no remote, missing Git, non-repository, denied credentials, offline operation, timeout, malformed output and a partial comparison failure.
- [ ] Verify a repeated warning, two same-day fetches for equal, ahead-only and zero-pair histories, detection of a new push after a clean check, a clean recheck after an external update, today’s date, manual skip, rollover to tomorrow, nested directories and shared worktree state.
- [ ] Verify dirty and linked worktrees, custom fetch refspecs, shell quoting, spaces in paths and limited console encodings. Confirm local branch tips, index and working files remain unchanged.
- [ ] Test generated settings, JSON output, duplicate installation, reversible uninstall and preservation of unrelated settings. Never touch a developer’s real repositories or agent configuration in automated tests.
- [ ] Run the suite locally and in GitHub Actions on Linux, macOS and Windows. Distinguish passing Python tests from a verified Claude Code installation on each platform.
- [ ] Harold confirms the delivery experiment in section 4. Record any unverified platforms or limitations in the README.

### Publication and maintenance

- [ ] Create a small v0.1.0 milestone. Use focused branches and pull requests. Include tests for behavior changes and update the changelog in the same change. Require passing checks on `main`.
- [ ] Write a README with the original problem, a real screenshot or short demo, prerequisites, quick installation, exact network and filesystem effects, a sample warning, skip behavior, limitations, troubleshooting and uninstall steps.
- [ ] Add `SECURITY.md`, `CONTRIBUTING.md`, issue templates and `CHANGELOG.md`. Add a root `LICENSE` after Harold chooses the license. MIT is the current proposal.
- [ ] Harold confirms the repository name and visibility and publishes the project. Use semantic versions, a Git tag and GitHub Release for each release. Suggested topics are `claude-code`, `hooks`, `git` and `developer-tools`.
- [ ] Use the hook in day-to-day work. Fix observed problems, answer issues and keep support claims tied to evidence.

## 8. Optional recommendation to Awesome Claude Code

[Awesome Claude Code](https://github.com/hesreallyhim/awesome-claude-code) is the first community list to consider. The Claude Code hook is the resource. A separate skill, plugin or second agent is unnecessary for this goal.

**Harold handles this personally.** Before recommending anything, reread the [contribution guide](https://github.com/hesreallyhim/awesome-claude-code/blob/main/CONTRIBUTING.md), [code of conduct](https://github.com/hesreallyhim/awesome-claude-code/blob/main/CODE_OF_CONDUCT.md) and [current form requirements](https://github.com/hesreallyhim/awesome-claude-code/blob/main/.github/ISSUE_TEMPLATE/recommend-resource.yml). Rules can change.

1. **Check eligibility.** The project must be at least 14 days old, measured from the first commit on the default branch, with evidence of active development after day one, **or** have at least 100 GitHub stars. Use the development route. No star target is needed.
2. **Review the list yourself.** Confirm the project is distinct, specifically useful in Claude Code and publicly accessible. Verify the repository and author links. The current form includes *Infrastructure & DevOps* as a possible category.
3. **Write the recommendation yourself.** Use a factual, single-line description of 1–3 sentences and 10–500 characters. Avoid promotional language, direct address and emojis. Coding agents may help build the project. The maintainer requires a human to create the recommendation.
4. **Submit once through the [GitHub web issue form](https://github.com/hesreallyhim/awesome-claude-code/issues/new?template=recommend-resource.yml).** Recommend one resource at a time. Do not use a pull request, CLI, API, bot or scripted submission. Harold also handles all community posts.

Automated validation only checks eligibility and form details. The maintainer decides what to list and may not respond. Continue maintaining the project regardless of the outcome.

## 9. Later milestones

| Version | Scope |
| --- | --- |
| v0.2.0 | Global settings with per-repository overrides for check frequency, branches, remote, fetch timeout and skip behavior. Add temporary disablement. Preserve v0.1.0 defaults. |
| v0.3.0 | Consider Codex CLI and Gemini CLI adapters. Verify each agent’s event, configuration, trust steps, output and uninstall on a real installation before claiming support. |
| v0.4.0 | Add Cursor only if its official documentation and a real installation confirm a suitable event. Otherwise document the gap. |
| v0.5.0 | Explore plugin packaging and an optional on-demand `/sync-status` command where supported. |

### Proposed check frequency options for v0.2.0

| Setting | Behavior |
| --- | --- |
| `every-session` (default) | Check on every eligible startup and resume. |
| `daily` | After a successful clean check, wait until the next local day. |
| `interval` | After a successful clean check, wait a configurable number of hours before checking again on an eligible startup or resume. |
| `disabled` | Suspend automatic checks until re-enabled. |

In every enabled mode, warn again on each eligible startup or resume while a branch is behind or diverged. “Skip today” silences checks across worktrees until tomorrow.

### Future compatibility

Revisit the repository name and shared state filename when a second adapter ships. Document any migration that would cancel a manual skip. Keep file overlap analysis opt-in if demand warrants it. Defer a tooling bundle until there are multiple useful tools to share.
