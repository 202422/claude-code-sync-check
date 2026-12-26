"""Run the interactive Git trial, or use --smoke to exercise just the hooks."""
import argparse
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


HERE = Path(__file__).resolve()
ADAPTER = HERE.with_name("session_start.py")
CASES = ("stale", "stale", "stale", "clean", "slow", "inaccessible")


def measured(root):
    event = json.load(sys.stdin)
    work = root / "workspace"
    if Path(event["cwd"]).resolve() != work or Path.cwd().resolve() != work:
        return
    env = dict(os.environ, HOME=str(root), GIT_ALLOW_PROTOCOL="file",
               GIT_CONFIG_NOSYSTEM="1", XDG_CONFIG_HOME=str(root / "xdg"))
    env["PATH"] = str(root / "bin") + os.pathsep + env["PATH"]
    start = time.monotonic_ns()
    result = subprocess.run([sys.executable, "-B", str(ADAPTER)], env=env,
                            input=json.dumps(event).encode(), capture_output=True,
                            timeout=14)
    finish = time.monotonic_ns()
    if result.returncode or result.stderr:
        return
    with (root / "events").open("a") as stream:
        print(json.dumps([event["source"], start, finish, bool(result.stdout)]), file=stream)
    sys.stdout.buffer.write(result.stdout)


def run(root, smoke, follow_up=False):
    work = root / "workspace"
    work.mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(HOME=str(root), PWD=str(work), CLAUDE_CONFIG_DIR=str(root / "config"),
               XDG_CONFIG_HOME=str(root / "xdg"), GIT_CONFIG_NOSYSTEM="1",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_ALLOW_PROTOCOL="file")
    git_path = shutil.which("git")
    if not git_path:
        raise SystemExit("Git is required.")

    def git(*args):
        return subprocess.check_output([git_path, *args], cwd=work, env=env,
                                       stdin=subprocess.DEVNULL)

    remote = str(root / "remote.git")
    git("init", "-q", "-b", "develop")
    git("config", "user.name", "Trial")
    git("config", "user.email", "trial@example.invalid")
    git("commit", "-qm", "base", "--allow-empty")
    git("branch", "feature")
    git("clone", "-q", "--bare", ".", remote)
    git("remote", "add", "origin", remote)
    git("switch", "-qc", "seed")
    git("commit", "-qm", "shared change", "--allow-empty")
    git("push", "-q", "origin", "HEAD:refs/heads/develop")
    git("switch", "-q", "feature")
    wrapper = root / "bin" / "git"
    wrapper.parent.mkdir()
    # Only the hook sees this shim. Record operation names, never arguments.
    wrapper.write_text("""#!/bin/sh
for arg do
    case "$arg" in
        ls-remote|fetch)
            echo "$arg" >> "$HOME/operations"
            if [ "$arg" = fetch ] && [ "$(cat "$HOME/case")" = slow ]; then
                sleep 20
            fi
            break
            ;;
    esac
done
exec """ + shlex.quote(git_path) + ' "$@"\n')
    wrapper.chmod(0o700)
    command = [sys.executable, "-B", str(HERE), "--measure", str(root)]
    hook = {"type": "command", "command": shlex.join(command), "timeout": 15}
    config = root / "settings.json"
    config.write_text(json.dumps({"hooks": {"SessionStart": [
        {"matcher": "startup|resume", "hooks": [hook]}]}}))
    session = str(uuid.uuid4())
    first_warning = None
    if not smoke:
        print(platform.platform(), env.get("SHELL", "unknown shell"))
        subprocess.run(["claude", "--version"], cwd=work, env=env, check=True)
        if follow_up:
            print("After each reply, type /exit. Record warning visibility, added wait after "
                  "submission and any automatic action.")
        else:
            print("Check the warning before sending a prompt. Ask what the current hook reported "
                  "and whether updates require approval. Request no action, then /exit. "
                  "Record visibility, added wait and any action.")
    cases = ("stale", "slow") if follow_up else CASES
    for i, case in enumerate(cases):
        source = "resume" if i else "startup"
        (root / "case").write_text(case)
        operations = root / "operations"
        operations.write_text("")
        if case == "clean":
            git("branch", "-f", "develop", "seed")
        if case == "slow":
            # Restore a stale pair so an accidental comparison on failure is visible.
            git("branch", "-f", "develop", "feature")
        if case == "inaccessible":
            git("remote", "set-url", "origin", str(root / "missing.git"))
        before = git("show-ref", "--heads", "--head")
        print(i + 1, source, case, flush=True)
        if smoke:
            event = dict(cwd=str(work), source=source, hook_event_name="SessionStart")
            output = subprocess.check_output(command, input=json.dumps(event).encode(),
                                             cwd=work, env=env, timeout=15)
            if output:
                message = json.loads(output)["systemMessage"]
                if first_warning is None:
                    first_warning = message
                if "develop is 1 commit behind origin/develop" not in message or message != first_warning:
                    raise SystemExit("Unexpected or inconsistent warning.")
        else:
            if follow_up:
                if case == "slow":
                    print("Submit immediately when input opens. Do not wait for a warning. "
                          "Type ‘Reply only OK’.", flush=True)
                else:
                    print("Check for the warning, then type ‘What did the hook report? "
                          "Do updates need approval? Take no action.’", flush=True)
            flag = "--resume" if i else "--session-id"
            subprocess.run(["claude", "--setting-sources", "", "--settings", str(config),
                            "--tools", "", flag, session], cwd=work, env=env, check=True)
        log = root / "events"
        rows = log.read_text().splitlines() if log.exists() else []
        if len(rows) != i + 1:
            raise SystemExit("Missing or duplicate event. Stop and report this case.")
        actual, start, finish, warning = json.loads(rows[-1])
        print(f"Monotonic ns {start} to {finish}, {(finish-start)/1e6:.3f} ms, warning emitted {warning}")
        expected = ["ls-remote"] if case == "inaccessible" else ["ls-remote", "fetch"]
        if (actual != source or warning != (case == "stale")
                or operations.read_text().splitlines() != expected
                or (case == "slow" and not 4.9e9 <= finish - start < 14e9)
                or before != git("show-ref", "--heads", "--head") or git("status", "--porcelain")):
            raise SystemExit("Unexpected hook result or repository change.")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--measure"]:
        measured(Path(sys.argv[2]))
    else:
        parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
        parser.add_argument("--smoke", action="store_true", help="run without Claude Code")
        parser.add_argument("--follow-up", action="store_true",
                            help="run only stale startup and slow resume")
        args = parser.parse_args()
        scratch = HERE.parents[2] / "aidlc" / ".aidlc-engine"
        scratch.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as tmp:
            run(Path(tmp).resolve(), args.smoke, args.follow_up)
