"""One run, detached from the dispatcher: prepare the slot, run `claude -p`, write result.json (PLAN.md 5.1).

    python3 -I frun_child.py <rundir>        (reads <rundir>/job.json)
"""
import hashlib
import json
import os
import signal
import subprocess
import sys


def sh(args, cwd, check=True):
    p = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    print("$", " ".join(args), "->", p.returncode, (p.stdout + p.stderr).strip()[-400:], flush=True)
    if check and p.returncode != 0:
        raise RuntimeError(f"{' '.join(args)}: exit {p.returncode}: {p.stderr.strip()[-300:]}")
    return p.stdout.strip()


def prepare_slot(job):
    """The slot as the nightly prepares its worktree: a linked worktree, reset, cleaned, on the bead's branch."""
    repo = job["repo"]
    slot = os.path.join(repo, ".claude", "worktrees", f"f-slot-{job['slot']}")
    if not os.path.isdir(slot):
        sh(["git", "worktree", "add", "--detach", slot, job["mainline"]], repo)
    if not os.path.isfile(os.path.join(slot, ".git")):
        # a plain directory of that name would send the reset below to the main checkout
        raise RuntimeError(f"{slot} is not a linked git worktree (no .git file)")
    sh(["git", "reset", "-q", "--hard"], slot)
    sh(["git", "clean", "-qfd"], slot)
    exists = subprocess.run(["git", "rev-parse", "-q", "--verify", "refs/heads/" + job["branch"]],
                            cwd=repo, capture_output=True).returncode == 0
    if exists:
        sh(["git", "checkout", "-q", job["branch"]], slot)
    else:
        sh(["git", "checkout", "-q", "-b", job["branch"], job["mainline"]], slot)
    lock = os.path.join(slot, "package-lock.json")
    if job["npm_ci"] and os.path.isfile(lock):
        with open(lock, "rb") as f:
            sha = hashlib.sha256(f.read()).hexdigest()
        mark = os.path.join(slot, "node_modules", ".f-lock-sha")
        have = open(mark).read().strip() if os.path.isfile(mark) else ""
        if have != sha:
            sh(["npm", "ci", "--no-audit", "--no-fund"], slot)
            with open(mark, "w") as f:
                f.write(sha)
    return slot


def run_claude(job, slot):
    env = dict(os.environ, BEADS_ACTOR=job["actor"])
    out = open(os.path.join(job["rundir"], "out.json"), "w")
    err = open(os.path.join(job["rundir"], "err.log"), "w")
    # claude stays in this child's process group (the child leads its own session), so that ending the group
    # (factory stop, the dispatcher's reap of a dead child) ends claude and its wrapper too
    p = subprocess.Popen(job["wrap"] + job["cmd"], cwd=slot, env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=err)
    try:
        return p.wait(timeout=job["limit"]), False
    except subprocess.TimeoutExpired:
        signal.signal(signal.SIGTERM, signal.SIG_IGN)       # end the group, not this child
        os.killpg(os.getpgrp(), signal.SIGTERM)
        code = p.wait()
        signal.signal(signal.SIGTERM, signal.SIG_DFL)
        return code, True


def parse(rundir):
    try:
        with open(os.path.join(rundir, "out.json")) as f:
            d = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        return {"error": f"the run's output is not JSON: {e}"}
    if isinstance(d, list):
        d = next((e for e in reversed(d) if isinstance(e, dict) and e.get("type") == "result"), {})
    structured = d.get("structured_output")
    if structured is None and isinstance(d.get("result"), str):
        try:
            structured = json.loads(d["result"])
        except json.JSONDecodeError:
            structured = None
    return {"structured": structured, "cost": d.get("total_cost_usd"), "is_error": d.get("is_error"),
            "session": d.get("session_id"), "turns": d.get("num_turns")}


def main(rundir):
    with open(os.path.join(rundir, "job.json")) as f:
        job = json.load(f)
    result = {"bead": job["bead"], "kind": job["kind"]}
    try:
        slot = prepare_slot(job)
        code, timed_out = run_claude(job, slot)
        result.update(parse(rundir), exit=code, timed_out=timed_out)
        result["ahead"] = int(sh(["git", "rev-list", "--count", f"{job['mainline']}..{job['branch']}"], job["repo"]))
        result["dirty"] = bool(sh(["git", "status", "--porcelain"], slot))
    except Exception as e:                      # every failure becomes a result the dispatcher can apply
        print("child failed:", repr(e), flush=True)
        result.update(exit=result.get("exit", -1), error=f"{type(e).__name__}: {e}")
    tmp = os.path.join(rundir, "result.json.tmp")
    with open(tmp, "w") as f:
        json.dump(result, f, indent=1)
    os.replace(tmp, os.path.join(rundir, "result.json"))


if __name__ == "__main__":
    main(sys.argv[1])
