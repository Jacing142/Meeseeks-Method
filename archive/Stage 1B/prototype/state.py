"""Local run records and a small Git repository for the approved definition."""

from contextlib import contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import NamedTemporaryFile
from uuid import uuid4

from .task import ROOT

RULES = "creation/rules.json"
DECISIONS = "decisions.json"
ID_PATTERN = re.compile(r"[0-9a-f]{32}")


def uid():
    return uuid4().hex


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            json.dump(value, f, indent=2, ensure_ascii=True, allow_nan=False)
            f.write("\n")
            f.close()
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)


class State:
    def __init__(self, path):
        self.path = Path(path).resolve()
        self.registry = self.path / "registry"

    def git(self, *args):
        # The runtime registry must never inherit a caller's repository or index.
        env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        response = subprocess.run(
            ["git", "-C", str(self.registry), *args], env=env, text=True, encoding="utf-8",
            capture_output=True, timeout=30, check=False,
        )
        if response.returncode:
            raise ValueError(f"registry Git operation {args[0]} failed: {response.stderr.strip()}")
        return response.stdout.strip()

    def init(self, config):
        if not self.path.parent.is_dir():
            raise ValueError("create the state directory's parent first")
        try:
            self.path.mkdir()
        except FileExistsError as exc:
            raise ValueError("choose a new directory for this experiment") from exc
        self.registry.mkdir()
        self.git("init", "--quiet", "--template=", "--initial-branch=approved")
        self.git("config", "user.name", "Meeseeks Stage 1B local registry")
        self.git("config", "user.email", "stage1b@local.invalid")
        self.git("config", "commit.gpgsign", "false")
        self.git("config", "core.hooksPath", ".git/no-hooks")
        write_json(self.registry / RULES, read_json(ROOT / RULES))
        write_json(self.registry / DECISIONS, [])
        self._commit("Seed approved creation rules")
        write_json(self.path / "config.json", config)

    @property
    def config(self):
        path = self.path / "config.json"
        if not path.is_file():
            raise ValueError("state is not initialised here")
        return read_json(path)

    def head(self):
        if not (self.registry / ".git").is_dir() or not (self.path / "config.json").is_file():
            raise ValueError("state is not initialised here")
        return self.git("rev-parse", "HEAD")

    def version(self, head):
        # Decision-only commits leave the creation version intact.
        return self.git("log", "-1", "--format=%H", head, "--", RULES)

    def versions(self):
        return self.git("log", "--format=%H %s", self.head(), "--", RULES).splitlines()

    def rules(self, version):
        return json.loads(self.git("show", f"{version}:{RULES}"))

    def decisions(self, head):
        return json.loads(self.git("show", f"{head}:{DECISIONS}"))

    @contextmanager
    def review_lock(self):
        lock = self.path / ".review-lock"
        try:
            lock.mkdir()
        except FileExistsError as exc:
            raise ValueError("a review is in progress or left a stale .review-lock") from exc
        try:
            yield
        finally:
            lock.rmdir()

    def record_decision(self, head, event, new_rules=None):
        """Called under review_lock. Readers see both files through the same HEAD."""
        ledger = self.decisions(head)
        event["recorded_at"] = now()
        ledger.append(event)
        write_json(self.registry / DECISIONS, ledger)
        if new_rules is None:
            new_rules = self.rules(self.version(head))
        write_json(self.registry / RULES, new_rules)
        self._commit(f"{event['decision']} {event['candidate']}")
        return self.head()

    def _commit(self, message):
        self.git("add", "--", RULES, DECISIONS)
        self.git("commit", "--quiet", "-m", message, "--", RULES, DECISIONS)

    def put(self, collection, identifier, data):
        self._check_id(identifier)
        write_json(self.path / collection / f"{identifier}.json", data)

    def get(self, collection, identifier):
        self._check_id(identifier)
        path = self.path / collection / f"{identifier}.json"
        if not path.is_file():
            raise ValueError(f"unknown {collection} record {identifier}")
        return read_json(path)

    def list(self, collection):
        return [read_json(path) for path in sorted((self.path / collection).glob("*.json"))]

    def contributions(self, collection):
        records = []
        for record in self.list(collection):
            run = self.get("runs", record["run_id"])
            if "finished_at" in run and run["reflection"].get("collection") == collection:
                records.append(record)
        return records

    @staticmethod
    def _check_id(identifier):
        if not isinstance(identifier, str) or not ID_PATTERN.fullmatch(identifier):
            raise ValueError("expected a full local record ID")
