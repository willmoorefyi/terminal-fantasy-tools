"""Queue access: a thin wrapper over the `bd` CLI (PLAN.md 3). Every write names its actor."""
import json
import os
import re
import subprocess

REENTRY = ("rework", "waiting-user", "blocked", "deferred")


class QueueError(RuntimeError):
    pass


class Queue:
    def __init__(self, repo, actor="factory"):
        self.repo = repo
        self.actor = actor

    def _run(self, args, check):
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
        m = re.search(r"(\d+)\.(\d+)\.\d+", self.bd("version"))
        return f"{m.group(1)}.{m.group(2)}" if m else "?"

    def ready(self):
        return [b for b in self.bdj("ready", "--limit", "0") if b.get("issue_type") not in ("gate", "event")]

    def show(self, bead_id):
        d = self.bdj("show", bead_id)
        return d[0] if isinstance(d, list) else d

    def open_gates(self):
        """Open human gates by the bead each blocks, from one read; None when a gate does not name its bead
        (the caller then reads bead by bead)."""
        out = {}
        for g in self.bdj("list", "--type", "gate", "--status", "open", "--limit", "0"):
            m = re.match(r"Ad-hoc gate blocking (\S+)", g.get("description") or "")
            if not m:
                return None
            out.setdefault(m.group(1), []).append(g)
        return out

    def listing(self, *filters):
        return self.bdj("list", "--limit", "0", *filters)

    # writes (the dispatcher's, PLAN.md 3.2)
    def hold(self, bead_id):
        self.bd("update", bead_id, "--status", "in_progress", "-a", self.actor)

    def reopen(self, bead_id):
        self.bd("update", bead_id, "--status", "open", "-a", "")

    def set_phase(self, bead_id, phase, reason=""):
        self.bd("set-state", bead_id, f"phase={phase}", "--reason", reason or phase)

    def meta(self, bead_id, values):
        self.bd("update", bead_id, "--metadata", json.dumps(values))

    def create(self, title, description, acceptance="", labels=(), priority=2, deps=(), metadata=None, kind="task"):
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


def gates(bead, status):
    """The bead's gates in a status (`open` / `closed`), oldest first; `bead` is a `show` row."""
    rows = [d for d in bead.get("dependencies") or [] if d.get("issue_type") == "gate" and d.get("status") == status]
    return sorted(rows, key=lambda d: d.get("updated_at", ""))
