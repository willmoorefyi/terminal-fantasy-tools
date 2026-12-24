"""The integrate step, dispatcher side (PLAN.md 6): choose a batch, start its child, and when the child is done
return the failures, fast-forward mainline in the user's checkout and close the merged beads."""
import json
import os
import subprocess
import time

import fintake
import fqueue
import fruns
import fstate


def git(repo, *args, check=False):
    p = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    if check and p.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {p.stderr.strip()}")
    return p.returncode, p.stdout.strip()


def eligible(q, beads):
    """Approved beads with no open sign-off gate, oldest approval first."""
    out = []
    for b in beads:
        if fqueue.phase(b) == "approved" and not fqueue.gates(q.show(b["id"]), "open"):
            out.append(b)
    return sorted(out, key=lambda b: (b.get("metadata") or {}).get("approved_at", 0))


def maybe_start(cfg, q, state, in_progress):
    """Start a batch when the trigger of PLAN.md 6 holds; returns a log line or ''."""
    if state.get("batch") or os.path.isdir(os.path.join(cfg["wip"], "verify", ".nightly.lock.d")):
        return ""
    beads = eligible(q, in_progress)
    red = fintake.red_checks(q)
    if red and not os.path.exists(fintake.ignore_file(cfg)):
        # a red nightly: only its fixes merge, each batch also running the red check (PLAN.md 6 "A red nightly")
        beads = [b for b in beads if any(lab.startswith("nightly:") for lab in fqueue.labels(b))]
    if not beads:
        return ""
    verify = sorted({lab.split(":", 1)[1] for b in beads for lab in fqueue.labels(b) if lab.startswith("nightly:")})
    oldest = (beads[0].get("metadata") or {}).get("approved_at", 0)
    if not verify and len(beads) < cfg["batch_min"] and time.time() - oldest < cfg["batch_wait"]:
        return ""
    batch = time.strftime("%Y%m%d-%H%M%S")
    rundir = os.path.join(cfg["factory_dir"], "batches", batch)
    os.makedirs(rundir)
    job = {"batch": batch, "repo": cfg["repo"], "mainline": cfg["mainline"], "int_branch": f"int-{batch}",
           "branches": {b["id"]: b["metadata"]["branch"] for b in beads}, "npm_ci": cfg["npm_ci"],
           "gate": cfg["play_gate"], "gate_limit": cfg["limits"]["batch"] // 4,
           "verify": [cfg["verify_gate"] + [c] for c in verify]}
    with open(os.path.join(rundir, "job.json"), "w") as f:
        json.dump(job, f, indent=1)
    for b in beads:
        q.set_phase(b["id"], "batch", batch)
    state["batch"] = fruns.spawn(cfg, "fint_child.py", rundir, id=batch, beads=[b["id"] for b in beads],
                                 limit=cfg["limits"]["batch"], status="running")
    fstate.save(cfg, state)
    return f"batch {batch}: started with {', '.join(job['branches'])}"


def _rework(q, bid, text):
    q.meta(bid, {"failure": text[:3000]})
    q.reopen(bid)
    q.set_phase(bid, "rework", "returned by a batch")


def _reapprove(q, bid):
    q.set_phase(bid, "approved", "the batch is rebuilt")


def checkout_block(cfg, base):
    """Why the fast-forward cannot happen now, or ''. 'moved' means mainline left the batch base."""
    repo, main = cfg["repo"], cfg["mainline"]
    if git(repo, "rev-parse", main)[1] != base:
        return "moved"
    branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD")[1]
    if branch != main:
        return f"the main checkout is on `{branch}`, not `{main}`"
    dirty = git(repo, "status", "--porcelain")[1]
    if dirty:
        return f"the main checkout is not clean ({len(dirty.splitlines())} changed or untracked files)"
    return ""


def _cleanup(cfg, branches):
    """Delete branches, detaching any factory worktree that has one checked out."""
    repo = cfg["repo"]
    root = os.path.join(repo, ".claude", "worktrees")
    for name in os.listdir(root) if os.path.isdir(root) else []:
        wt = os.path.join(root, name)
        if name.startswith("f-") and git(wt, "rev-parse", "--abbrev-ref", "HEAD")[1] in branches:
            git(wt, "checkout", "-q", "--detach")
    for br in branches:
        git(repo, "branch", "-D", br)


