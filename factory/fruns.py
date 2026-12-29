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
    "Bash(" + os.path.join(os.path.dirname(os.path.abspath(__file__)), "factory") + ":*)",     # the queue's CLI is the user's
]
USER_KEYS = ("env", "model", "fallbackModel", "availableModels", "enforceAvailableModels", "modelOverrides")


READ_ONLY = ["Edit", "Write", "NotebookEdit", "Bash(git commit:*)", "Bash(git add:*)", "Bash(git checkout:*)",
             "Bash(git merge:*)", "Bash(git reset:*)", "Bash(git stash:*)"]


def tools_wt(cfg, name):
    return os.path.join(cfg["tools_repo"], ".claude", "worktrees", name)


def wants_tools(bead):
    return "tools" in fqueue.tagged(bead, "area:")


def settings(cfg, kind="worker", tools=False):
    """The run's settings: the deny rules, the sandbox, and the model keys copied from the user's settings."""
    out: dict = {"permissions": {"deny": DENY + (READ_ONLY if kind in ("reviewer", "triage") else [])}}
    try:
        with open(cfg["user_settings"]) as f:
            user = json.load(f)
        out.update({k: user[k] for k in USER_KEYS if k in user})
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"factory: user settings not read ({e}); the run uses the defaults", file=sys.stderr)
    if kind == "art":                           # the art director drives the user's Chrome: no sandbox, no git
        out["permissions"]["deny"] += ["Bash(git commit:*)", "Bash(git add:*)", "Bash(git merge:*)", "Bash(git reset:*)",
                                       "Bash(git checkout:*)", "Bash(rm -rf:*)", "Edit", "NotebookEdit"]
        return out
    if cfg["sandbox"]:
        home = os.path.expanduser("~")
        roots = ["/tmp", "/private/tmp"]
        if kind == "worker":
            roots = [cfg["repo"] + "/.git", cfg["repo"] + "/.beads", cfg["wip"], home + "/.npm"] + roots
            if tools:                            # a bead with area:tools also writes its tools-repo worktree
                roots += [cfg["tools_repo"] + "/.git", os.path.join(cfg["tools_repo"], ".claude", "worktrees")]
        out["sandbox"] = {
            "enabled": True, "failIfUnavailable": True, "allowUnsandboxedCommands": False,
            "autoAllowBashIfSandboxed": True, "filesystem": {"allowWrite": roots},
            "network": {"allowedDomains": [], "allowLocalBinding": True},
        }
        if kind == "worker":                     # the one command that leaves the sandbox: captures of the running game
            out["sandbox"]["excludedCommands"] = [os.path.join(cfg["here"], "fshot") + " *"]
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
        *(["", "## The user's answers on this task (they stand; work that follows them is not a defect)", bead["rulings"]]
          if bead.get("rulings") else []),
        "", "## How to review",
        "- Judge the diff against the task and the acceptance: correctness first, then the repo's rules (AGENTS.md "
        "and the guide of the area), then whether it does more or less than the task asked.",
        "- Report only defects you can point at (file, line, what goes wrong, what to do). No style preferences, "
        "no restating of the diff. If the acceptance asks for something the diff cannot show (a look, a capture), "
        "say it is unverified in `summary`; that alone is not a finding.",
        "- You cannot edit, commit or run the gate (the integrate step runs it). You may run a single test file "
        "or a read-only command to check a claim.",
        "- If the change writes or substantially rewrites a plan (a design, proposal or spec of work to be built), "
        f"read `{os.path.join(cfg['wip'], 'review', 'factory', 'refs', bead['id'], 'momus.md')}`: it must exist, be "
        "about this version of the plan, and every finding in it must be fixed in the plan or declined with a reason. "
        "A missing review or an unanswered finding is a finding of yours (the user's rule: Momus reviews a plan "
        "before the user does).",
        "- `approve` when a careful maintainer would merge it as it is; otherwise `findings`.",
    ] if not meta.get("already") else [
        f"You are the factory's reviewer for bead {bead['id']}: {bead['title']}",
        f"The worker made no change. It says `{cfg['mainline']}` (and, for a tools bead, the tools repo's "
        f"`{cfg['tools_mainline']}`) already satisfies the task. Your approval closes the bead with nothing merged, "
        "so check the claim, not the worker's word.",
        "", "## The task", bead.get("description", ""),
        "", "## Acceptance", bead.get("acceptance_criteria", ""),
        "", "## The worker's claim", meta.get("summary", "(none)"),
        "", "## How to review",
        f"- Read the files as they are on `{cfg['mainline']}` (`git show {cfg['mainline']}:path`, `git log "
        f"{cfg['mainline']}`), not as your checkout has them, and go through the acceptance point by point.",
        "- `approve` only when every point of the acceptance holds there now. Name what you checked in `summary`.",
        "- `findings` when any point does not hold or cannot be shown: say which, and what is missing (file, "
        "what to do). The worker is then run again to do the work.",
        "- You cannot edit or commit. You may run a single test file or a read-only command to check a claim.",
    ])


