"""The dispatcher's tick (PLAN.md 4): reap finished runs, apply them, fill free slots. It never waits on a run.

    python3 -I factory/dispatch.py [--dry-run]

F2 scope: the code lane, review, integration, sign-off gates, the page, the audit and the backup. Art and intake
are later phases.
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import fapply      # noqa: E402
import fart        # noqa: E402
import fbranch     # noqa: E402
import fconfig     # noqa: E402
import fhouse      # noqa: E402
import fintake     # noqa: E402
import fintegrate  # noqa: E402
import fpage      # noqa: E402
import fqueue      # noqa: E402
import fruns       # noqa: E402
import fstate      # noqa: E402
import ftools      # noqa: E402


def stop_reason(cfg, q):
    """Why this tick does nothing, or ''. Only the user's pause and a bd mismatch stop the factory (ruling 4)."""
    if fstate.paused(cfg):
        return "paused (factory resume lifts it)"
    v = q.version()
    if v != cfg["bd_version"]:
        return f"bd is {v}, the factory was tested on {cfg['bd_version']}"
    return ""


QUIET = ("the nightly verify is running: no new run or batch starts until it ends (runs already live finish; "
         "PLAN.md 4)")


def quiet_for_nightly(cfg, state):
    """True while the nightly holds its lock: this tick starts no child of any kind (worker, review, triage, art
    director, batch). The hold is logged once when it begins and once when it ends."""
    on = fstate.nightly_running(cfg)
    if on != bool(state.get("nightly_quiet")):
        state["nightly_quiet"] = on
        fstate.save(cfg, state)
        fstate.log(cfg, "nightly: running, new runs and batches are held" if on else "nightly: over, runs start again")
    return on


def reap(cfg, q, state):
    for bid, child in list(state["children"].items()):
        res = fruns.reap(child)
        if res is None:
            continue
        apply = {"reviewer": fapply.reviewer, "art": fart.apply, "triage": fintake.apply}.get(child["kind"], fapply.worker)
        try:
            bead = q.show(bid)
            fails = (bead.get("metadata") or {}).get("auth_fails") or 0
            if res.get("auth") and child.get("before"):
                # the loop guard: the probe says the sign-in is fine, yet this bead's runs keep ending on it
                if fails + 1 >= 3 and (state.get("auth") or {}).get("ok"):
                    res = dict(res, auth=False, error="3 runs in a row ended on a sign-in error while the sign-in "
                               "probe passes: " + res.get("auth_line", ""))
                else:
                    fstate.log(cfg, fstate.auth_failed(cfg, q, bid, child, res))
                    del state["children"][bid]
                    fstate.save(cfg, state)
                    continue
            if fails:                            # any other result ends the run of sign-in failures
                for b in child.get("before") or {bid: 0}:
                    q.meta(b, {"auth_fails": 0})
            # `factory stop` or sleep: a reviewer, triage or art run goes back uncounted (the worker's is in apply)
            line = fstate.interrupted(cfg, q, child) if fstate.was_interrupted(res, child) else apply(q, cfg, bead, res, child)
        except Exception as e:                   # the bead stays held; the next tick tries again
            fstate.log(cfg, f"apply failed for {bid}: {type(e).__name__}: {e}")
            continue
        del state["children"][bid]
        fstate.save(cfg, state)
        fstate.log(cfg, line)


def review(cfg, q, state, in_progress):
    """Start the reviewer on the oldest bead in phase `review` (one reviewer at a time)."""
    if any(c["kind"] == "reviewer" for c in state["children"].values()):
        return
    waiting = [b for b in in_progress if fqueue.phase(b) == "review" and b["id"] not in state["children"]]
    if not waiting:
        return
    bead = sorted(waiting, key=lambda b: (b.get("priority", 2), b.get("updated_at", "")))[0]
    bead["rulings"] = fapply.rulings(q, q.show(bead["id"]))
    state["children"][bead["id"]] = dict(fruns.start(cfg, bead, "review", "", kind="reviewer"),
                                         before={bead["id"]: {"phase": "review", "status": bead.get("status", "in_progress")}})
    fstate.save(cfg, state)
    fstate.log(cfg, f"{bead['id']}: review started")


def candidates(q, cfg, state):
    """Ready code beads the factory may start, re-entries and high priority first. A bead in phase `blocked` is
    one only when every bead it waits on is closed and merged into mainline (`fwait.still_waiting`)."""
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
        if fapply.still_waiting(q, cfg, b):           # blocked, and a bead it waits on is not closed and merged
            continue
        out.append(b)
    out.sort(key=lambda b: (b.get("priority", 2), 0 if fqueue.phase(b) in fqueue.REENTRY else 1, b.get("created_at", "")))
    return out


