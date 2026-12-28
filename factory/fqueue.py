"""Queue access: a thin wrapper over the `bd` CLI (PLAN.md 3). Every write names its actor."""
import contextlib
import copy
import json
import os
import re
import subprocess

REENTRY = ("rework", "waiting-user", "blocked", "deferred")
# `bd` commands that leave every bead as it was: they keep the tick's read cache. Any other command drops it.
KEEPS_CACHE = ("list", "ready", "show", "version", "history", "backup", "config")


class QueueError(RuntimeError):
    pass


class Queue:
    def __init__(self, repo, actor="factory"):
        self.repo = repo
        self.actor = actor
        self._cache = None                       # the reads of one tick, by command; None outside `cached()`

    @contextlib.contextmanager
    def cached(self):
        """For the length of the `with` (one tick, under the TickLock), `listing`, `ready`, `open_gates` and
        `version` are read from `bd` once per set of arguments; a write through this Queue drops every entry, so
        a read after it is fresh. A write by another process (the CLI, the site) is seen by the next tick's reads.
        Outside the `with` nothing is kept: the tests and the `factory` CLI hold a Queue across ticks."""
        if self._cache is not None:              # nested: the outer `with` owns the cache
            yield self
            return
        self._cache = {}
        try:
            yield self
        finally:
            self._cache = None

    def _read(self, key, fetch):
        if self._cache is None:
            return fetch()
        if key not in self._cache:
            self._cache[key] = fetch()
        return copy.deepcopy(self._cache[key])   # a caller may change its rows

    def _drop_on_write(self, args):
        if self._cache and (not args or args[0] not in KEEPS_CACHE):
            self._cache.clear()

    def _run(self, args, check):
        self._drop_on_write(args)
        env = dict(os.environ, BEADS_ACTOR=self.actor, BD_NON_INTERACTIVE="1")
        p = subprocess.run(["bd", "-C", self.repo, *args], capture_output=True, text=True, env=env, timeout=120)
        if check and p.returncode != 0:
            raise QueueError(f"bd {' '.join(args)}: exit {p.returncode}: {p.stderr.strip() or p.stdout.strip()}")
        return p.stdout

    def bd(self, *args, check=True) -> str:
        return self._run(args, check)

    def bdj(self, *args):
        out = self._run([*args, "--json"], True)
        try:
            return json.loads(out, strict=False) if out.strip() else []
        except json.JSONDecodeError as e:
            raise QueueError(f"bd {' '.join(args)}: output is not JSON: {e}") from e

    # reads
    def version(self):
        def fetch():
            m = re.search(r"(\d+)\.(\d+)\.\d+", self.bd("version"))
            return f"{m.group(1)}.{m.group(2)}" if m else "?"
        return self._read(("version",), fetch)

    def ready(self):
        return self._read(("ready",), lambda: [b for b in self.bdj("ready", "--limit", "0")
                                               if b.get("issue_type") not in ("gate", "event")])

    def show(self, bead_id):
        d = self.bdj("show", bead_id)
        return d[0] if isinstance(d, list) else d

    def open_gates(self):
        """Open human gates by the bead each blocks, from one read; None when a gate does not name its bead
        (the caller then reads bead by bead)."""
        def fetch():
            out = {}
            for g in self.listing("--type", "gate", "--status", "open"):
                m = re.match(r"Ad-hoc gate blocking (\S+)", g.get("description") or "")
                if not m:
                    return None
                out.setdefault(m.group(1), []).append(g)
            return out
        return self._read(("open_gates",), fetch)

    def listing(self, *filters):
        return self._read(("list", *filters), lambda: self.bdj("list", "--limit", "0", *filters))

    # writes (the dispatcher's, PLAN.md 3.2)
    def hold(self, bead_id):
        self.bd("update", bead_id, "--status", "in_progress", "-a", self.actor)

    def reopen(self, bead_id):
        self.bd("update", bead_id, "--status", "open", "-a", "")

    def set_phase(self, bead_id, phase, reason=""):
        self.bd("set-state", bead_id, f"phase={phase}", "--reason", reason or phase)

    def meta(self, bead_id, values):
        self.bd("update", bead_id, "--metadata", json.dumps(values))

    def create(self, title, description, acceptance="", labels=(), priority=4, deps=(), metadata=None, kind="task"):
        args = ["create", title, "-d", description or title, "-t", kind, "-p", str(priority), "--silent"]
        if acceptance:
            args += ["--acceptance", acceptance]
        if labels:
            args += ["-l", ",".join(labels)]
        if deps:
            args += ["--deps", ",".join(deps)]
        if metadata:
            args += ["--metadata", json.dumps(metadata)]
        return self.bd(*args).strip().splitlines()[-1].strip()

    def gate(self, bead_id, reason):
        out = self.bdj("gate", "create", "--type=human", "--blocks", bead_id, "--reason", reason)
        return out["id"]

    def resolve_gate(self, gate_id, reason):
        self.bd("gate", "resolve", gate_id, "--reason", reason)

    def dep_add(self, bead_id, blocker_id):
        """Make `blocker_id` block `bead_id`. `bd` refuses a second link between a pair, so a link of another type
        (a bead waiting on the bead it was `discovered-from`; `metadata.parent` still names it) is replaced."""
        try:
            self.bd("dep", "add", bead_id, blocker_id)
        except QueueError as e:
            if "already exists with type" not in str(e):
                raise
            self.bd("dep", "remove", bead_id, blocker_id)
            self.bd("dep", "add", bead_id, blocker_id)

    def close(self, bead_id, reason):
        self.bd("close", bead_id, "--reason", reason)


def labels(bead):
    return bead.get("labels") or []


def phase(bead):
    for lab in labels(bead):
        if lab.startswith("phase:"):
            return lab[6:]
    return ""


def tagged(bead, prefix):
    return [lab[len(prefix):] for lab in labels(bead) if lab.startswith(prefix)]


def still_waiting(q, bead):
    """The beads a `blocked` bead waits on (`metadata.waits_on`, written when it was parked) that are not closed.
    The factory closes a bead when its branch is merged, so closed is also merged. A bead in `bd ready` with one
    of these open is not run: `bd ready` is not trusted alone (the six runs of tf-0qa3, 2026-12-28)."""
    if phase(bead) != "blocked":
        return []
    out = []
    for bid in (bead.get("metadata") or {}).get("waits_on") or []:
        try:
            if q.show(bid).get("status") != "closed":
                out.append(bid)
        except QueueError:
            continue                              # the bead is gone: nothing to wait for
    return out


def gates(bead, status):
    """The bead's gates in a status (`open` / `closed`), oldest first; `bead` is a `show` row."""
    rows = [d for d in bead.get("dependencies") or [] if d.get("issue_type") == "gate" and d.get("status") == status]
    return sorted(rows, key=lambda d: d.get("updated_at", ""))
