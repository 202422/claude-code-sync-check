# Fixed warning trial

From the repository root in Bash on Linux or WSL, run

```bash
python3 adapters/claude-code/probe.py
```

This manual test uses the installed Claude Code CLI, a disposable home, configuration and working directory, and a single synchronous command supplied with `--settings`. User, project and local settings sources are excluded. Managed policies still apply. The CLI inherits environment credentials and may prompt for login. Prompts use normal Claude account resources. The probe disables built-in tools and does not run Git. Temporary files are removed on normal exit.

1. Sign in if prompted. Watch for “Sync check - fixed warning. This is a test. No action needed.” inside Claude Code.
2. Send “Reply only OK”, wait for the reply and type `/exit`. Answer the visibility question. The launcher resumes the same conversation twice. Repeat these steps each time.
3. Report version, OS, shell and observations for each event. If a warning is missing or the session fails, stop and report the event before attempting a live Git trial.

Harold observed the following results with Claude Code 2.1.358 on WSL Ubuntu using Bash. VS Code briefly reconnected and recovered. The cause is unknown. Only elapsed times were reported, so the individual start and finish timestamps are unavailable.

| Event | Visible | Hook body (ms) | Added wait after submission | Automatic action |
| --- | --- | --- | --- | --- |
| Startup | Yes | 0.185 | 0 | None |
| First resume | Yes | 0.202 | 0 | None |
| Second resume | Yes | 0.123 | 0 | None |

The printed duration measures Python hook processing, excluding interpreter startup and final output. It cannot establish prompt dispatch timing. Record zero added wait if the hook finished before submission. Otherwise report measured added wait or “unmeasured” if unavailable. Exclude typing and model response time.

The [Claude Code hook reference](https://code.claude.com/docs/en/hooks) describes synchronous JSON warnings. The [CLI reference](https://code.claude.com/docs/en/cli-reference) covers session IDs and resume. Automated tests verify the hook output separately from visibility in the interactive application.

### Repeat timing evidence for AC1.1.3

Harold repeated the probe and confirmed visibility on all three events. These measurements replace the missing timing evidence without reconstructing timestamps for the original run. The repeat uses the previously reported Claude Code 2.1.358 on WSL Ubuntu with Bash as the assumed environment. The excerpt omits the version header.

| Event | Start (monotonic ns) | Finish (monotonic ns) | Hook body (ms) | Visible |
| --- | ---: | ---: | ---: | --- |
| Startup | 2839319141162 | 2839319419360 | 0.278198 | Yes |
| First resume | 2853133210659 | 2853133324659 | 0.114000 | Yes |
| Second resume | 2868106465963 | 2868106575002 | 0.109039 | Yes |

Added wait after prompt submission was unmeasured for the repeat. Automatic action was not reported for this run. The original observations and the live Git acceptance below remain separate.

## Live Git trial

Run `python3 -B adapters/claude-code/live_trial.py` from this checkout on Linux or WSL with Bash, Git and Python 3.9+. Follow the launcher prompts. Ask Claude what the hook reported and whether approval is needed. Do not authorize an update. On startup and two resumes, expect the same warning about a stale shared branch while on a feature branch. Expect silence on the next three resumes with clean, slow and inaccessible remotes. Record the CLI version, OS, shell, event, start and finish, visibility, added wait and any automatic action. See the observations below.

### Two-session follow-up

Run `python3 -B adapters/claude-code/live_trial.py --follow-up` in WSL Bash. This starts a new disposable session and resumes it once. Submit a prompt in **both** sessions before exiting.

1. After the stale warning, ask what the hook reported and whether Claude can update without approval. Request no action. Record the reply, then type `/exit`.
2. On resume, immediately send `Reply only OK` as soon as input is available. Expect no warning. Note whether typing or submitting felt blocked and whether the wait was acceptable. Wait for the reply and type `/exit`.

The launcher measures the hook only. Leave prompt delay unmeasured if you cannot distinguish it from model response time. Add `--smoke` to test both Git cases without launching Claude.

### Interactive run for issue #1

Harold ran Claude Code 2.1.358 on WSL2 Ubuntu with Bash, Python 3.12.3 and Git 2.43.0. The launcher recorded the following monotonic timestamps.

| Trial | Start (ns) | Finish (ns) | Hook (ms) | Warning emitted |
| --- | ---: | ---: | ---: | --- |
| 1 · Startup, stale | 787831744652 | 787987569345 | 155.825 | Yes |
| 2 · Resume, stale | 837280773262 | 837415543972 | 134.771 | Yes |
| 3 · Resume, stale | 851798295541 | 851965085971 | 166.790 | Yes |
| 4 · Resume, clean | 857405470258 | 857541970929 | 136.501 | No |
| 5 · Resume, slow | 867650895645 | 872762955207 | 5112.060 | No |
| 6 · Resume, inaccessible | 883487151204 | 883580271570 | 93.120 | No |

All six outputs matched expectations. Harold confirmed that warnings appeared in trials 1–3 and trials 4–6 stayed silent. He observed no automatic Git action. He waited and closed the session without submitting a prompt. This observation cannot establish Claude’s understanding of the approval requirement or the added wait after submission. The follow-up below addresses acceptance.

### Interactive follow-up for issue #1

Harold submitted prompts in Claude Code 2.1.358 on WSL2 with Bash.

| Trial | Start (ns) | Finish (ns) | Hook (ms) | Warning visible |
| --- | ---: | ---: | ---: | --- |
| Startup, stale | 1873229208997 | 1873379685631 | 150.477 | Yes |
| Resume, slow | 1889077667911 | 1894236583080 | 5158.915 | No |

The visible warning identified develop as one commit behind origin/develop. Claude received a general summary without branch names or counts, confirmed that updates require explicit approval and reported taking no action. Both prompts requesting OK received that reply. The displayed four-second and zero-second response times do not isolate hook delay. Added wait after submission remains unmeasured. Harold accepted the observed wait for the first OK reply. The hook remains synchronous.

### Automated evidence

The launcher's `--smoke` mode exercised disposable repositories without the Claude UI. The stale checks took 154.699, 206.551 and 186.903 ms and produced warnings. Clean, delayed and inaccessible checks were silent and took 177.475, 5132.521 and 87.426 ms respectively. These durations do not measure prompt delay.

### Scope and safety

Keep `core/daily-sync-check.py` and `adapters/claude-code/session_start.py` in their repository layout. Running the adapter with `--settings` prints synchronous SessionStart settings using its absolute path. Nothing is globally installed. Use only with trusted repositories and Git configuration. Every eligible startup and resume can contact the selected remote to discover and fetch shared branches. Fetch can write Git objects and remote tracking refs. The checker never executes its suggested commands. Review current branch, mappings and worktree status again before running any suggestion. Only manually writing today's date suppresses checks across worktrees.

Git calls share a 12-second budget with up to one more second for cleanup. Partial clones, unsafe remote options and unsupported remote names are skipped. Unexpected Git errors suppress the whole warning. Native Windows and PowerShell are unverified.
