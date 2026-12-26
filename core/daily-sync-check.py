"""Agent-independent shared-branch checks for POSIX Git worktrees."""
from datetime import date
import os
from pathlib import Path
import re
import signal
import stat
import subprocess
import time


BRANCHES = ("develop", "dev", "main", "master")
STATE = "claude-daily-sync-check"


def due(path):
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        return True
    if not stat.S_ISREG(mode) or not mode & 0o444:
        raise ValueError("Invalid state file")
    with path.open("rb") as stream:
        raw = stream.read(12)
    if not re.fullmatch(rb"[0-9]{4}-[0-9]{2}-[0-9]{2}\n?", raw):
        raise ValueError("Invalid date")
    saved = date.fromisoformat(raw.decode("ascii").rstrip("\n"))
    today = date.today()
    if saved > today:
        raise ValueError("Future date")
    return saved < today


class Repository:
    def __init__(self, cwd):
        self.deadline = time.monotonic() + 12
        self.cwd = cwd
        self.env = {k: v for k, v in os.environ.items()
                    if not k.startswith("GIT_") or k in ("GIT_ALLOW_PROTOCOL", "GIT_CONFIG_NOSYSTEM")}
        self.env.update(GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never",
                        GIT_ASKPASS="/bin/false", SSH_ASKPASS="/bin/false",
                        GIT_SSH_COMMAND="ssh -o BatchMode=yes", SSH_ASKPASS_REQUIRE="never",
                        GIT_OPTIONAL_LOCKS="0", GIT_NO_REPLACE_OBJECTS="1",
                        GIT_NO_LAZY_FETCH="1", LC_ALL="C")

    def git(self, *args, absent=False):
        limit = min(self.deadline, time.monotonic() + (5 if args[0] == "fetch" else 3))
        if limit <= time.monotonic():
            raise TimeoutError
        command = ["git", "-c", "core.hooksPath=/dev/null", "-c", "core.fsmonitor=false",
                   "-c", "credential.interactive=false"]
        proc = subprocess.Popen(command + list(args), cwd=self.cwd, env=self.env,
                                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, start_new_session=True)
        try:
            data, _ = proc.communicate(timeout=max(0, limit - time.monotonic()))
        except BaseException:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.stdout.close()
            proc.wait(timeout=1)
            raise
        if absent and proc.returncode == 1 and not data:
            return None
        if proc.returncode or time.monotonic() > limit:
            raise RuntimeError("Git failed")
        return data.decode("utf-8").removesuffix("\n")

    def refresh(self):
        if self.git("rev-parse", "--is-inside-work-tree") != "true":
            return None
        common = self.git("rev-parse", "--path-format=absolute", "--git-common-dir")
        if not os.path.isabs(common) or not common.isprintable():
            raise ValueError("Invalid common directory")
        self.state = Path(common) / STATE
        if not due(self.state):
            return None
        remotes = self.git("remote").splitlines()
        if not remotes:
            return None
        remote = "origin" if "origin" in remotes else remotes[0]
        if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.+-]*", remote):
            return None
        url = self.git("remote", "get-url", remote)
        if not url or not url.isprintable() or "::" in url:
            return None
        if "://" in url and url.partition("://")[0] not in {"file", "ssh", "git", "https", "http"}:
            return None
        for option in ("uploadpack", "mirror", "vcs"):
            if self.git("config", "--get", f"remote.{remote}.{option}", absent=True) is not None:
                return None
        if self.git("config", "--get", "extensions.partialClone", absent=True) is not None:
            return None
        if self.git("config", "--get-regexp", r"^remote\..*\.promisor$", absent=True) is not None:
            return None
        targets = {f"refs/heads/{name}": name for name in BRANCHES}
        present = set()
        for row in self.git("ls-remote", "--heads", "--", remote, *targets).splitlines():
            oid, ref = row.split("\t")
            if not re.fullmatch(r"(?:[a-f0-9]{40}|[a-f0-9]{64})", oid):
                raise ValueError("Invalid object ID")
            if ref in targets:
                present.add(targets[ref])
        specs = []
        for name in BRANCHES:
            if name in present:
                dest = f"refs/remotes/{remote}/{name}"
                if self.git("symbolic-ref", "-q", dest, absent=True) is not None:
                    return None
                specs.append(f"+refs/heads/{name}:{dest}")
        # A negative-only refspec avoids requesting the default branch or
        # activating configured mappings. Dry-run alone can download objects.
        self.git("fetch", "--atomic", "--no-tags", "--no-prune", "--no-prune-tags",
                 "--no-recurse-submodules", "--no-write-fetch-head", "--no-auto-maintenance",
                 "--refmap=", *([] if specs else ["--dry-run"]), "--", remote,
                 *(specs or ["^refs/heads/*"]))
        return remote, present


    def safety(self, remote, local, tracking):
        if self.git("rev-parse", "--is-shallow-repository") != "false":
            return "uncertain"
        if self.git("merge-base", "--is-ancestor", local, tracking, absent=True) is None:
            return "uncertain"
        mappings = self.git("config", "--get-all", f"remote.{remote}.fetch", absent=True)
        if mappings not in (None, f"+refs/heads/*:refs/remotes/{remote}/*"):
            return "custom"
        here = self.git("symbolic-ref", "-q", "HEAD", absent=True) == local
        listing = self.git("worktree", "list", "--porcelain", "-z")
        if not listing.startswith("worktree ") or not listing.endswith("\0\0"):
            raise ValueError("Invalid worktree list")
        count = listing.split("\0").count("branch " + local)
        if count > int(here):
            return "elsewhere"
        if here and count != 1:
            return "uncertain"
        # A rebase can temporarily detach HEAD from a checked-out branch.
        for entry in listing.rstrip("\0").split("\0\0"):
            path = entry.split("\0", 1)[0].removeprefix("worktree ")
            gitdir = Path(self.git("-C", path, "rev-parse", "--absolute-git-dir"))
            for name in ("rebase-apply", "rebase-merge", "MERGE_HEAD", "CHERRY_PICK_HEAD",
                         "REVERT_HEAD", "BISECT_START", "sequencer", "index.lock"):
                if (gitdir / name).exists():
                    return "busy"
        if not here:
            return "free"
        if self.git("status", "--porcelain", "--untracked-files=normal", "--ignore-submodules=none"):
            return "dirty"
        return "current"

    def check(self):
        fresh = self.refresh()
        if not fresh:
            return None
        remote, present = fresh
        warnings = []
        for name in BRANCHES:
            local = f"refs/heads/{name}"
            tracking = f"refs/remotes/{remote}/{name}"
            if name not in present or self.git("show-ref", "--verify", "--quiet", local,
                                               absent=True) is None:
                continue
            counts = self.git("rev-list", "--left-right", "--count", f"{local}...{tracking}", "--")
            if not re.fullmatch(r"[0-9]+\s+[0-9]+", counts):
                raise ValueError("Invalid counts")
            ahead, behind = map(int, counts.split())
            if behind:
                status = "diverged" if ahead else self.safety(remote, local, tracking)
                warnings.append(dict(branch=name, ahead=ahead, behind=behind, status=status))
        if warnings:
            return dict(remote=remote, state=str(self.state), warnings=warnings)
        return None