def merge_tools(cfg, bead, branch):
    """After a bead's game change is on mainline: merge its tools-repo branch into the tools repo's main checkout
    (PLAN.md 19). Returns a notice when it cannot, and leaves the branch for the user."""
    repo, main = cfg["tools_repo"], cfg["tools_mainline"]
    if git(repo, "rev-parse", "-q", "--verify", f"refs/heads/{branch}")[0] != 0:
        return ""
    if git(repo, "rev-list", "--count", f"{main}..{branch}")[1] in ("", "0"):
        _cleanup_in(repo, [branch])
        return ""
    touched = git(repo, "diff", "--name-only", f"{main}...{branch}")[1].splitlines()
    why = ""
    if any(p.startswith("factory/") for p in touched):
        why = "it changes factory/ (the factory runs from that code): merge it yourself after reading it"
    elif git(repo, "rev-parse", "--abbrev-ref", "HEAD")[1] != main:
        why = f"the tools checkout is not on `{main}`"
    elif git(repo, "merge", "--no-ff", "--no-edit", "-q", branch)[0] != 0:
        git(repo, "merge", "--abort")
        why = "the merge conflicts with the tools checkout (or with uncommitted work there)"
    if why:
        return f"{bead}: the tools-repo branch `{branch}` is not merged: {why}"
    _cleanup_in(repo, [branch])
    return ""


def _cleanup_in(repo, branches):
    root = os.path.join(repo, ".claude", "worktrees")
    for name in os.listdir(root) if os.path.isdir(root) else []:
        wt = os.path.join(root, name)
        if name.startswith("f-") and git(wt, "rev-parse", "--abbrev-ref", "HEAD")[1] in branches:
            git(wt, "checkout", "-q", "--detach")
    for br in branches:
        git(repo, "branch", "-D", br)


def finish(cfg, q, state):
    """Apply a finished batch (or retry a held fast-forward); returns log lines."""
    batch = state.get("batch")
    if not batch:
        return []
    lines = []
    if batch["status"] == "running":
        res = fruns.reap(batch)
        if res is None:
            return []
        batch["result"] = res
        for bid, text in {**res.get("conflicts", {}), **res.get("failed", {})}.items():
            _rework(q, bid, f"Returned by batch {batch['id']}: {text}")
            lines.append(f"batch {batch['id']}: {bid} returned to its worker")
        if not res.get("merged"):
            for bid in batch["beads"]:              # an error before any merge: nothing is lost, try again later
                if fqueue.phase(q.show(bid)) == "batch":
                    _reapprove(q, bid)
            _cleanup(cfg, [f"int-{batch['id']}"])
            state["batch"] = None
            fstate.save(cfg, state)
            return lines + [f"batch {batch['id']}: nothing to merge ({res.get('error') or res.get('gate')})"]
        batch["status"] = "ff"
        fstate.save(cfg, state)
    res = batch["result"]
    why = checkout_block(cfg, res["base"])
    if why == "moved":
        for bid in res["merged"]:
            _reapprove(q, bid)
        _cleanup(cfg, [f"int-{batch['id']}"])
        state["batch"] = None
        fstate.save(cfg, state)
        return lines + [f"batch {batch['id']}: mainline moved during the batch; it will be rebuilt"]
    if why:
        if batch.get("hold") != why:
            batch["hold"] = why
            fstate.save(cfg, state)
            lines.append(f"batch {batch['id']}: waiting to fast-forward: {why}")
        return lines
    git(cfg["repo"], "merge", "--ff-only", f"int-{batch['id']}", check=True)
    record = {"batch": batch["id"], "beads": res["merged"], "base": res["base"], "head": res.get("head"),
              "seconds": res.get("seconds"), "merged_at": time.strftime("%Y-%m-%d %H:%M:%S"),
              "returned": sorted({**res.get("conflicts", {}), **res.get("failed", {})})}
    with open(os.path.join(batch["rundir"], "batch.json"), "w") as f:
        json.dump(record, f, indent=1)
    branches = [f"int-{batch['id']}"]
    for bid in res["merged"]:
        bead = q.show(bid)
        branch = (bead.get("metadata") or {}).get("branch") or f"f/{bid}"
        branches.append(branch)
        q.bd("close", bid, "--reason", f"merged in batch {batch['id']}", "--force")
        if "tools" in fqueue.tagged(bead, "area:"):
            note = merge_tools(cfg, bid, branch)
            if note:
                lines.append(note)
                state.setdefault("tools_unmerged", []).append(note)
    _cleanup(cfg, branches)
    state["batch"] = None
    state.setdefault("merged", []).append(record)
    state["merged"] = state["merged"][-20:]
    fstate.save(cfg, state)
    return lines + [f"batch {batch['id']}: merged {', '.join(res['merged'])} into {cfg['mainline']}"]
