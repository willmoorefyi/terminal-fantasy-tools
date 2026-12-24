"""Starting and reaping runs (PLAN.md 5.1). A run is a detached `frun_child.py` that prepares the slot, runs
`claude -p` and writes `result.json`; the dispatcher never waits on it."""
import json
import os
import subprocess
import sys
import time
import uuid

import fconfig
import fqueue
import fstate

DENY = [
    "Bash(git push:*)", "Bash(git worktree:*)", "Bash(git branch -D:*)", "Bash(git checkout mainline:*)",
    "Bash(git -C:*)", "Bash(bd update:*)", "Bash(bd close:*)", "Bash(bd reopen:*)", "Bash(bd set-state:*)",
    "Bash(bd gate:*)", "Bash(bd dep:*)", "Bash(bd delete:*)", "Bash(bd create:*)", "Bash(rclone:*)",
    "Bash(aws:*)", "Bash(curl:*)", "Bash(brew:*)", "Bash(launchctl:*)",
]
USER_KEYS = ("env", "model", "fallbackModel", "availableModels", "enforceAvailableModels", "modelOverrides")


READ_ONLY = ["Edit", "Write", "NotebookEdit", "Bash(git commit:*)", "Bash(git add:*)", "Bash(git checkout:*)",
             "Bash(git merge:*)", "Bash(git reset:*)", "Bash(git stash:*)"]


def settings(cfg, kind="worker"):
    """The run's settings: the deny rules, the sandbox, and the model keys copied from the user's settings."""
    out: dict = {"permissions": {"deny": DENY + (READ_ONLY if kind == "reviewer" else [])}}
    try:
        with open(cfg["user_settings"]) as f:
            user = json.load(f)
        out.update({k: user[k] for k in USER_KEYS if k in user})
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"factory: user settings not read ({e}); the run uses the defaults", file=sys.stderr)
    if cfg["sandbox"]:
        home = os.path.expanduser("~")
        roots = ["/tmp", "/private/tmp"]
        if kind == "worker":
            roots = [cfg["repo"] + "/.git", cfg["repo"] + "/.beads", cfg["wip"], home + "/.npm"] + roots
        out["sandbox"] = {
            "enabled": True, "failIfUnavailable": True, "allowUnsandboxedCommands": False,
            "autoAllowBashIfSandboxed": True, "filesystem": {"allowWrite": roots},
            "network": {"allowedDomains": [], "allowLocalBinding": True},
        }
    return out


def review_prompt(cfg, bead):
    meta = bead.get("metadata") or {}
    return "\n".join([
        f"You are the factory's reviewer for bead {bead['id']}: {bead['title']}",
        "You have not seen the worker's reasoning, only its result. You are in a detached checkout of its branch "
        f"`{meta.get('branch')}`. Read the change with `git diff {cfg['mainline']}...HEAD` and the files round it.",
        "", "## The task", bead.get("description", ""),
        "", "## Acceptance", bead.get("acceptance_criteria", ""),
        "", "## The worker's summary", meta.get("summary", "(none)"),
        "", "## How to review",
        "- Judge the diff against the task and the acceptance: correctness first, then the repo's rules (AGENTS.md "
        "and the guide of the area), then whether it does more or less than the task asked.",
        "- Report only defects you can point at (file, line, what goes wrong, what to do). No style preferences, "
        "no restating of the diff. If the acceptance asks for something the diff cannot show (a look, a capture), "
        "say it is unverified in `summary`; that alone is not a finding.",
        "- You cannot edit, commit or run the gate (the integrate step runs it). You may run a single test file "
        "or a read-only command to check a claim.",
        "- `approve` when a careful maintainer would merge it as it is; otherwise `findings`.",
    ])


