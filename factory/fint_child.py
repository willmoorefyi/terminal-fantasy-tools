"""One integration batch, detached from the dispatcher (PLAN.md 6, steps 1-5): in the `f-int` worktree cut
`int-<batch>` from mainline, merge the approved branches, run the world steps when the batch touches the world, run
the play gate, and on a failure find the failing branches. It writes result.json; the fast-forward is the
dispatcher's (step 6). No model runs here.

    python3 -I fint_child.py <rundir>        (reads <rundir>/job.json)
"""
import json
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from frun_child import npm_ci, sh, worktree     # noqa: E402

WORLD_PATHS = re.compile(r"^(assets-src/tools/layouts/|assets-src/maps/|assets/maps/|assets/data/world-anchors\.yaml$)")


def merge(wt, branch):
    """Merge a branch into the checked-out int branch; returns '' or the conflict text (the merge is aborted)."""
    p = subprocess.run(["git", "merge", "--no-ff", "--no-edit", "-q", branch], cwd=wt, capture_output=True, text=True)
    if p.returncode == 0:
        return ""
    files = sh(["git", "diff", "--name-only", "--diff-filter=U"], wt, check=False)
    sh(["git", "merge", "--abort"], wt, check=False)
    return f"merge conflict in: {files or (p.stdout + p.stderr).strip()[-300:]}"


def build(job, wt, beads):
    """Reset the int branch to mainline and merge these beads' branches; returns (merged, conflicts)."""
    sh(["git", "checkout", "-q", "-B", job["int_branch"], job["base"]], wt)
    merged, conflicts = [], {}
    for bead in beads:
        text = merge(wt, job["branches"][bead])
        if text:
            conflicts[bead] = text
        else:
            merged.append(bead)
    return merged, conflicts


def run(cmd, wt, log, limit):
    with open(log, "a") as f:
        f.write(f"\n$ {' '.join(cmd)}\n")
        f.flush()
        try:
            return subprocess.run(cmd, cwd=wt, stdout=f, stderr=f, stdin=subprocess.DEVNULL, timeout=limit).returncode
        except subprocess.TimeoutExpired:
            f.write(f"\n(killed after {limit} s)\n")
            return 124


def world_steps(job, wt, log):
    """test-tiers.md "Who runs what", integrator steps (1)-(2), when the batch touches the world or a layout."""
    changed = sh(["git", "diff", "--name-only", job["base"], "HEAD"], wt).splitlines()
    if not any(WORLD_PATHS.match(p) for p in changed):
        return 0
    steps = [["python3", "-I", "assets-src/tools/layouts/world.py"],
             ["python3", "-I", "assets-src/tools/layouts/run_layouts.py"]]
    if any(p.startswith("assets-src/maps/overworld") for p in changed):
        steps.append(["python3", "-I", "assets-src/tools/build_map.py", "overworld"])
    steps += [["python3", "-I", "assets-src/tools/build_map.py", "--check-determinism", "--changed", "--base", job["base"], "overworld"],
              ["python3", "-I", "assets-src/tools/mode7_atlas.py", "--check-determinism", "overworld"],
              ["git", "diff", "--exit-code", "assets", "assets-src/maps"]]
    for cmd in steps:
        code = run(cmd, wt, log, 3600)
        if code:
            return code
    return 0


def gate(job, wt, log):
    code = world_steps(job, wt, log)
    code = code or run(job["gate"], wt, log, job["gate_limit"])
    for cmd in job.get("verify") or []:          # a red nightly's fix: the red check itself, on the merged tree
        code = code or run(cmd, wt, log, 5400)
    return code


def isolate(job, wt, rundir, merged, log, failed):
    """The batch's gate failed: find the failing branches (each alone on mainline, then the passing ones
    together). Fills `failed` with a log tail per returned bead; returns the beads that pass together."""
    if len(merged) == 1:
        failed[merged[0]] = tail(log)
        return []
    passing = []
    for bead in merged:
        one = os.path.join(rundir, f"gate-{bead}.log")
        build(job, wt, [bead])
        if gate(job, wt, one) == 0:
            passing.append(bead)
        else:
            failed[bead] = tail(one)
    if len(passing) == len(merged):               # each passes alone, together they fail
        failed.update({b: "passes alone but fails merged with the batch:\n" + tail(log) for b in merged})
        return []
    if passing:
        build(job, wt, passing)
        again = os.path.join(rundir, "gate-rest.log")
        if gate(job, wt, again) != 0:
            failed.update({b: "passes alone but fails with the other passing branches:\n" + tail(again) for b in passing})
            return []
    return passing


def tail(path, n=40):
    try:
        with open(path) as f:
            return "".join(f.readlines()[-n:])[-3000:]
    except FileNotFoundError:
        return ""


def main(rundir):
    with open(os.path.join(rundir, "job.json")) as f:
        job = json.load(f)
    t0 = time.time()
    result = {"batch": job["batch"], "merged": [], "conflicts": {}, "failed": {}, "gate": "none"}
    try:
        wt = worktree(job["repo"], "f-int", job["mainline"])
        job["base"] = sh(["git", "rev-parse", job["mainline"]], job["repo"])
        result["base"] = job["base"]
        merged, result["conflicts"] = build(job, wt, list(job["branches"]))
        if job["npm_ci"]:
            npm_ci(wt)
        log = os.path.join(rundir, "gate.log")
        if merged and gate(job, wt, log) != 0:
            merged = isolate(job, wt, rundir, merged, log, result["failed"])
        result["merged"] = merged
        result["gate"] = "pass" if merged else "fail" if result["failed"] else "none"
        result["head"] = sh(["git", "rev-parse", "HEAD"], wt) if merged else ""
    except Exception as e:                      # every failure becomes a result the dispatcher can apply
        print("int child failed:", repr(e), flush=True)
        result.update(error=f"{type(e).__name__}: {e}", merged=[], gate="error")
    result["seconds"] = int(time.time() - t0)
    tmp = os.path.join(rundir, "result.json.tmp")
    with open(tmp, "w") as f:
        json.dump(result, f, indent=1)
    os.replace(tmp, os.path.join(rundir, "result.json"))


if __name__ == "__main__":
    main(sys.argv[1])
