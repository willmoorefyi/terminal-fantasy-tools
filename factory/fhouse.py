"""Approved housekeeping (PLAN.md 22): merged worktrees and branches a worker asked the user to remove.

A worker's sandbox keeps `.git/worktrees` read-only and its permissions refuse `git worktree`, so it cannot
remove a worktree even with the user's yes. It lists the removals in its `needs-user` result (`housekeeping`);
the dispatcher, which runs outside the sandbox, carries them out after the user's approval, and only with
`git worktree remove` and `git branch -d` (never `--force`, never `-D`), on a clean worktree whose commits are
all on the mainline. Only the dispatcher calls this.
"""
import os
import re
import subprocess

import fqueue

# The user's yes: "approve", "yes", "ok", or option A of every decision ("1A", "answered: 1A 2A"), first line only.
YES = re.compile(r"(?i)^\s*(answered:|approve:)?\s*((\d+\s*A\b[\s,;]*)+|approved?|yes|ok)[\s.!]*$")
KEYS = {"repo", "worktree", "branch"}


def _git(cwd, *args):
    try:
        p = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True, timeout=120)
    except (subprocess.TimeoutExpired, OSError) as e:
        return 1, f"{type(e).__name__}: {e}"
    return p.returncode, (p.stdout if p.returncode == 0 else p.stderr or p.stdout).strip()


def repos(cfg):
    return {"game": (cfg["repo"], cfg["mainline"]), "tools": (cfg["tools_repo"], cfg["tools_mainline"])}


def worktrees(repo):
    """The repo's worktrees, the main checkout first: [{"path", "head", "branch"}] (branch '' when detached)."""
    rc, out = _git(repo, "worktree", "list", "--porcelain")
    rows = []
    for line in out.splitlines() if rc == 0 else []:
        key, _, val = line.partition(" ")
        if key == "worktree":
            rows.append({"path": os.path.realpath(val), "head": "", "branch": ""})
        elif key == "HEAD" and rows:
            rows[-1]["head"] = val
        elif key == "branch" and rows:
            rows[-1]["branch"] = val.removeprefix("refs/heads/")
    return rows


def branches(repo, prefix):
    """The repo's local branches under a prefix (`f/`), by name; none when the repo cannot be read."""
    rc, out = _git(repo, "for-each-ref", "--format=%(refname:short)", "refs/heads/" + prefix)
    return out.split() if rc == 0 else []


def release(cfg, it):
    """Before a merged branch of a closed bead is deleted: detach the factory's own worktrees (`f-*` under the
    repo's `.claude/worktrees`) that still have it checked out, as an idle slot does after its bead's last run.
    A worktree of anyone else is never touched (its branch is then refused as checked out), and neither is an
    unmerged branch."""
    repo, mainline = repos(cfg)[it["repo"]]
    if _git(repo, "merge-base", "--is-ancestor", f"refs/heads/{it['branch']}", mainline)[0]:
        return
    root = os.path.realpath(os.path.join(repo, ".claude", "worktrees"))
    for row in worktrees(repo)[1:]:
        own = os.path.dirname(row["path"]) == root and os.path.basename(row["path"]).startswith("f-")
        if own and row["branch"] == it["branch"]:
            _git(row["path"], "checkout", "-q", "--detach")


def shape(req):
    """What is wrong with a `housekeeping` value as written, or ''."""
    if not isinstance(req, dict) or not isinstance(req.get("remove"), list) or not req["remove"]:
        return "`housekeeping` is {\"remove\": [{\"repo\", \"worktree\", \"branch\"}, ...], \"close\": bool}"
    for it in req["remove"]:
        if not isinstance(it, dict) or set(it) - KEYS or it.get("repo") not in ("game", "tools"):
            return f"a removal is {{\"repo\": \"game\" or \"tools\", \"worktree\": path, \"branch\": name}}: {it!r}"
        if not it.get("worktree") and not it.get("branch"):
            return f"a removal names a worktree, a branch or both: {it!r}"
        if any(not isinstance(it.get(k) or "", str) for k in ("worktree", "branch")):
            return f"a removal's worktree and branch are strings: {it!r}"
    return ""


def _name(it):
    parts = [f"worktree {it['worktree']}"] if it.get("worktree") else []
    return " and ".join(parts + ([f"branch {it['branch']}"] if it.get("branch") else [])) + f" ({it['repo']} repo)"


def describe(req):
    return "; ".join(_name(it) for it in req["remove"])


