"""Manual Claude Code delivery experiment. Never calls Git."""
import json
import os
from pathlib import Path
import platform
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import uuid


WARNING = "Sync check - fixed warning. This is a test. No action needed."


def hook(log):
    start = time.monotonic_ns()
    try:
        event = json.load(sys.stdin)
        source = event["source"]
        if event["hook_event_name"] != "SessionStart" or source not in ("startup", "resume"):
            return
        result = {"systemMessage": WARNING, "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": "Fixed warning trial. No Git check ran. Updates require explicit approval."
        }}
        with log.open("a", encoding="utf-8") as stream:
            print(json.dumps({"source": source, "start": start,
                              "finish": time.monotonic_ns()}), file=stream)
        print(json.dumps(result))
    except (OSError, ValueError, KeyError, TypeError):
        return


def settings(log):
    command = shlex.join([sys.executable, str(Path(__file__).resolve()), "--hook", str(log)])
    return {"hooks": {"SessionStart": [{
        "matcher": "startup|resume",
        "hooks": [{"type": "command", "command": command, "timeout": 15}]
    }]}}


def trial():
    claude = shutil.which("claude")
    if not claude:
        raise SystemExit("Claude Code is missing from PATH.")
    scratch = Path(__file__).resolve().parents[2] / "aidlc" / ".aidlc-engine"
    scratch.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="probe-", dir=scratch) as tmp:
        root = Path(tmp)
        work = root / "workspace"
        work.mkdir()
        log = root / "events.jsonl"
        config = root / "settings.json"
        config.write_text(json.dumps(settings(log)), encoding="utf-8")
        env = dict(os.environ, HOME=tmp, CLAUDE_CONFIG_DIR=str(root / "config"),
                   XDG_CONFIG_HOME=str(root / "xdg"), PWD=str(work))
        session = str(uuid.uuid4())
        print(platform.platform(), env.get("SHELL", "unknown shell"))
        subprocess.run([claude, "--version"], env=env, cwd=work, check=True)
        print("Each time, send 'Reply only OK', wait for the reply and type /exit.")
        print("Sign in if prompted. Only count warnings inside Claude Code.")
        for index, source in enumerate(("startup", "resume", "resume"), 1):
            print(f"Trial {index}/3 — {source}", flush=True)
            flag = "--session-id" if index == 1 else "--resume"
            result = subprocess.run([claude, "--setting-sources", "", "--settings",
                                     str(config), "--tools", "", flag, session],
                                    env=env, cwd=work)
            rows = log.read_text(encoding="utf-8").splitlines() if log.exists() else []
            if result.returncode or len(rows) != index or json.loads(rows[-1])["source"] != source:
                raise SystemExit("Unexpected session or missing hook event. Stop and report this trial.")
            row = json.loads(rows[-1])
            print(f"Monotonic ns {row['start']} to {row['finish']}")
            print(f"{source} hook body: {(row['finish']-row['start']) / 1e6:.3f} ms")
            if input("Did you see the fixed warning in Claude Code? [y/N] ").lower() not in ("y", "yes"):
                raise SystemExit("Delivery unconfirmed. Stop and report this trial.")
        print("All three warnings confirmed. Report any delay after submitting each prompt.")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--hook"] and len(sys.argv) == 3:
        hook(Path(sys.argv[2]))
    elif len(sys.argv) == 1:
        trial()
