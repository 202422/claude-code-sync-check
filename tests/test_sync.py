"""Isolated sync check tests. No Claude process or network access."""
import json
import os
import runpy
import shlex
import subprocess
import sys
from pathlib import Path
import tempfile
import unittest
from datetime import date, timedelta
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
CORE = runpy.run_path(str(ROOT / "core/daily-sync-check.py"))
Repository = CORE["Repository"]


class Sandbox(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent)
        self.addCleanup(sandbox.cleanup)
        self.root = Path(sandbox.name)
        self.env = dict(PATH=os.environ["PATH"], HOME=str(self.root),
                        CLAUDE_CONFIG_DIR=str(self.root / "settings"),
                        GIT_CONFIG_NOSYSTEM="1", GIT_ALLOW_PROTOCOL="file")


class LiveTrialTests(Sandbox):
    def test_follow_up_only_runs_stale_and_slow(self):
        trial = Path(__file__).resolve().parents[1] / "adapters/claude-code/live_trial.py"
        result = subprocess.run([sys.executable, "-B", str(trial), "--follow-up", "--smoke"],
                                cwd=self.root, env=self.env, capture_output=True,
                                text=True, timeout=35, check=True)
        lines = result.stdout.splitlines()
        self.assertEqual([line for line in lines if line[:1].isdigit()],
                         ["1 startup stale", "2 resume slow"])
        self.assertEqual([line.split()[-1] for line in lines if "warning emitted" in line],
                         ["True", "False"])


class ProbeTests(Sandbox):
    def setUp(self):
        super().setUp()
        probe = Path(__file__).resolve().parents[1] / "adapters/claude-code/probe.py"
        self.log = self.root / "trial's timings"
        config = runpy.run_path(str(probe))["settings"](self.log)
        self.rule, = config["hooks"]["SessionStart"]
        self.action, = self.rule["hooks"]

    def invoke(self, event):
        return subprocess.run(shlex.split(self.action["command"]), input=event,
                              capture_output=True, text=True, cwd=self.root,
                              env=self.env, check=True, timeout=5)

    def test_fr1_sync_settings(self):
        self.assertEqual(self.rule["matcher"], "startup|resume")
        self.assertEqual(self.action["timeout"], 15)
        self.assertEqual(self.action["type"], "command")
        self.assertFalse(self.action.get("async", False))

    def test_fr2_identical_warnings(self):
        events = ["startup", "resume", "resume"]
        messages = []
        for source in events:
            result = self.invoke(json.dumps({"hook_event_name": "SessionStart", "source": source}))
            self.assertEqual(result.stderr, "")
            data = json.loads(result.stdout)
            self.assertIn("fixed warning", data["systemMessage"])
            self.assertEqual(data["hookSpecificOutput"]["hookEventName"], "SessionStart")
            messages.append(result.stdout)
        self.assertEqual(len(set(messages)), 1)
        rows = [json.loads(line) for line in self.log.read_text().splitlines()]
        self.assertEqual([row["source"] for row in rows], events)
        for row in rows:
            self.assertGreaterEqual(row["finish"], row["start"])

    def test_invalid_input_is_quiet(self):
        for event in ("bad", "null", '{"hook_event_name":"SessionStart","source":"compact"}'):
            result = self.invoke(event)
            self.assertEqual((result.stdout, result.stderr), ("", ""))
        self.assertFalse(self.log.exists())


class RepoFixture(Sandbox):
    def git(self, *args, cwd=None):
        return subprocess.check_output(["git", *args], cwd=cwd or self.work,
                                       env=self.env, text=True, stderr=subprocess.PIPE).strip()

    def setUp(self):
        super().setUp()
        self.env.update(GIT_CEILING_DIRECTORIES=str(self.root), GIT_AUTHOR_NAME="A",
                        GIT_AUTHOR_EMAIL="a@example.org", GIT_COMMITTER_NAME="A",
                        GIT_COMMITTER_EMAIL="a@example.org")
        env = patch.dict(os.environ, self.env, clear=True)
        env.start()
        self.addCleanup(env.stop)
        self.work = self.root / "it's a repo"
        self.work.mkdir()
        self.remote = self.root / "upstream.git"
        self.git("init", "-b", "main")
        (self.work / "file").write_text("secret")
        self.git("add", "file")
        self.git("commit", "-m", "initial")
        self.git("clone", "--bare", ".", str(self.remote))
        self.git("remote", "add", "origin", str(self.remote))
        self.state = self.work / ".git" / CORE["STATE"]
        self.repo = Repository(self.work)

    def advance(self, branch="main"):
        tip = self.git("rev-parse", branch, cwd=self.remote)
        commit = self.git("commit-tree", tip + "^{tree}", "-p", tip, "-m", "new", cwd=self.remote)
        self.git("update-ref", "refs/heads/" + branch, commit, cwd=self.remote)
        return commit


