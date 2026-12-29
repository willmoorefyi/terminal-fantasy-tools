"""State that is not in beads: the live children, the tick lock, the pause file (PLAN.md 4). Disposable."""
import json
import os
import subprocess
import time


def _path(cfg):
    return os.path.join(cfg["factory_dir"], "state.json")


def load(cfg):
    try:
        with open(_path(cfg)) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"children": {}}


def save(cfg, state):
    os.makedirs(cfg["factory_dir"], exist_ok=True)
    tmp = _path(cfg) + ".tmp"
    with open(tmp, "w") as f:
        json.dump(state, f, indent=1)
    os.replace(tmp, _path(cfg))


def alive(pid):
    """Is the process running? A zombie of our own (a child this process started and has not waited for) is not."""
    try:
        if os.waitpid(pid, os.WNOHANG)[0] == pid:
            return False
    except ChildProcessError:
        pass                                  # not our child: the usual case, a child of an earlier tick
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def paused(cfg):
    return os.path.exists(os.path.join(cfg["factory_dir"], "PAUSE"))


def set_paused(cfg, on, why=""):
    p = os.path.join(cfg["factory_dir"], "PAUSE")
    os.makedirs(cfg["factory_dir"], exist_ok=True)
    if on:
        with open(p, "w") as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {why}\n")
    elif os.path.exists(p):
        os.remove(p)


def nightly_running(cfg):
    """Is the nightly `npm run verify` running? Its lock `$TF_WIP_DIR/verify/.nightly.lock.d` exists and the pid in
    it is alive. A lock with no pid file counts as held (the nightly writes the pid just after the mkdir); a lock
    whose holder is dead (the nightly was killed before its trap ran) does not, so it cannot stop the factory."""
    lock = os.path.join(cfg["wip"], "verify", ".nightly.lock.d")
    if not os.path.isdir(lock):
        return False
    try:
        with open(os.path.join(lock, "pid")) as f:
            pid = int(f.read().strip())
    except (FileNotFoundError, ValueError):
        return True
    return alive(pid)


class TickLock:
    """mkdir lock with a pid, as the nightly's: a second tick exits, a dead holder is taken over."""

    def __init__(self, cfg):
        self.dir = os.path.join(cfg["factory_dir"], ".tick.lock.d")
        self.held = False

    def __enter__(self):
        os.makedirs(os.path.dirname(self.dir), exist_ok=True)
        for _ in range(2):
            try:
                os.mkdir(self.dir)
                with open(os.path.join(self.dir, "pid"), "w") as f:
                    f.write(str(os.getpid()))
                self.held = True
                return self
            except FileExistsError:
                try:
                    with open(os.path.join(self.dir, "pid")) as f:
                        pid = int(f.read().strip())
                except (FileNotFoundError, ValueError):
                    pid = 0
                if pid and alive(pid):
                    return self
                _rm(self.dir)
        return self

    def __exit__(self, *exc):
        if self.held:
            _rm(self.dir)


def _rm(d):
    for name in os.listdir(d) if os.path.isdir(d) else []:
        os.remove(os.path.join(d, name))
    if os.path.isdir(d):
        os.rmdir(d)


def log(cfg, text):
    os.makedirs(cfg["factory_dir"], exist_ok=True)
    with open(os.path.join(cfg["factory_dir"], "factory.log"), "a") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {text}\n")


# ---- the sign-in (AUTH_EXPIRY_PLAN.md): a hold the factory sets and lifts by itself, separate from the user's pause

def _auth_path(cfg):
    return os.path.join(cfg["factory_dir"], "AUTH")


def auth_held(cfg):
    """The hold: {"since": epoch seconds, "line": cause, "alerted": bool}, or None."""
    try:
        with open(_auth_path(cfg)) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def _auth_write(cfg, held):
    os.makedirs(cfg["factory_dir"], exist_ok=True)
    with open(_auth_path(cfg), "w") as f:
        json.dump(held, f)


def auth_set(cfg, line):
    """Set the hold unless it is set (a second cause in the same hold changes nothing: its time is fixed)."""
    if auth_held(cfg):
        return False
    _auth_write(cfg, {"since": time.time(), "line": line[:400], "alerted": False})
    log(cfg, f"held: the sign-in expired ({line[:200]}); no run starts until it is back")
    return True


def auth_clear(cfg):
    if os.path.exists(_auth_path(cfg)):
        os.remove(_auth_path(cfg))
        return True
    return False


