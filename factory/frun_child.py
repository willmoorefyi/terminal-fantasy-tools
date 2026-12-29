"""One run, detached from the dispatcher: prepare the slot, run `claude -p`, write result.json (PLAN.md 5.1).

    python3 -I frun_child.py <rundir>        (reads <rundir>/job.json)
"""
import hashlib
import json
import os
import re
import signal
import subprocess
import sys
import time


def sh(args, cwd, check=True):
    p = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    print("$", " ".join(args), "->", p.returncode, (p.stdout + p.stderr).strip()[-400:], flush=True)
    if check and p.returncode != 0:
        raise RuntimeError(f"{' '.join(args)}: exit {p.returncode}: {p.stderr.strip()[-300:]}")
    return p.stdout.strip()


def worktree(repo, name, mainline):
    """A factory worktree, made if missing, reset and cleaned, as the nightly prepares its own."""
    wt = os.path.join(repo, ".claude", "worktrees", name)
    if not os.path.isdir(wt):
        sh(["git", "worktree", "add", "--detach", wt, mainline], repo)
    if not os.path.isfile(os.path.join(wt, ".git")):
        # a plain directory of that name would send the reset below to the main checkout
        raise RuntimeError(f"{wt} is not a linked git worktree (no .git file)")
    unpin(wt)
    sh(["git", "reset", "-q", "--hard"], wt)
    sh(["git", "clean", "-qfd"], wt)
    return wt


def unpin(wt):
    """Clear the index's assume-unchanged and skip-worktree marks (PLAN.md 23): a worker that could not write a
    protected `.claude` file may have left one, and `git reset --hard` leaves a marked file as it is on disk."""
    out = subprocess.run(["git", "ls-files", "-v", "-z"], cwd=wt, capture_output=True, text=True).stdout
    marked = [e[2:] for e in out.split("\0") if e and (e[0].islower() or e[0] == "S")]
    for i in range(0, len(marked), 200):
        for flag in ("--no-assume-unchanged", "--no-skip-worktree"):       # one flag a call: together only one is applied
            sh(["git", "update-index", flag, "--"] + marked[i:i + 200], wt)


def npm_ci(wt):
    lock = os.path.join(wt, "package-lock.json")
    if not os.path.isfile(lock):
        return
    with open(lock, "rb") as f:
        sha = hashlib.sha256(f.read()).hexdigest()
    mark = os.path.join(wt, "node_modules", ".f-lock-sha")
    have = open(mark).read().strip() if os.path.isfile(mark) else ""
    if have != sha:
        sh(["npm", "ci", "--no-audit", "--no-fund"], wt)
        with open(mark, "w") as f:
            f.write(sha)


def sweep(slot):
    """End every process still working in a factory worktree: a worker's dev server (`npm exec vite`, started for
    a capture) runs in a process group of its own and outlives the run, holding its port and the folder. Called
    when a run ends and before the next one takes the slot. Returns how many were ended."""
    real = os.path.realpath(slot)
    if os.sep + os.path.join(".claude", "worktrees", "f-") not in real + os.sep:
        return 0                                # never the main checkout (art and triage runs work there)
    out = subprocess.run(["lsof", "-a", "-d", "cwd", "-Fpn"], capture_output=True, text=True).stdout
    pid, found = 0, []
    for line in out.splitlines():
        if line.startswith("p"):
            pid = int(line[1:])
        elif line.startswith("n") and (line[1:] == real or line[1:].startswith(real + os.sep)) and pid != os.getpid():
            found.append(pid)
    for sig in (signal.SIGTERM, signal.SIGKILL):
        for pid in found:
            try:
                os.kill(pid, sig)
            except OSError:
                pass                             # gone already
        if sig == signal.SIGTERM and found:
            time.sleep(2)
    if found:
        print(f"swept {len(found)} leftover process(es) in {slot}", flush=True)
    return len(found)


def free_branch(repo, branch, keep):
    """Detach any other factory worktree that still has `branch` checked out (the slot of the bead's earlier run),
    so this slot can take it; git refuses one branch in two worktrees."""
    out = subprocess.run(["git", "worktree", "list", "--porcelain"], cwd=repo, capture_output=True, text=True).stdout
    path = ""
    for line in out.splitlines():
        if line.startswith("worktree "):
            path = line[9:]
        elif line == f"branch refs/heads/{branch}" and os.path.realpath(path) != os.path.realpath(keep) \
                and os.sep + os.path.join(".claude", "worktrees", "f-") in path:
            sh(["git", "checkout", "-q", "--detach"], path)


