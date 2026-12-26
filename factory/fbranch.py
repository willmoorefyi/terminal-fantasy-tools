"""The branches of closed beads (PLAN.md 25): once a bead is closed and its `f/{id}` is merged, the branch goes.

Every tick the dispatcher looks at the local `f/*` branches of the game repo and the tools repo. A branch whose bead
is closed is deleted through the approved-housekeeping routine (`fhouse.carry`: `git branch -d`, never `-D`, never
a remote branch, no push), which refuses one that is not merged into the repo's mainline or is checked out in a
worktree. What is left in place is logged with its reason once, and again only when the reason changes. Only the
dispatcher calls this.
"""
import fhouse
import fqueue

PREFIX = "f/"


def _beads(q, state, ids):
    """(live, closed) for the bead ids of the branches: the open and in-progress rows by id, and the ids known
    closed. The closed list is read only for an id seen in neither, and remembered while its branch exists."""
    live = {b["id"]: b for status in ("open", "in_progress") for b in q.listing("--status", status)}
    closed = set(state.get("branch_closed") or []) & ids
    if ids - set(live) - closed:
        closed |= ids & {b["id"] for b in q.listing("--status", "closed")}
    return live, closed


def _kept(cfg, state, repo, branch, bid, live, closed):
    """Why the branch stays ('' with nothing to say), or None when it was deleted."""
    if bid in live:                               # in flight; said only of a bead that was closed or merged before
        before = closed | {b for rec in state.get("merged", []) for b in rec.get("beads", [])}
        what = fqueue.phase(live[bid]) or live[bid].get("status", "open")
        return f"its bead is open again ({what}), so it may run again" if bid in before else ""
    if bid not in closed:                         # no closed bead of that name: not the factory's to judge
        return ""
    if bid in state.get("children", {}):
        return "a run of its bead is still live"
    item = {"repo": repo, "branch": branch}
    fhouse.release(cfg, item)
    why = fhouse.refusal(cfg, item)
    if not why:
        done, line = fhouse.carry(cfg, item)
        if done:
            return None
        why = line
    return f"its bead is closed, but {why}"


def sweep(cfg, q, state):
    """Delete the merged `f/{id}` branches of closed beads in both repos; returns the log lines."""
    found = {name: fhouse.branches(repo, PREFIX) for name, (repo, _) in fhouse.repos(cfg).items()}
    ids = {br[len(PREFIX):] for names in found.values() for br in names}
    before, now, lines = state.get("branch_kept") or {}, {}, []
    live, closed = _beads(q, state, ids) if ids else ({}, set())
    for repo, names in found.items():
        for branch in names:
            bid = branch[len(PREFIX):]
            why = _kept(cfg, state, repo, branch, bid, live, closed)
            if why is None:
                lines.append(f"{bid}: closed and merged, deleted branch {branch} ({repo} repo)")
            elif why:
                now[f"{repo}:{branch}"] = why
                if before.get(f"{repo}:{branch}") != why:
                    lines.append(f"{bid}: branch {branch} ({repo} repo) left in place: {why}")
    state["branch_kept"], state["branch_closed"] = now, sorted(closed)
    return lines