def held_line(held):
    return (f"held: the sign-in expired at {time.strftime('%H:%M', time.localtime(held['since']))}. "
            "Run mwinit; the factory goes on by itself.")


def auth_probe(cfg):
    """Would a run start now? Every command of cfg["auth_probe"] must exit 0. Returns (ok, what failed)."""
    for cmd in cfg.get("auth_probe") or []:
        try:
            p = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                               text=True, timeout=20)
            if p.returncode != 0:
                return False, f"{' '.join(cmd)}: exit {p.returncode}: {p.stderr.strip()[-300:]}"
        except (OSError, subprocess.TimeoutExpired) as e:
            return False, f"{' '.join(cmd)}: {type(e).__name__}: {e}"
    return True, ""


def auth_step(cfg, state):
    """The tick's probe step: lift the hold when the sign-in is back, set it when it is gone. Returns (the hold or
    None, alerts to notify once)."""
    alerts = []
    auth = state.get("auth") or {"ok": False, "at": 0, "out": ""}
    if cfg.get("auth_probe") and time.time() - auth["at"] >= cfg.get("auth_probe_every", 0):
        ok, out = auth_probe(cfg)
        state["auth"] = {"ok": ok, "at": time.time(), "out": out}
        held = auth_held(cfg)
        if held and ok:
            auth_clear(cfg)
            log(cfg, f"the sign-in is back after {int((time.time() - held['since']) / 60)} min; runs start again")
            if held.get("alerted"):
                alerts.append("Factory running again: the sign-in is back.")
        elif not held and not ok:
            auth_set(cfg, "probe: " + out)
    held = auth_held(cfg)
    if held:
        alerts.append(f"Factory held: the sign-in expired at {time.strftime('%H:%M', time.localtime(held['since']))}. Run mwinit.")
        if not held.get("alerted"):
            _auth_write(cfg, dict(held, alerted=True))
    return held, alerts


def _restore(q, b, was, why):
    """Put a bead a run held back where it was before the run: its status and its phase (or none)."""
    full = q.show(b)
    if was["status"] == "open":
        q.reopen(b)
    if was["phase"]:
        if was["phase"] not in [lab.split(":", 1)[1] for lab in (full.get("labels") or []) if lab.startswith("phase:")]:
            q.set_phase(b, was["phase"], why)
    else:
        for lab in full.get("labels") or []:
            if lab.startswith("phase:"):
                q.bd("update", b, "--remove-label", lab)


def _free_browser(cfg, child):
    if child["kind"] == "art":
        import fart                              # here, not at the top: fart imports this module
        fart.release(cfg)


def auth_failed(cfg, q, bid, child, res):
    """A run that ended on the sign-in: every bead it held goes back where it was, nothing is counted, nobody is
    asked, and the hold is set. Returns the log line."""
    when = time.strftime("%H:%M")
    for b, was in child["before"].items():
        n = ((q.show(b).get("metadata") or {}).get("auth_fails") or 0) + 1
        meta = {"auth_fails": n, "run": child["rundir"]}
        if child["kind"] == "worker":
            meta["auth_note"] = (f"The last run was cut off at {when} because the sign-in expired. Its commits on the "
                                 "branch are kept; anything it had not committed is gone. Go on from the branch.")
        q.meta(b, meta)
        _restore(q, b, was, "the sign-in expired")
    _free_browser(cfg, child)
    auth_set(cfg, res.get("auth_line") or "a run ended on the sign-in")
    return f"{', '.join(child['before'])}: the sign-in expired; not counted"


def was_interrupted(res, child):
    """True for a reviewer, triage or art run that `factory stop` or the Mac's sleep (exit 144) ended before it
    reported (PLAN.md 3.2 "Run limits"). A run that had already reported is applied as usual: nothing is lost by
    it. A worker's run has its own branch of `fapply.worker`, which sends it to `rework`."""
    return (child["kind"] != "worker" and bool(child.get("before")) and not res.get("structured")
            and (res.get("exit") == 144 or bool(child.get("stopped"))))


def interrupted(cfg, q, child):
    """A reviewer, triage or art run ended by `factory stop` or by sleep: every bead it held goes back where it
    was, nothing is counted and nobody is asked; the browser is freed. Returns the log line."""
    for b, was in child["before"].items():
        q.meta(b, {"run": child["rundir"]})
        _restore(q, b, was, "interrupted")
    _free_browser(cfg, child)
    return f"{', '.join(child['before'])}: the {child['kind']} run was interrupted (sleep or stop); not counted"
