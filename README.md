# Claude Code sync check

Working on a feature branch? This hook tells you when your local `develop`, `dev`, `main` or `master` is missing commits from the remote. It runs when you start or resume Claude Code.

For example, if a teammate pushed to `develop`, you might see this warning:

```text
Sync check — develop is 1 commit behind origin/develop (git fetch origin refs/heads/develop:refs/heads/develop)
```

The command is a suggestion. **You decide whether to update.** The hook fetches remote information but leaves your local branches, index and working files unchanged.

## Install for one project

You’ll use two folders. **Install the hook once** in your home directory. **Enable it separately** in each Git project you want to check. The steps below leave your global Claude Code settings alone.

### 1. Check your tools

Open Bash on Linux or Ubuntu in WSL. If you use VS Code on Windows, open a WSL terminal. Run these commands in the same environment where you use Claude Code.

```bash
git --version
python3 --version
claude --version
```

All three should print a version. You need Python 3.9 or newer. No additional Python packages are required. If you use a temporary Python virtual environment, deactivate it first. The setup saves the full path to your Python interpreter.

### 2. Get the hook

For a first installation, run this from any folder. Git downloads the project into a dedicated directory under your home folder.

```bash
mkdir -p "$HOME/.local/share" && git clone https://github.com/202422/claude-code-sync-check.git "$HOME/.local/share/claude-code-sync-check"
```

If you already installed the hook at that location, skip the clone. If Git reports that the folder already exists, check its contents before continuing. Keep the folder in place because Claude Code will run the hook from there.

Verify the installation:

```bash
python3 -B "$HOME/.local/share/claude-code-sync-check/adapters/claude-code/session_start.py" --settings
```

You should see JSON containing `SessionStart` and `startup|resume`. This command only prints the configuration. It does not enable the hook.

### 3. Open the project you want to check

Switch to **your own Git project**. Replace the example path below with its actual location.

```bash
cd "$HOME/projects/my-app"
git rev-parse --show-toplevel
```

The second command prints the project root. Make sure you are in that folder before continuing. Only enable the hook in repositories whose Git configuration you trust. Each eligible session can contact a remote.

### 4. Enable the hook

Run this in your project root to see which instructions to follow:

```bash
if [ -e .claude/settings.local.json ]; then
  echo "Use option B"
else
  echo "Use option A"
fi
```

#### Option A — Create new local settings

