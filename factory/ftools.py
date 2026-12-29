"""Tools-repo branches of merged beads that are not in the tools mainline (PLAN.md 24).

A bead whose game change merged is closed even when its tools branch was left for the user (a change under
factory/ is merged by hand: the factory never rewrites itself). Until that merge the bead's change is not in
force. This module reads the state from git on every tick, so the page names the branch until it is an ancestor
of the tools mainline and drops it by itself after the merge. It merges nothing.
"""
import datetime
import subprocess
import time

import fqueue

MERGED = "merged in batch"                    # how fintegrate.finish begins the close reason of a merged bead
FACTORY_WHY = "it changes factory/ (the factory runs from that code): merge it yourself after reading it"
OTHER_WHY = "the merge at its batch was not possible (the tools checkout was not on the mainline, or it conflicted)"


def _git(repo, *args):
    p = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else ""


def _epoch(iso, fallback):
    try:
        return datetime.datetime.fromisoformat((iso or "").replace("Z", "+00:00")).timestamp()
    except ValueError:
        return fallback


def age(seconds):
    seconds = max(0, int(seconds))
    if seconds < 3600:
        return f"{seconds // 60} min"
    if seconds < 2 * 86400:
        return f"{seconds // 3600} h"
    return f"{seconds // 86400} days"


def close_reason(batch, branch, why):
    """The close reason of a bead merged in a batch; `why` is why its tools branch was left ('' when there is
    none or it merged)."""
    if not why:
        return f"{MERGED} {batch}"
    return (f"{MERGED} {batch}; NOT IN FORCE YET: its tools-repo branch `{branch}` waits for a hand merge "
            f"into the tools mainline ({why})")


def waiting(cfg, q):
    """Every `f/{bead}` branch of the tools repo with commits that are not in the tools mainline, whose bead was
    closed as merged: [{bead, branch, commits, factory, why, since, cmd}], oldest first. A branch of a bead that
    is still open (its worker, review or batch is not over) or was closed another way (rejected) is not listed."""
    repo, main = cfg["tools_repo"], cfg["tools_mainline"]
    out = []
    for line in _git(repo, "for-each-ref", "--format=%(refname:short) %(committerdate:unix)", "refs/heads/f/").splitlines():
        branch, _, stamp = line.rpartition(" ")
        commits = _git(repo, "rev-list", "--count", f"{main}..{branch}")
        if commits in ("", "0"):
            continue                              # an ancestor of the mainline: merged (or never ahead)
        bid = branch[2:]
        try:
            bead = q.show(bid)
        except fqueue.QueueError:
            continue                              # not a bead's branch
        if bead.get("status") != "closed" or not (bead.get("close_reason") or "").startswith(MERGED):
            continue
        factory = any(p.startswith("factory/") for p in _git(repo, "diff", "--name-only", f"{main}...{branch}").splitlines())
        out.append({"bead": bid, "branch": branch, "commits": int(commits), "factory": factory,
                    "why": FACTORY_WHY if factory else OTHER_WHY,
                    "since": _epoch(bead.get("closed_at"), float(stamp or 0)),
                    "cmd": f"git -C {repo} merge --no-ff {branch}"})
    return sorted(out, key=lambda w: w["since"])


def refresh(cfg, q, state):
    """Read the list for this tick into state["tools_waiting"] (the page and the site show it from there)."""
    state["tools_waiting"] = waiting(cfg, q)
    return state["tools_waiting"]


def notices(rows):
    """One line per waiting branch, the same on every tick (a notification is sent once per text)."""
    return [f"{w['bead']} is closed but NOT in force: the tools-repo branch `{w['branch']}` is not merged: {w['why']}"
            for w in rows]


def view(rows, now=None):
    """The rows with their age as text, for the page and the site."""
    now = now or time.time()
    return [{**w, "age": age(now - w["since"])} for w in rows]