def fill(cfg, q, state, dry):
    used = {c["slot"] for c in state["children"].values() if c["kind"] == "worker"}
    free = [n for n in range(1, cfg["code_slots"] + 1) if n not in used]
    started = []
    for bead in candidates(q, cfg, state):
        if not free:
            break
        areas = fconfig.held_by(fqueue.tagged(bead, "area:"))
        if any(areas & fconfig.held_by(c.get("areas", [])) for c in state["children"].values()):
            continue
        slot = free.pop(0)
        started.append((bead["id"], slot))
        if dry:
            continue
        ctx = fapply.context(q, cfg, bead)
        before = {bead["id"]: {"phase": fqueue.phase(bead) or "", "status": bead.get("status", "open")}}
        bead["rulings"] = fapply.rulings(q, q.show(bead["id"]))
        base = subprocess.run(["git", "-C", cfg["repo"], "rev-parse", cfg["mainline"]],
                              capture_output=True, text=True).stdout.strip()
        q.hold(bead["id"])
        q.set_phase(bead["id"], "running", f"slot {slot}")
        meta = {"branch": f"f/{bead['id']}"}
        if not (bead.get("metadata") or {}).get("base"):
            meta["base"] = base
        q.meta(bead["id"], meta)
        state["children"][bead["id"]] = dict(fruns.start(cfg, bead, slot, ctx), before=before)
        fstate.save(cfg, state)
        fstate.log(cfg, f"{bead['id']}: started in slot {slot}" + (" (re-entry)" if ctx else ""))
    return started


def tick(cfg, dry=False):
    q = fqueue.Queue(cfg["repo"])
    with fstate.TickLock(cfg) as lock, q.cached():       # one tick reads each queue listing once (fqueue.Queue.cached)
        if not lock.held:
            return "another tick is running"
        why = stop_reason(cfg, q)
        state = fstate.load(cfg)
        if dry:
            if not why and fstate.nightly_running(cfg):
                return QUIET
            held = fstate.auth_held(cfg)     # the file only: a dry run probes nothing
            if held:
                return "; ".join(x for x in (why, fstate.held_line(held)) if x)
            return why or "would start: " + (", ".join(f"{b} in slot {s}" for b, s in fill(cfg, q, state, True)) or "nothing")
        reap(cfg, q, state)                      # finished runs are applied even while paused
        held, alerts = fstate.auth_step(cfg, state)      # also while paused: the hold is noticed and lifted whatever else is on
        for line in fintegrate.finish(cfg, q, state):
            fstate.log(cfg, line)
        notices = fpage.audit(cfg, q, state)
        batch = state.get("batch") or {}
        red = fintake.red_checks(q)
        if red and not os.path.exists(fintake.ignore_file(cfg)):
            notices.append("the nightly is red (" + ", ".join(f"{c}: {b}" for c, b in red.items()) + "): only its fixes merge "
                           "until they pass (`factory resume --ignore-nightly` lifts this)")
        if batch.get("hold"):
            notices.append(f"batch {batch['id']} is ready but cannot fast-forward: {batch['hold']}")
        state.pop("tools_unmerged", None)        # the old list, kept from the batch; ftools reads git every tick
        waiting = ftools.notices(ftools.refresh(cfg, q, state))
        started = []
        if why:
            notices.append("the factory is stopped: " + why)
        else:
            in_progress = q.listing("--status", "in_progress")
            for b in in_progress:
                if fqueue.phase(b) == "approved":
                    line = fapply.signoff(q, b)
                    if line:
                        fstate.log(cfg, line)
            asked = q.open_gates()
            notices += fapply.stuck_waits(q, cfg, q.listing("--status", "open"))
            for b in q.listing("--status", "open"):
                if fqueue.phase(b) == "waiting-user" and (asked is None or b["id"] not in asked):
                    line = fapply.rejected(q, b) or fhouse.answered(q, cfg, b)
                    if line:
                        fstate.log(cfg, line)
            in_progress = q.listing("--status", "in_progress")       # fresh if a sign-off or a rejection wrote above
            for line in fbranch.sweep(cfg, q, state):                # merged branches of closed beads (PLAN.md 25)
                fstate.log(cfg, line)
            quiet = quiet_for_nightly(cfg, state)
            if quiet:
                notices.append(QUIET)
            quiet = quiet or bool(held)          # the sign-in hold skips the same five starts (AUTH_EXPIRY_PLAN.md 4.3)
            if not quiet:
                review(cfg, q, state, in_progress)
                line = fintegrate.maybe_start(cfg, q, state, in_progress)
                if line:
                    fstate.log(cfg, line)
            # the steps that start no child run in the quiet hold too; the starts (triage, the art director) do not
            for line in [*fintake.nightly(cfg, q, state), *fintake.answered(q),
                         "" if quiet else fintake.maybe_start(cfg, q, state), fart.resume_if_answered(cfg, q),
                         "" if quiet else fart.maybe_start(cfg, q, state)]:
                if line:
                    fstate.log(cfg, line)
            started = [] if quiet else fill(cfg, q, state, False)
            line = fpage.backup(cfg, q, state)
            if line:
                fstate.log(cfg, line)
        items = fpage.build(cfg, q, state, notices)
        fpage.notify(cfg, state, items, notices + waiting, alerts)
        fstate.save(cfg, state)
        if held:
            return "; ".join(x for x in (why, fstate.held_line(held)) if x)
        if not why and state.get("nightly_quiet"):
            return QUIET
        return why or "started: " + (", ".join(f"{b} in slot {s}" for b, s in started) or "nothing")


if __name__ == "__main__":
    print(tick(fconfig.load(), dry="--dry-run" in sys.argv))
