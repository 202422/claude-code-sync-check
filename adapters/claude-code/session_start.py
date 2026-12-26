"""Synchronous startup/resume hook. Print disposable settings with --settings."""
import json
from pathlib import Path
import runpy
import shlex
import sys


CORE = Path(__file__).resolve().parents[2] / "core/daily-sync-check.py"
INSPECT = {
    "diverged": "histories diverged, inspect history",
    "dirty": "local changes, inspect working tree",
    "busy": "Git operation in progress, inspect worktrees",
    "elsewhere": "inspect the other worktree where this branch is checked out",
    "custom": "inspect custom fetch mappings",
    "uncertain": "ancestry or checkout uncertain, inspect history and worktrees",
}


def settings():
    command = shlex.join([sys.executable, "-B", str(Path(__file__).resolve())])
    return {"hooks": {"SessionStart": [{
        "matcher": "startup|resume",
        "hooks": [{"type": "command", "command": command, "timeout": 15}]
    }]}}


def commits(n):
    return f"{n} commit" + ("" if n == 1 else "s")


def render(result, encoding):
    remote = result["remote"]
    items = []
    for warning in result["warnings"]:
        branch = warning["branch"]
        status = warning["status"]
        detail = f"{branch} is {commits(warning['behind'])} behind {remote}/{branch}"
        if warning["ahead"]:
            detail += f" and {commits(warning['ahead'])} ahead"
        if status == "current":
            action = shlex.join(["git", "pull", "--ff-only", remote, branch])
        elif status == "free":
            ref = "refs/heads/" + branch
            action = shlex.join(["git", "fetch", remote, f"{ref}:{ref}"])
        else:
            action = INSPECT[status]
        items.append(f"{detail} ({action})")
    path = result["state"]
    if not path.isascii():
        # Emit Bash ANSI-C quoting so even an ASCII terminal preserves the exact bytes.
        path = "$'" + "".join(f"\\x{byte:02x}" for byte in path.encode("utf-8")) + "'"
    else:
        path = shlex.quote(path)
    dash = "—" if "—".encode(encoding, "ignore") else "-"
    return f"Sync check {dash} " + ". ".join(items) + f". Skip today with date +%F > {path}"


def main():
    try:
        event = json.load(sys.stdin)
        if (event.get("hook_event_name", "SessionStart") != "SessionStart"
                or event["source"] not in ("startup", "resume")
                or not Path(event["cwd"]).is_absolute()):
            return
        result = runpy.run_path(str(CORE))["Repository"](event["cwd"]).check()
        if result:
            print(json.dumps({"systemMessage": render(result, sys.stdout.encoding),
                              "hookSpecificOutput": {
                                  "hookEventName": "SessionStart",
                                  "additionalContext": "Shared branches lack remote commits. "
                                                       "Updates require explicit approval."
                              }}))
    except Exception:
        # The hook contract requires silence even on malformed events or Git failures.
        return


if __name__ == "__main__":
    if sys.argv[1:] == ["--settings"]:
        print(json.dumps(settings()))
    elif len(sys.argv) == 1:
        main()