def prompt(cfg, bead, context):
    meta = bead.get("metadata") or {}
    lines = [
        f"You are a factory worker on bead {bead['id']}: {bead['title']}",
        "", "## What to do", bead.get("description", ""),
        "", "## Acceptance", bead.get("acceptance_criteria", ""),
    ]
    if meta.get("guide"):
        lines += ["", f"Read `{meta['guide']}` before you change anything (AGENTS.md's topic guides rule)."]
    if context:
        lines += ["", "## This is a re-entry: what happened before", context,
                  f"Your earlier work is on this branch. If `{cfg['mainline']}` has moved, merge it into the branch first."]
    lines += [
        "", "## Rules of a factory run",
        f"- You are in a worktree slot on branch `f/{bead['id']}`. Commit your work on it. Never merge to "
        f"`{cfg['mainline']}`, never push, never switch branch.",
        f"- Before you report `done`: run `{cfg['play_cmd']}` and the tests of what you touched; both must pass.",
        "- The queue is read-only for you (`bd show`, `bd list`, `bd ready`). Never run a `bd` write, by any route. "
        "Work you find goes in `new_beads`; a render you need goes in `art_requests`; a decision only the user "
        "can make goes in `question` with status `needs-user`.",
        "- A `new_beads` entry needs a description an agent with no context can work from, an acceptance, and "
        f"`areas` from this list only: {', '.join(fconfig.areas()['areas'])}.",
        "- When the user must decide (status `needs-user`, or any bead labelled `signoff`), first write the "
        f"user's reference: `{os.path.join(cfg['wip'], 'review', 'factory', 'refs', bead['id'], 'ref.md')}` with "
        "its pictures beside it (standing rules, 'When the user must decide'). A run without it is refused.",
        "- Balance guardrails are re-baselined with a note and listed in `guardrails`, never asked.",
        "- Your final answer is the structured result: `done` (committed, gate passing), `blocked` (with the "
        "`new_beads` that have `blocks_me`), `needs-user`, or `failed` (say what you tried).",
    ]
    return "\n".join(lines)


def start(cfg, bead, slot, context, kind="worker"):
    """Spawn the child for a bead; returns the child's record for state.json. `slot` is a worker's slot number;
    the reviewer works in the `f-review` worktree."""
    n = len(_listdir(os.path.join(cfg["factory_dir"], "runs", bead["id"]))) + 1
    rundir = os.path.join(cfg["factory_dir"], "runs", bead["id"], str(n))
    os.makedirs(rundir)
    spath = os.path.join(rundir, "settings.json")
    fd = os.open(spath, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    os.write(fd, json.dumps(settings(cfg, kind)).encode())
    os.close(fd)
    with open(os.path.join(cfg["here"], "schema", "review.json" if kind == "reviewer" else "result.json")) as f:
        schema = f.read()
    text = review_prompt(cfg, bead) if kind == "reviewer" else prompt(cfg, bead, context)
    job = {
        "bead": bead["id"], "kind": kind, "rundir": rundir, "repo": cfg["repo"], "mainline": cfg["mainline"],
        "worktree": "f-review" if kind == "reviewer" else f"f-slot-{slot}",
        "branch": (bead.get("metadata") or {}).get("branch") or f"f/{bead['id']}",
        "npm_ci": cfg["npm_ci"] and kind == "worker", "limit": cfg["limits"][kind], "wrap": cfg["wrap"],
        "actor": "reviewer" if kind == "reviewer" else f"worker-{slot}",
        "cmd": cfg["claude_cmd"] + [
            "-p", text, "--output-format", "json", "--json-schema", schema,
            "--setting-sources", "project", "--settings", spath, "--strict-mcp-config", "--no-chrome",
            "--append-system-prompt-file", os.path.join(cfg["here"], "STANDING_RULES.md"),
            "--model", cfg["model"], "--fallback-model", cfg["fallback"],
            "--session-id", str(uuid.uuid4()), "--name", f"f {bead['id']} {kind}",
        ],
    }
    with open(os.path.join(rundir, "job.json"), "w") as f:
        json.dump(job, f, indent=1)
    return spawn(cfg, "frun_child.py", rundir, kind=kind, slot=slot, limit=job["limit"],
                 areas=fqueue.tagged(bead, "area:") if kind == "worker" else [])


def spawn(cfg, script, rundir, **record):
    """Start a detached child of the factory on a run directory; returns its record for state.json."""
    log = open(os.path.join(rundir, "child.log"), "w")
    p = subprocess.Popen([sys.executable, "-I", os.path.join(cfg["here"], script), rundir],
                         stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True)
    return dict(record, pid=p.pid, rundir=rundir, started=time.time())


def reap(child):
    """None while the child runs; its result dict when it is over (a dead child with no result is a failure)."""
    path = os.path.join(child["rundir"], "result.json")
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    if fstate.alive(child["pid"]) and time.time() - child["started"] < child["limit"] + 900:
        return None
    if fstate.alive(child["pid"]):
        try:
            os.killpg(child["pid"], 15)
        except ProcessLookupError:
            pass
        return {"exit": -1, "error": "the run passed its time limit and was killed"}
    try:                                  # the child is gone: end whatever it left running in its group
        os.killpg(child["pid"], 9)
    except (ProcessLookupError, PermissionError):
        pass
    time.sleep(0.2)                       # the child may have written its result as it exited
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {"exit": -1, "error": "the run died without a result"}


def _listdir(d):
    return os.listdir(d) if os.path.isdir(d) else []
