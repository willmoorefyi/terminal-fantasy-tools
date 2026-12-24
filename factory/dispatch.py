"""The dispatcher's tick (PLAN.md 4): reap finished runs, apply them, fill free slots. It never waits on a run.

    python3 -I factory/dispatch.py [--dry-run]

F1 scope: the code lane with its slots. Review, integration, art and intake are later phases.
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import fapply      # noqa: E402
import fconfig     # noqa: E402
import fqueue      # noqa: E402
import fruns       # noqa: E402
import fstate      # noqa: E402


def stop_reason(cfg, q):
    """Why this tick does nothing, or ''. Only the user's pause and a bd mismatch stop the factory (ruling 4)."""
    if fstate.paused(cfg):
        return "paused (factory resume lifts it)"
    v = q.version()
    if v != cfg["bd_version"]:
        return f"bd is {v}, the factory was tested on {cfg['bd_version']}"
    return ""


def reap(cfg, q, state):
    for bid, child in list(state["children"].items()):
        res = fruns.reap(child)
        if res is None:
            continue
        try:
            line = fapply.worker(q, cfg, q.show(bid), res, child)
        except Exception as e:                   # the bead stays held; the next tick tries again
            fstate.log(cfg, f"apply failed for {bid}: {type(e).__name__}: {e}")
            continue
        del state["children"][bid]
        fstate.save(cfg, state)
        fstate.log(cfg, line)


def candidates(q, state):
    """Ready code beads the factory may start, re-entries and high priority first."""
    held = set()
    for child in state["children"].values():
        held |= fconfig.held_by(child.get("areas", []))
    for b in q.listing("--status", "in_progress", "--label", "user-claim"):
        held |= fconfig.held_by(fqueue.tagged(b, "area:"))
    out = []
    for b in q.ready():
        labs = fqueue.labels(b)
        if "lane:code" not in labs or "user-claim" in labs or not b.get("acceptance_criteria"):
            continue
        if b["id"] in state["children"] or fconfig.held_by(fqueue.tagged(b, "area:")) & held:
            continue
        out.append(b)
    out.sort(key=lambda b: (b.get("priority", 2), 0 if fqueue.phase(b) in fqueue.REENTRY else 1, b.get("created_at", "")))
    return out


def fill(cfg, q, state, dry):
    used = {c["slot"] for c in state["children"].values() if c["kind"] == "worker"}
    free = [n for n in range(1, cfg["code_slots"] + 1) if n not in used]
    started = []
    for bead in candidates(q, state):
        if not free:
            break
        areas = fconfig.held_by(fqueue.tagged(bead, "area:"))
        if any(areas & fconfig.held_by(c.get("areas", [])) for c in state["children"].values()):
            continue
        slot = free.pop(0)
        started.append((bead["id"], slot))
        if dry:
            continue
        ctx = fapply.context(q, bead)
        base = subprocess.run(["git", "-C", cfg["repo"], "rev-parse", cfg["mainline"]],
                              capture_output=True, text=True).stdout.strip()
        q.hold(bead["id"])
        q.set_phase(bead["id"], "running", f"slot {slot}")
        meta = {"branch": f"f/{bead['id']}"}
        if not (bead.get("metadata") or {}).get("base"):
            meta["base"] = base
        q.meta(bead["id"], meta)
        state["children"][bead["id"]] = fruns.start(cfg, bead, slot, ctx)
        fstate.save(cfg, state)
        fstate.log(cfg, f"{bead['id']}: started in slot {slot}" + (" (re-entry)" if ctx else ""))
    return started


def tick(cfg, dry=False):
    q = fqueue.Queue(cfg["repo"])
    with fstate.TickLock(cfg) as lock:
        if not lock.held:
            return "another tick is running"
        why = stop_reason(cfg, q)
        state = fstate.load(cfg)
        if not dry:
            reap(cfg, q, state)                  # finished runs are applied even while paused
        if why:
            return why
        started = fill(cfg, q, state, dry)
        return ("would start: " if dry else "started: ") + (", ".join(f"{b} in slot {s}" for b, s in started) or "nothing")


if __name__ == "__main__":
    print(tick(fconfig.load(), dry="--dry-run" in sys.argv))