def _worktree_refusal(repo, mainline, path):
    rows = worktrees(repo)
    real = os.path.realpath(path)
    if not os.path.isabs(path):
        return "the path is not absolute"
    if rows and rows[0]["path"] == real:
        return "it is the repo's main checkout"
    row = next((r for r in rows[1:] if r["path"] == real), None)
    if not row:
        return f"it is not a worktree of {repo}"
    if os.path.basename(real).startswith("f-"):
        return "it is one of the factory's own worktrees"
    rc, out = _git(real, "status", "--porcelain")
    if rc:
        return f"its state cannot be read ({out[:200]})"
    if out.strip():
        files = out.strip().splitlines()
        return f"it is not clean: {len(files)} changed or untracked file(s), the first `{files[0].strip()}`"
    if _git(repo, "merge-base", "--is-ancestor", row["head"], mainline)[0]:
        return f"its checkout ({row['branch'] or 'a detached commit'}) is not merged into {mainline}"
    return ""


def _branch_refusal(repo, mainline, name, leaving):
    """`leaving`: the real path of the worktree the same removal takes away ('' for none)."""
    if name in (mainline, "main", "mainline") or _git(repo, "check-ref-format", "--branch", name)[0]:
        return "it is a mainline or not a branch name"
    if _git(repo, "rev-parse", "--verify", "--quiet", f"refs/heads/{name}")[0]:
        return f"there is no such branch in {repo}"
    if _git(repo, "merge-base", "--is-ancestor", f"refs/heads/{name}", mainline)[0]:
        return f"it is not merged into {mainline}"
    held = [r["path"] for r in worktrees(repo) if r["branch"] == name and r["path"] != leaving]
    if held:
        return f"it is checked out in {held[0]}"
    return ""


def refusal(cfg, it):
    """Why one removal is not carried out, or ''. Nothing is changed."""
    repo, mainline = repos(cfg)[it["repo"]]
    wt, branch = it.get("worktree") or "", it.get("branch") or ""
    why = _worktree_refusal(repo, mainline, wt) if wt else ""
    if why:
        return f"worktree {wt} is refused: {why}"
    why = _branch_refusal(repo, mainline, branch, os.path.realpath(wt) if wt else "") if branch else ""
    return f"branch {branch} is refused: {why}" if why else ""


def ask_refusal(cfg, s):
    """Why a worker's result with `housekeeping` is not put to the user, or '' (checked before the question)."""
    req = s.get("housekeeping")
    if s.get("status") != "needs-user":
        return ("`housekeeping` is carried out only on the user's approval: report it with status `needs-user` "
                "(a question whose option A is to remove what it lists)")
    bad = shape(req) or "; ".join(x for x in (refusal(cfg, it) for it in req["remove"]) if x)
    return "the housekeeping cannot be carried out, so the user is not asked: " + bad if bad else ""


def carry(cfg, it):
    """Carry out one removal, all of it or none: (done, one line)."""
    why = refusal(cfg, it)
    if why:
        return False, why + "; nothing of this removal was done"
    repo, _ = repos(cfg)[it["repo"]]
    if it.get("worktree"):
        rc, out = _git(repo, "worktree", "remove", os.path.realpath(it["worktree"]))
        if rc:
            return False, f"git worktree remove {it['worktree']} failed: {out[:300]}"
    if it.get("branch"):
        rc, out = _git(repo, "branch", "-d", it["branch"])
        if rc:
            return False, f"git branch -d {it['branch']} failed: {out[:300]}"
    return True, "removed " + _name(it)


def answered(q, cfg, bead):
    """A waiting-user bead whose housekeeping question the user has answered: on a yes the removals are carried
    out (and the bead closed when it asked for that and all of them were done); otherwise nothing is removed.
    The outcome reaches the worker's next run (`metadata.housekeeping_result`). Returns a log line or ''."""
    full = q.show(bead["id"])
    req = (full.get("metadata") or {}).get("housekeeping")
    if not req or fqueue.gates(full, "open"):
        return ""
    gate = next((g for g in fqueue.gates(full, "closed") if g["id"] == req.get("gate")), None)
    if not gate:                                  # the question was never asked (or is not this one): never act
        return ""
    bid = full["id"]
    answer = (gate.get("close_reason") or "").strip()
    if not YES.match(answer.splitlines()[0] if answer else ""):
        q.meta(bid, {"housekeeping": "", "housekeeping_result":
                     "The user's answer did not approve the removals you listed; the dispatcher removed nothing."})
        return f"{bid}: housekeeping not approved, nothing removed"
    results = [carry(cfg, it) for it in req["remove"]]
    done = all(ok for ok, _ in results)
    text = "\n".join(("- " if ok else "- REFUSED: ") + line for ok, line in results)
    q.meta(bid, {"housekeeping": "", "housekeeping_result":
                 "The user approved; the dispatcher carried out the removals you listed:\n" + text})
    if done and req.get("close"):
        q.bd("close", bid, "--reason", "approved housekeeping carried out by the dispatcher: "
             + "; ".join(line for _, line in results)[:400], "--force")
        return f"{bid}: approved housekeeping carried out, closed"
    return f"{bid}: approved housekeeping " + ("carried out" if done else "partly refused: "
                                               + "; ".join(line for ok, line in results if not ok)[:300])
