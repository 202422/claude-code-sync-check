# Claude Code sync check

Find out when a shared branch falls behind while you work on a feature branch. A synchronous Claude Code hook checks `develop`, `dev`, `main` and `master` on startup and resume. It displays suggestions for review. It never executes them.

## Try it locally

Use Bash on Linux or WSL with Python 3.9+ and Git. The interactive trials used WSL2 Ubuntu, Claude Code 2.1.358, Python 3.12.3 and Git 2.43.0. Native Windows, PowerShell and macOS are unverified. No Python packages are needed.

From a trusted checkout of this project, run the six-case demo without Claude credentials or network remotes.

```bash
python3 -B adapters/claude-code/live_trial.py --smoke
```

The first three checks warn, followed by silence for clean, slow and inaccessible remotes. The slow case takes about five seconds. For a real Claude session omit `--smoke`. That uses a temporary home and settings, may require sign-in and uses your Claude account. See [trial instructions and results](docs/DESIGN.md).

## Install for one trusted project

1. From this repository's root, copy the two scripts to a dedicated directory. The commands stop if that directory already exists. Keep the directory layout intact.

```bash
(
  set -eu
  dest="$HOME/.local/share/claude-code-sync-check"
  mkdir -p "$HOME/.local/share"
  mkdir "$dest"
  mkdir -p "$dest/core" "$dest/adapters/claude-code"
  cp core/daily-sync-check.py "$dest/core/"
  cp adapters/claude-code/session_start.py "$dest/adapters/claude-code/"
  python3 -B "$dest/adapters/claude-code/session_start.py" --settings
)
```

2. In the project you want to check, use [Claude Code local settings](https://code.claude.com/docs/en/hooks#hook-locations) at `.claude/settings.local.json`. If the file is absent, create it with the printed JSON. Otherwise back it up locally and validate it with `python3 -m json.tool .claude/settings.local.json`. Stop if invalid. Merge only the printed matcher object into `hooks.SessionStart`, creating missing keys. Preserve all other keys and hooks. If that command is already registered, skip it. Never overwrite the file with redirected output.
3. Validate again, restart Claude Code, and check `/hooks` for one startup/resume command. Review the absolute interpreter and script paths before trusting the hook. Managed settings may disallow hooks. Keep this configuration local.

For an upgrade, replace only the two installed scripts after reviewing them. Print settings again and replace the matching entry if the command changed. Avoid adding duplicates.

## What changes

Each eligible session may contact `origin` or the first remote listed by Git. Git discovers branches and fetches into remote-tracking refs, which can write objects and Git metadata. Use only trusted repositories and Git configurations. No telemetry is sent. Local branches, index and working files stay unchanged. The check uses noninteractive credentials. Fetch has a five-second cap and the outer hook timeout is 15 seconds. A slow check may delay the first prompt.

Example from a feature branch, abbreviated before the skip command:

```text
Sync check — develop is 1 commit behind origin/develop (git fetch origin refs/heads/develop:refs/heads/develop)
```

Check the branch, worktree and remote again before running any suggestion. Divergence and uncertain checkouts call for manual inspection. To skip until local midnight, review and run only the displayed date command. It writes today's date to `claude-daily-sync-check` in the common Git directory shared across worktrees. The hook only reads that file. Otherwise every eligible session checks again.

## Troubleshooting and removal

Silence can mean current branches, missing pairs, a manual skip or a failed check. Check `git remote`, `git worktree list`, the shared date file and the installed paths. An unavailable linked worktree can suppress valid warnings ([#9](https://github.com/202422/claude-code-sync-check/issues/9)). Partial clones and some custom configurations are skipped.

To uninstall, remove only the matching command from each project's settings. Remove its matcher only if empty. Validate the JSON and restart Claude Code. After the last registration is removed, delete only the two installed scripts and their empty directories. A manual skip file can be left to expire.

## Verification

```bash
python3 -B -m unittest discover -s tests -p 'test_sync.py' -v
```

See the [changelog](CHANGELOG.md) and [design notes](docs/DESIGN.md).