class RefreshTests(RepoFixture):
    def test_fr7_repeat_refresh(self):
        with patch.object(self.repo, "git", wraps=self.repo.git) as calls:
            for _ in range(2):
                self.assertEqual(self.repo.refresh(), ("origin", {"main"}))
            self.assertEqual(sum(c.args[0] == "fetch" for c in calls.call_args_list), 2)
        self.assertFalse(self.state.exists())

    def test_fr4_shared_state(self):
        linked = self.root / "linked"
        self.git("worktree", "add", "-b", "topic", str(linked))
        nested = linked / "nested"
        nested.mkdir()
        self.state.write_text(date.today().isoformat() + "\n")
        for cwd in (self.work, nested):
            repo = Repository(cwd)
            with patch.object(repo, "git", wraps=repo.git) as calls:
                self.assertIsNone(repo.refresh())
                self.assertEqual(repo.state, self.state)
                self.assertEqual(len(calls.call_args_list), 2)
        self.state.write_text((date.today() - timedelta(days=1)).isoformat())
        self.assertEqual(Repository(nested).refresh(), ("origin", {"main"}))

    def test_fr5_remote_selection(self):
        self.git("remote", "add", "aaa", "missing")
        self.assertEqual(self.repo.refresh(), ("origin", {"main"}))
        self.git("remote", "remove", "aaa")
        self.git("remote", "rename", "origin", "alternate")
        self.assertEqual(self.repo.refresh(), ("alternate", {"main"}))
        self.git("remote", "remove", "alternate")
        self.assertIsNone(self.repo.refresh())

    def test_nfr3_isolation(self):
        self.git("config", "remote.origin.fetch", "+refs/heads/*:refs/heads/*")
        self.git("config", "fetch.prune", "true")
        self.git("config", "fetch.pruneTags", "true")
        self.git("config", "remote.origin.pruneTags", "true")
        self.git("tag", "private", cwd=self.remote)
        self.git("update-ref", "refs/remotes/origin/obsolete", "HEAD")
        new = self.advance()
        def snapshot():
            return (self.git("show-ref", "--heads"), (self.work / ".git/index").read_bytes(),
                    (self.work / "file").read_bytes())
        before = snapshot()
        self.repo.refresh()
        self.assertEqual(before, snapshot())
        self.assertEqual(self.git("tag"), "")
        self.assertEqual(self.git("rev-parse", "origin/main"), new)
        self.assertEqual(self.git("rev-parse", "origin/obsolete"), self.git("rev-parse", "main"))
        self.git("symbolic-ref", "refs/remotes/origin/main", "refs/heads/main")
        self.assertIsNone(self.repo.refresh())
        self.assertEqual(before, snapshot())
        self.assertEqual(self.repo.env["GIT_TERMINAL_PROMPT"], "0")
        self.assertIn("BatchMode=yes", self.repo.env["GIT_SSH_COMMAND"])

    def test_nfr1_deadlines(self):
        with patch("subprocess.Popen") as spawn:
            proc = spawn.return_value
            proc.returncode = 0
            proc.communicate.return_value = (b"", None)
            for verb, ceiling in (("fetch", 5), ("remote", 3)):
                self.repo.git(verb)
                self.assertLessEqual(proc.communicate.call_args.kwargs["timeout"], ceiling)
                self.assertEqual(spawn.call_args.kwargs["stdin"], subprocess.DEVNULL)
        self.repo.deadline = 0
        with self.assertRaises(TimeoutError):
            self.repo.refresh()