def _checks(cfg):
    import fart                                  # here, not at the top: fart imports this module
    return fart.checks(cfg)


def prompt(cfg, bead, context):
    meta = bead.get("metadata") or {}
    lines = [
        f"You are a factory worker on bead {bead['id']}: {bead['title']}",
        "", "## What to do", bead.get("description", ""),
        "", "## Acceptance", bead.get("acceptance_criteria", ""),
    ]
    if meta.get("guide"):
        lines += ["", f"Read `{meta['guide']}` before you change anything (AGENTS.md's topic guides rule)."]
    if bead.get("rulings"):
        lines += ["", "## The user's answers so far (they stand)", bead["rulings"],
                  "Act on these. Never ask the user anything they answer, in the same words or in others; a new "
                  "question must say what is new since them."]
    if context:
        lines += ["", "## This is a re-entry: what happened before", context,
                  f"Your earlier work is on this branch. The dispatcher merged `{cfg['mainline']}` into it before this "
                  "run (a section at the end of this prompt says so if that merge conflicted)."]
    lines += [
        "", "## Rules of a factory run",
        f"- You are in a worktree slot on branch `f/{bead['id']}`. Commit your work on it. Never merge to "
        f"`{cfg['mainline']}`, never push, never switch branch.",
        f"- Before you report `done`: run `{cfg['play_cmd']}` and the tests of what you touched; both must pass.",
        "- The queue is read-only for you (`bd show`, `bd list`, `bd ready`). Never run a `bd` write, by any route. "
        "Work you find goes in `new_beads`; a render you need goes in `art_requests`; a decision only the user "
        "can make goes in `question` with status `needs-user`.",
        "- An `art_requests` entry is a render the art director draws for you: `pack` (a directory you built under "
        f"`{os.path.join(cfg['wip'], 'packs')}/<pipeline>/<job>/` holding the message as `PROMPT.md` and the guide "
        "and reference images), `pipeline`, and `check`, one of: " + ", ".join(_checks(cfg)) + ". "
        "Commit your work so far, report `blocked`, and you are run again with the render's path when it is drawn.",
        "- A `new_beads` entry needs a description an agent with no context can work from, an acceptance, and "
        f"`areas` from this list only: {', '.join(fconfig.areas()['areas'])}. Set `signoff` true on one whose result the "
        "user must see before it merges (art, a look, a design call: it is filed with the `signoff` label), and "
        "`guide` to the `docs/agents/*.md` file its worker should read first. The same holds for the bead of an "
        "`on_answer` entry.",
        "- A new bead starts at the lowest priority (4); only the user raises one (the review site's priority box). "
        "Do not ask for a priority and do not say a task is urgent to get it run sooner.",
        "- Any bead may file follow-up work. Work that should exist whatever the user says goes in `new_beads`. "
        "Work that depends on the user's pick at a sign-off goes in `on_answer`: one entry per follow-up, "
        "`{\"decision\": N, \"option\": \"A\", \"bead\": {a `new_beads` entry}}`; the factory files the entries whose "
        "option the user picks for that decision (a plain `approve` picks every A) when the answer arrives. Give such "
        "a decision no other purpose, so an answer of letters alone merges without coming back to you. Never tell the "
        "user that someone must file beads by hand.",
        "- A plan is reviewed by Momus before the user sees it (the user's rule of 2026-12-26). When you write or "
        "substantially rewrite a plan (a `*_PLAN.md`, a design, a proposal or spec of work to be built, whatever its "
        "file name), run the `Oh-my-kiro-cli-all:momus` subagent on the finished plan alone (give it the file, not "
        "your reasoning; if that agent type is missing, a fresh general-purpose agent told to review the plan for "
        "clarity, verifiability and completeness as a strict critic), fix what it finds and run it again until it "
        "passes or only points you reject with a reason remain (three rounds at most), then write "
        f"`{os.path.join(cfg['wip'], 'review', 'factory', 'refs', bead['id'], 'momus.md')}`: the final verdict, each "
        "finding and what you did about it. Link it from `ref.md`. A plan reported without it is refused.",
        "- When the user must decide (status `needs-user`, or any bead labelled `signoff`), first write the "
        f"user's reference: `{os.path.join(cfg['wip'], 'review', 'factory', 'refs', bead['id'], 'ref.md')}` with "
        "its pictures beside it (standing rules, 'When the user must decide'). A run without it is refused.",
        "- The user approves a thing once. On a bead labelled `signoff`, finished work whose decisions the user "
        "must rule on is reported `done` (the sign-off asks them), never `needs-user`: `needs-user` is only for a "
        "question that stops the work. If the user's last answer above already approved what you now deliver "
        "(every decision on its option A, or 'approve') and this run only records that ruling, set "
        "`signoff_answered: true`: the factory checks the answer and does not ask again.",
        "- If you cannot stop a dev server you started, say nothing of it to the user: the factory stops it when "
        "the run ends.",
        f"- A capture of the running game: start the dev server yourself (`npx vite --port <a free port> --strictPort "
        f"--host 127.0.0.1 &`), then run exactly `{os.path.join(cfg['here'], 'fshot')} \"http://127.0.0.1:<port>/?mute=1&scenario=<id>\" "
        "--wait 1500 --shot <file.png>` as its own command (no `cd`, pipe or `&&` in the same call: only that form "
        "leaves the sandbox, where a browser cannot start). Steps run in order: `--size WxH` first, then any of "
        "`--wait MS`, `--press KEY`, `--click X,Y`, `--shot FILE` (shots go under the wip folder or /tmp). The "
        "run does not end while the server is alive: stop it (kill its process) as soon as your last capture is "
        "taken, and before you report.",
        "- You cannot remove a worktree or a branch (your sandbox and permissions refuse it). When the task is to "
        "remove merged ones, report `needs-user` with `housekeeping`: `{\"remove\": [{\"repo\": \"game\" or \"tools\", "
        "\"worktree\": absolute path, \"branch\": name}], \"close\": true when the bead is nothing else}`, and a "
        "reference whose option A of every decision is to remove them. On the user's approval the dispatcher runs "
        "`git worktree remove` and `git branch -d` itself; it refuses a worktree that is not clean, a branch not "
        f"merged into `{cfg['mainline']}`, the main checkout and the factory's `f-*` worktrees, and tells you why.",
        "- Balance guardrails are re-baselined with a note and listed in `guardrails`, never asked.",
        "- If the task must wait for another bead (its text says \"after X is on mainline\", or it builds on work "
        "that is not merged), find that bead (`bd list --status open`, `bd list --status in_progress`, `bd show ID`; "
        "reads only) and report `blocked` with its id in `waits_on`: you are run again when it closes, and nobody "
        "is asked. If no bead does that work, file it in `new_beads` with `blocks_me`. Never report `blocked` with "
        "neither, and never ask the user whether to wait.",
        "- If the task is already satisfied on mainline (a duplicate, or another bead did it), change nothing and "
        "report `already-done`: say in `summary` which commit or file shows each acceptance point (the gate may be "
        "`not-run`). A reviewer checks the claim; never use it for work that is only partly there.",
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
    tools = kind in ("worker", "reviewer") and wants_tools(bead)
    wt_name = {"reviewer": "f-review", "art": "", "triage": ""}.get(kind, f"f-slot-{slot}")
    os.write(fd, json.dumps(settings(cfg, kind, tools)).encode())
    os.close(fd)
    with open(os.path.join(cfg["here"], "schema", {"reviewer": "review.json", "art": "art.json", "triage": "triage.json"}.get(kind, "result.json"))) as f:
        schema = f.read()
    if kind == "art":
        import fart                              # here, not at the top: fart imports this module
        text = fart.prompt(cfg, bead)
    elif kind == "triage":
        text = bead["triage_prompt"]
    else:
        text = review_prompt(cfg, bead) if kind == "reviewer" else prompt(cfg, bead, context)
    if tools:
        twt = tools_wt(cfg, wt_name)
        text += "\n\n## The tools repo\n" + (
            f"This bead has `area:tools`. The worker's tools-repo change is checked out (detached) at `{twt}`: read it "
            f"with `git diff {cfg['tools_mainline']}...HEAD` there, and review it with the game repo's diff."
            if kind == "reviewer" else
            f"This bead has `area:tools`: the tools repo is checked out for you at `{twt}` on the same branch name "
            f"(`{(bead.get('metadata') or {}).get('branch') or 'f/' + bead['id']}`). Make tools changes there and commit "
            f"them there; run the game's tools with `TF_GAME_REPO` set to your game worktree. Never write to "
            f"`{cfg['tools_repo']}` itself (the live tools). A change under `factory/` is made and tested on this "
            "branch like any other and is not a question for the user (their ruling of 2026-12-24): the integrate "
            "step leaves a branch that touches `factory/` unmerged and puts a notice on the page, and the user or "
            "an interactive session merges it by hand. Say in `summary` that the tools branch waits for that merge. "
            "For a change under `factory/` run only the tests you touched or added and the cases of the code you "
            "changed (`python3 -I factory/tests/test_factory.py Case.test_name ...`, each under `timeout`); never "
            "the whole factory suite, which does not fit in a run and is run at the hand merge. Say in `summary` "
            "which tests you ran. "
            "A bead may be done with commits in either repo or both.")
    mcp = ["--mcp-config", cfg["browser_mcp"], "--strict-mcp-config"] if kind == "art" else ["--strict-mcp-config", "--no-chrome"]
    job = {
        "bead": bead["id"], "kind": kind, "rundir": rundir, "repo": cfg["repo"], "mainline": cfg["mainline"],
        "worktree": wt_name, "auth_patterns": cfg.get("auth_patterns") or [],
        "tools_repo": cfg["tools_repo"] if tools else "", "tools_mainline": cfg["tools_mainline"],
        "branch": (bead.get("metadata") or {}).get("branch") or f"f/{bead['id']}",
        "npm_ci": cfg["npm_ci"] and kind == "worker", "limit": cfg["limits"]["reviewer" if kind == "triage" else kind], "wrap": cfg["wrap"],
        "actor": {"reviewer": "reviewer", "art": "art-director", "triage": "triage"}.get(kind, f"worker-{slot}"),
        "cmd": cfg["claude_cmd"] + [
            "-p", text, "--output-format", "json", "--json-schema", schema,
            "--setting-sources", "project", "--settings", spath, *mcp,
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
