"""State that is not in beads: the live children, the tick lock, the pause file (PLAN.md 4). Disposable."""
import json
import os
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