class AdapterTests(RepoFixture):
    def setUp(self):
        super().setUp()
        adapter = ROOT / "adapters/claude-code/session_start.py"
        self.module = runpy.run_path(str(adapter))
        rule, = self.module["settings"]()["hooks"]["SessionStart"]
        self.assertEqual(rule["matcher"], "startup|resume")
        action, = rule["hooks"]
        self.assertEqual(action["timeout"], 15)
        self.command = shlex.split(action["command"])

    def invoke(self, source="startup", cwd=None):
        payload = {"source": source, "cwd": str(cwd or self.work), "hook_event_name": "SessionStart"}
        proc = subprocess.run(self.command, cwd=self.root, env=self.env, check=True,
                              capture_output=True, text=True, input=json.dumps(payload), timeout=14)
        self.assertEqual(proc.stderr, "")
        return proc.stdout

    def test_fr3_live_events(self):
        self.git("checkout", "-b", "feature")
        self.assertEqual(self.invoke(), "")
        self.advance()
        outputs = [self.invoke(event) for event in ("startup", "resume", "resume")]
        self.assertEqual(len(set(outputs)), 1)
        data = json.loads(outputs[0])
        self.assertIn("explicit approval", data["hookSpecificOutput"]["additionalContext"])
        self.assertIn("git fetch origin refs/heads/main:refs/heads/main", data["systemMessage"])
        self.assertNotIn("secret", outputs[0])
        self.assertNotIn(str(self.remote), outputs[0])
        self.assertFalse(self.state.exists())
        self.assertEqual(self.git("rev-parse", "main"), self.git("rev-parse", "feature"))
        self.git("remote", "set-url", "origin", "missing")
        self.assertEqual(self.invoke(), "")

    def test_fr9_bash_ascii(self):
        self.env["PYTHONIOENCODING"] = "ascii"
        self.advance()
        text = json.loads(self.invoke())["systemMessage"]
        self.assertTrue(text.isascii())
        self.assertIn("1 commit behind origin/main (git pull --ff-only origin main)", text)
        self.assertEqual(shlex.split(text.split("date +%F > ")[1]), [str(self.state)])
        self.git("branch", "develop")
        self.git("branch", "develop", "main^", cwd=self.remote)
        self.advance("develop")
        self.advance("develop")
        self.git("commit", "--allow-empty", "-m", "local")
        text = json.loads(self.invoke())["systemMessage"]
        self.assertIn("develop is 2 commits behind", text)
        self.assertIn("1 commit ahead", text)
        self.assertNotIn("git pull", text)
        self.assertNotIn("\n", text)

    def test_nfr2_quiet_errors(self):
        self.assertEqual(self.invoke(cwd=self.remote), "")
        self.advance()
        for bad in ("bad", "9999-01-01"):
            self.state.write_text(bad)
            self.assertEqual(self.invoke(), "")
            self.assertEqual(self.state.read_text(), bad)
        self.state.unlink()
        self.env["PATH"] = str(self.root)
        self.assertEqual(self.invoke(), "")
        self.env["PATH"] += ":" + os.environ["PATH"]
        self.git("branch", "dev")
        self.git("branch", "dev", cwd=self.remote)
        self.advance("dev")
        wrapper = self.root / "git"
        for fault in ('*ls-remote*) echo "credentials denied" >&2; exit 128',
                      '*rev-list*heads/main*) echo malformed',
                      '*rev-list*heads/main*) exit 128',
                      '*ls-remote*) sleep 30'):
            wrapper.write_text('#!/bin/sh\ncase "$*" in\n' + fault +
                               ';;\nesac\nexec "$(command -p -v git)" "$@"\n')
            wrapper.chmod(0o700)
            self.assertEqual(self.invoke(), "")
        wrapper.unlink()
        self.assertTrue(self.invoke())
        self.assertFalse(self.state.exists())

    def test_nfr5_probe_timing(self):
        probe = runpy.run_path(str(ROOT / "adapters/claude-code/probe.py"))
        log = self.root / "times"
        rule, = probe["settings"](log)["hooks"]["SessionStart"]
        subprocess.run(shlex.split(rule["hooks"][0]["command"]), input=json.dumps({
            "hook_event_name": "SessionStart", "source": "resume"
        }), env=self.env, text=True, capture_output=True, check=True)
        row = json.loads(log.read_text())
        self.assertEqual(row["source"], "resume")
        self.assertGreater(row["finish"], row["start"])