def merge(wt, branch, ff=False):
    """Merge a branch into the worktree's checkout; returns '' or the conflict text (the merge is aborted)."""
    p = subprocess.run(["git", "merge", *([] if ff else ["--no-ff"]), "--no-edit", "-q", branch],
                       cwd=wt, capture_output=True, text=True)
    if p.returncode == 0:
        return ""
    files = sh(["git", "diff", "--name-only", "--diff-filter=U"], wt, check=False)
    sh(["git", "merge", "--abort"], wt, check=False)
    return f"merge conflict in: {files or (p.stdout + p.stderr).strip()[-300:]}"


def catch_up(job, wt, mainline, what):
    """Bring a worker's branch up to mainline here, outside the sandbox (PLAN.md 23): the sandbox keeps parts of
    the slot's `.claude/` read-only, so the worker's own merge of a mainline change there stops halfway. A
    conflict is left to the worker, as a batch leaves it: the merge is aborted and the run's prompt says so."""
    text = merge(wt, mainline, ff=True)
    if text:
        at = job["cmd"].index("-p") + 1
        job["cmd"][at] += (
            f"\n\n## `{mainline}` does not merge into your branch ({what})\nThe dispatcher tried before this run: "
            f"{text}. Your first step is `git merge {mainline}` in that worktree and the resolution of the conflict. "
            "If the merge stops on a file under `.claude/` (\"Operation not permitted\": your sandbox keeps it "
            "read-only), run `git merge --abort` and report `failed` naming the file.")


def prepare_slot(job):
    """The run's worktree: a worker's slot on the bead's branch, or the reviewer's detached checkout of it."""
    repo = job["repo"]
    if job["kind"] in ("art", "triage"):        # triage reads the main checkout; the art director works from the main checkout: uploads and the
        return repo                             # browser's snapshots must be under it, and it changes no tracked file
    slot = worktree(repo, job["worktree"], job["mainline"])
    if job["kind"] == "reviewer":
        sh(["git", "checkout", "-q", "--detach", job["branch"]], slot)
        return slot
    exists = subprocess.run(["git", "rev-parse", "-q", "--verify", "refs/heads/" + job["branch"]],
                            cwd=repo, capture_output=True).returncode == 0
    if exists:
        free_branch(repo, job["branch"], slot)
        sh(["git", "checkout", "-q", job["branch"]], slot)
        catch_up(job, slot, job["mainline"], "the game repo")
    else:
        sh(["git", "checkout", "-q", "-b", job["branch"], job["mainline"]], slot)
    if job["npm_ci"]:
        npm_ci(slot)
    return slot


def prepare_tools(job):
    """The tools repo's worktree of a bead with `area:tools` (PLAN.md 19): the same slot name and branch name as in
    the game repo. `.claude/` is kept out of the tools repo's status through its info/exclude."""
    repo, branch = job["tools_repo"], job["branch"]
    exclude = os.path.join(repo, ".git", "info", "exclude")
    with open(exclude, "a+") as f:
        f.seek(0)
        if ".claude/" not in f.read().split():
            f.write(".claude/\n")
    wt = worktree(repo, job["worktree"], job["tools_mainline"])
    exists = subprocess.run(["git", "rev-parse", "-q", "--verify", "refs/heads/" + branch], cwd=repo, capture_output=True).returncode == 0
    if job["kind"] == "reviewer":
        sh(["git", "checkout", "-q", "--detach", branch if exists else job["tools_mainline"]], wt)
    elif exists:
        free_branch(repo, branch, wt)
        sh(["git", "checkout", "-q", branch], wt)
        catch_up(job, wt, job["tools_mainline"], f"the tools repo, `{wt}`")
    else:
        sh(["git", "checkout", "-q", "-b", branch, job["tools_mainline"]], wt)
    return wt


def reported(slot, since):
    """True when the run's transcript ends with its structured result, written over a minute ago: the work is
    reported and claude is only waiting for something it left running (a dev server started for captures)."""
    d = os.path.join(os.path.expanduser("~/.claude/projects"), re.sub(r"[^A-Za-z0-9]", "-", os.path.realpath(slot)))
    try:
        logs = [os.path.join(d, f) for f in os.listdir(d) if f.endswith(".jsonl")]
        log = max((f for f in logs if os.path.getmtime(f) >= since), key=os.path.getmtime, default=None)
        if not log or time.time() - os.path.getmtime(log) < 60:
            return False
        with open(log, "rb") as f:
            f.seek(max(0, os.path.getsize(log) - 200000))
            lines = f.read().decode("utf-8", "replace").splitlines()
        for line in reversed(lines):
            if '"tool_use"' in line or '"tool_result"' in line:
                return '"StructuredOutput"' in line and '"tool_use"' in line
    except OSError as e:
        print(f"reported: {e}", flush=True)
    return False