Run this block once. It creates [Claude Code’s project-local settings file](https://code.claude.com/docs/en/hooks#hook-locations). The overwrite protection stops the command if the file already exists.

```bash
(
  set -eC
  config=$(python3 -B "$HOME/.local/share/claude-code-sync-check/adapters/claude-code/session_start.py" --settings)
  mkdir -p .claude
  printf '%s\n' "$config" > .claude/settings.local.json
)
```

Continue to step 5.

#### Option B — Keep your existing settings

Back up the file outside your project. The block prints the backup location. The last command displays the new configuration with indentation so you can see which part to copy.

```bash
(
  set -e
  backup=$(mktemp "$HOME/claude-settings-backup.XXXXXX")
  echo "$backup"
  cp .claude/settings.local.json "$backup"
  python3 -m json.tool .claude/settings.local.json > /dev/null
  python3 -B "$HOME/.local/share/claude-code-sync-check/adapters/claude-code/session_start.py" --settings | python3 -m json.tool
)
```

If you see a JSON error, stop and fix the existing file before continuing. Open `.claude/settings.local.json` in your editor. Use the output printed on **your machine** so the paths are correct.

| What the file already contains | What to copy from the printed JSON |
| --- | --- |
| No `"hooks"` key | Copy the `"hooks": { ... }` entry inside the outer braces. |
| A `"hooks"` object without `"SessionStart"` | Copy the `"SessionStart": [ ... ]` entry inside `"hooks"`. |
| A `"SessionStart"` array | Append the object containing `"matcher": "startup\|resume"` and its nested `"hooks"` inside the array. |
| A command pointing to this same `session_start.py` | Skip the edit. The hook is already registered. |

Separate adjacent entries with a comma. Keep all existing settings and other hooks. Save the file.

### 5. Verify the setup

Check the file before starting Claude Code:

```bash
python3 -m json.tool .claude/settings.local.json > /dev/null && echo "Valid JSON"
git status --short -- .claude/settings.local.json
```

You should see `Valid JSON`. If you see an error, fix it before starting Claude Code. If Git prints `?? .claude/settings.local.json`, run this once from the project root to keep your settings out of commits:

```bash
printf '\n/.claude/settings.local.json\n' >> "$(git rev-parse --git-path info/exclude)"
```

If Git already tracks the file, the exclude rule will have no effect. Avoid committing machine-specific paths.

1. Close any running Claude Code session in this project with `/exit`.
2. Start `claude` from the project root. Review any trust prompts.
3. Type `/hooks` inside Claude Code. Look for one `SessionStart` command pointing to the installed `session_start.py`, with the matcher `startup|resume`.

**No warning can be normal.** If your branches are current, the hook stays quiet. To see a warning in a disposable project, try the demo below.

To enable another project, repeat steps 3–5.

## Try the demo

From Bash, run the automated demo without signing in to Claude Code. It uses temporary repositories and a local remote.

```bash
python3 -B "$HOME/.local/share/claude-code-sync-check/adapters/claude-code/live_trial.py" --smoke
```

Expect `warning emitted True` three times, then `False` three times. The slow case takes about five seconds. Omit `--smoke` for an interactive trial that uses your Claude account and may prompt for sign-in. The demo requires the full checkout from step 2.

## When a warning appears

- Review the branch name and commit counts. Recheck your current branch and working tree before running a suggested command. If histories diverged or a checkout needs attention, inspect it manually.
- To silence checks until local midnight, run only the **Skip today** command shown in the warning. It writes today’s date to `claude-daily-sync-check` in the common Git directory. All linked worktrees share that date. The hook only reads it.
- Otherwise the check runs again on the next startup or resume, even after a clean result.

## Network access and timing

The hook runs synchronously. It selects `origin` or the first remote Git lists, discovers shared branches and fetches into remote-tracking refs. Git may write objects and metadata. The hook uses noninteractive credentials and sends no telemetry. Fetch is limited to five seconds and the outer hook timeout is 15 seconds. A slow remote can delay your first prompt.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| No hook in `/hooks` | Verify the project root, JSON syntax and absolute paths. Restart Claude Code. Managed policy may restrict hooks. |
| Hook listed but no warning | Run `git branch -a` and `git remote`. A monitored branch must exist locally and remotely. Check the skip date. Failed checks also stay silent. |
| A warning disappears after moving a worktree | Run `git worktree list`. An unavailable linked worktree can suppress a warning ([issue #9](https://github.com/202422/claude-code-sync-check/issues/9)). |
| The hook runs twice | Look for duplicate registrations in project and user settings. Keep only one copy of this command. |

Partial clones and some custom Git configurations are skipped. Interactive verification used Claude Code 2.1.358, Python 3.12.3 and Git 2.43.0 on WSL2 Ubuntu. Native Windows, PowerShell and macOS remain unverified.

## Update or uninstall

**Update** — Review upstream changes before updating because every enabled project uses the same scripts. If you installed with step 2, run:

```bash
git -C "$HOME/.local/share/claude-code-sync-check" pull --ff-only
```

Run the settings command in step 2 again. If the interpreter or script path changed, replace the existing command in each project.

**Uninstall** — In each project, remove only the command pointing to this hook from `.claude/settings.local.json`. Remove its matcher if the command list is now empty. Keep unrelated hooks and settings. Repeat step 5 to validate the file and confirm the command is gone. Once no projects use the hook, you can remove the dedicated checkout after checking for local changes. The skip date expires on its own.

## Development

From the sync check repository root, run the test suite:

```bash
python3 -B -m unittest discover -s tests -p 'test_sync.py' -v
```

See the [design and trial results](docs/DESIGN.md) and [changelog](CHANGELOG.md).