class ComparisonTests(RepoFixture):
    def test_fr7_no_monitored_heads_never_downloads_default_tip(self):
        self.git("branch", "-m", "main", "topic", cwd=self.remote)
        unrelated = self.advance("topic")
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=self.remote), unrelated)

        def assert_absent():
            with self.assertRaises(subprocess.CalledProcessError):
                self.git("cat-file", "-e", unrelated)

        assert_absent()
        with patch.object(self.repo, "git", wraps=self.repo.git) as calls:
            for _ in range(2):
                calls.reset_mock()
                self.assertIsNone(self.repo.check())
                self.assertEqual(sum(c.args[0] == "fetch" for c in calls.call_args_list), 1)
                assert_absent()
                self.assertEqual(self.git("branch", "-r"), "")

    def test_fr6_mixed(self):
        for name in ("dev", "develop", "master", "feature"):
            self.git("branch", name)
            self.git("branch", name, cwd=self.remote)
            self.advance(name)
        self.git("checkout", "dev")
        self.git("commit", "--allow-empty", "-m", "local")
        self.git("checkout", "feature")
        self.advance("develop")
        warnings = self.repo.check()["warnings"]
        self.assertEqual([(w["branch"], w["ahead"], w["behind"], w["status"]) for w in warnings],
                         [("develop", 0, 2, "free"), ("dev", 1, 1, "diverged"),
                          ("master", 0, 1, "free")])

    def test_fr7_recheck(self):
        self.git("checkout", "-b", "topic")
        def quiet_pair():
            with patch.object(self.repo, "git", wraps=self.repo.git) as calls:
                for _ in range(2):
                    self.assertIsNone(self.repo.check())
                self.assertEqual(sum(c.args[0] == "fetch" for c in calls.call_args_list), 2)
        quiet_pair()
        tip = self.advance()
        first = self.repo.check()
        self.assertEqual(first["warnings"][0]["behind"], 1)
        self.assertEqual(first, self.repo.check())
        self.git("update-ref", "refs/heads/main", tip)
        self.assertIsNone(self.repo.check())
        self.git("branch", "-f", "main", self.git("commit-tree", "main^{tree}", "-p", "main", "-m", "ahead"))
        quiet_pair()
        self.git("branch", "other", cwd=self.remote)
        self.git("symbolic-ref", "HEAD", "refs/heads/other", cwd=self.remote)
        self.git("branch", "-D", "main", cwd=self.remote)
        self.git("branch", "-f", "main", "topic")
        quiet_pair()
        self.assertFalse(self.state.exists())

    def test_fr8_checkout_safety(self):
        self.advance()
        def status():
            return Repository(self.work).check()["warnings"][0]["status"]
        self.assertEqual(status(), "current")
        (self.work / "file").write_text("dirty")
        self.assertEqual(status(), "dirty")
        busy = self.work / ".git" / "CHERRY_PICK_HEAD"
        busy.touch()
        self.assertEqual(status(), "busy")
        busy.unlink()
        self.git("checkout", "-b", "topic")
        self.git("worktree", "add", str(self.root / "elsewhere"), "main")
        self.assertEqual(status(), "elsewhere")

    def test_nfr4_no_feature_or_remote_only(self):
        self.git("branch", "develop", cwd=self.remote)
        self.git("branch", "feature")
        self.git("branch", "feature", cwd=self.remote)
        self.advance("feature")
        self.assertIsNone(self.repo.check())
        self.assertEqual(self.git("branch", "--list", "develop"), "")
        self.assertEqual(self.git("branch", "-r", "--list", "origin/feature"), "")

    def test_nfr2_state_errors(self):
        for value in ("bad", "2023-02-29", "9999-01-01"):
            self.state.write_text(value)
            with self.assertRaises(ValueError):
                self.repo.refresh()
            self.assertEqual(self.state.read_text(), value)
        self.state.chmod(0)
        with self.assertRaises(ValueError):
            self.repo.refresh()
