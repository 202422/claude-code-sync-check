# Developer persona

## Harold — Claude Code developer

**Role and context.** Harold works on a feature branch using Bash on Linux or WSL. He can start or resume Claude Code from a nested directory or a linked worktree. He also verifies the proof of concept on his own installation.

**Pain points.** Changes to a shared branch can go unnoticed until a merge is blocked. A warning that disappears on resume, a suggestion that affects another worktree or a credential prompt during startup can interrupt his work.

**Goals.** See which shared branches are missing commits, judge the safest next step and decide when to act. Silence reminders across worktrees for the day when necessary. Judge whether the delay after submitting a prompt is acceptable.

**Priority and relationships.** Harold is the sole primary persona. He owns the update decision and verifies delivery. No second user needs to approve or execute an action.

Source: [Approved requirements](../requirements-analysis/requirements.md).