def left_running(root):
    """The processes under claude that are not claude itself (nor its caffeinate wrapper): its background shells
    and what they started."""
    rows = subprocess.run(["ps", "-axo", "pid=,ppid=,comm="], capture_output=True, text=True).stdout.splitlines()
    kids, name = {}, {}
    for row in rows:
        parts = row.split(None, 2)
        if len(parts) == 3:
            kids.setdefault(int(parts[1]), []).append(int(parts[0]))
            name[int(parts[0])] = os.path.basename(parts[2].strip())
    out, todo = [], [root]
    while todo:
        for pid in kids.get(todo.pop(), []):
            todo.append(pid)
            if name.get(pid) not in ("claude", "caffeinate"):
                out.append(pid)
    return out


def wait_done(p, slot, limit):
    """Wait for claude. A headless run does not exit while a background command of its own is alive, so a run
    that has reported but left one running would sit until its time limit: end what it left, once."""
    t0, swept = time.time(), False
    while True:
        try:
            return p.wait(timeout=20)
        except subprocess.TimeoutExpired:
            if time.time() - t0 > limit:
                raise
            if not swept and reported(slot, t0):
                print("the run has reported; ending what it left running", flush=True)
                for pid in left_running(p.pid):
                    try:
                        os.kill(pid, signal.SIGTERM)
                    except ProcessLookupError:
                        pass
                swept = True


def run_claude(job, slot):
    env = dict(os.environ, BEADS_ACTOR=job["actor"])
    out = open(os.path.join(job["rundir"], "out.json"), "w")
    err = open(os.path.join(job["rundir"], "err.log"), "w")
    # claude stays in this child's process group (the child leads its own session), so that ending the group
    # (factory stop, the dispatcher's reap of a dead child) ends claude and its wrapper too
    p = subprocess.Popen(job["wrap"] + job["cmd"], cwd=slot, env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=err)
    try:
        return wait_done(p, slot, job["limit"]), False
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
    out = {"structured": structured, "cost": d.get("total_cost_usd"), "is_error": d.get("is_error"),
           "session": d.get("session_id"), "turns": d.get("num_turns")}
    if d.get("is_error") and isinstance(d.get("result"), str):
        out["error_text"] = d["result"][-4000:]
    return out


def auth_line(rundir, result, patterns):
    """The line that shows the run ended on the sign-in (AUTH_EXPIRY_PLAN.md 4.1), or ''. Only for a run with no
    structured result: a run that finished its work is never thrown away for a line some tool printed."""
    if result.get("structured") is not None or not patterns:
        return ""
    text = result.get("error_text") or ""
    try:
        with open(os.path.join(rundir, "err.log"), "rb") as f:
            f.seek(max(0, os.path.getsize(os.path.join(rundir, "err.log")) - 16384))
            text += "\n" + f.read().decode("utf-8", "replace")
    except OSError:
        pass
    for line in text.splitlines():
        if any(p.lower() in line.lower() for p in patterns):
            return line.strip()[:300]
    return ""


def main(rundir):
    with open(os.path.join(rundir, "job.json")) as f:
        job = json.load(f)
    result = {"bead": job["bead"], "kind": job["kind"]}
    try:
        slot = ""
        if job["kind"] not in ("art", "triage"):
            sweep(os.path.join(job["repo"], ".claude", "worktrees", job["worktree"]))   # what an earlier run left
        slot = prepare_slot(job)
        tools = prepare_tools(job) if job.get("tools_repo") else None
        code, timed_out = run_claude(job, slot)
        result.update(parse(rundir), exit=code, timed_out=timed_out)
        if job["kind"] == "worker":
            result["ahead"] = int(sh(["git", "rev-list", "--count", f"{job['mainline']}..{job['branch']}"], job["repo"]))
            result["dirty"] = bool(sh(["git", "status", "--porcelain"], slot))
            if tools:
                result["tools_ahead"] = int(sh(["git", "rev-list", "--count", f"{job['tools_mainline']}..{job['branch']}"], job["tools_repo"]))
                result["dirty"] = result["dirty"] or bool(sh(["git", "status", "--porcelain"], tools))
    except Exception as e:                      # every failure becomes a result the dispatcher can apply
        print("child failed:", repr(e), flush=True)
        result.update(exit=result.get("exit", -1), error=f"{type(e).__name__}: {e}")
    line = auth_line(rundir, result, job.get("auth_patterns") or [])
    if line:
        result.update(auth=True, auth_line=line)
    try:
        if job["kind"] not in ("art", "triage") and slot:
            sweep(slot)                           # the run is over: its dev servers go with it
    except Exception as e:
        print("sweep failed:", repr(e), flush=True)
    tmp = os.path.join(rundir, "result.json.tmp")
    with open(tmp, "w") as f:
        json.dump(result, f, indent=1)
    os.replace(tmp, os.path.join(rundir, "result.json"))


if __name__ == "__main__":
    main(sys.argv[1])
