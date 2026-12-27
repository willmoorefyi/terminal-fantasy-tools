"""The art lane (PLAN.md 7): one art-director run at a time holds the browser and draws one render request.

A request is a ready `lane:art` bead whose metadata names a pack directory, a pipeline and a check id. The run
renders in the user's Chrome through the browser MCP, the dispatcher checks the delivered file again and closes
the bead, which unblocks the bead that asked. The browser has one holder: `browser.lock.d`."""
import json
import re
import os
import shutil
import subprocess
import time

import fqueue
import fruns
import fstate

HERE = os.path.dirname(os.path.abspath(__file__))


# the browser lock ---------------------------------------------------------------------------------------------
def _lock(cfg):
    return os.path.join(cfg["factory_dir"], "browser.lock.d")


def holder(cfg):
    """Who holds the browser: {'who', 'pid'} or None. A run's hold ends with its pid; a session's (pid 0) is
    ended by `factory browser release`."""
    try:
        with open(os.path.join(_lock(cfg), "who.json")) as f:
            h = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return None
    if h.get("pid") and not fstate.alive(h["pid"]):
        release(cfg)
        return None
    return h


def take(cfg, who, pid=0):
    h = holder(cfg)
    if h:
        return False
    os.makedirs(_lock(cfg), exist_ok=True)
    with open(os.path.join(_lock(cfg), "who.json"), "w") as f:
        json.dump({"who": who, "pid": pid, "at": time.strftime("%Y-%m-%d %H:%M:%S")}, f)
    return True


def release(cfg):
    shutil.rmtree(_lock(cfg), ignore_errors=True)


def cleared_file(cfg):
    """A line the user (or an interactive session on their word) leaves for the art director: a quota lifted, a
    plan upgraded. It joins the prompt as written."""
    return os.path.join(cfg["factory_dir"], "art", "quota-cleared.txt")


def pause_file(cfg):
    return os.path.join(cfg["factory_dir"], "PAUSE.art")


# checks -------------------------------------------------------------------------------------------------------
def checks(cfg):
    with open(os.path.join(HERE, "art_checks.json")) as f:
        table = {k: v for k, v in json.load(f).items() if not k.startswith("_")}
    table.update(cfg.get("art_checks") or {})
    return table


def run_check(cfg, check_id, render, pack):
    """Run a named check on a delivered render; returns (passed, the output's tail)."""
    argv = [a.format(render=render, pack=pack, tools=os.path.dirname(HERE), game=cfg["repo"]) for a in checks(cfg)[check_id]]
    try:
        p = subprocess.run(argv, capture_output=True, text=True, timeout=600,
                           env=dict(os.environ, TF_GAME_REPO=cfg["repo"], TF_WIP_DIR=cfg["wip"]))
    except (subprocess.TimeoutExpired, OSError) as e:
        return False, f"the check did not run: {e}"
    return p.returncode == 0, (p.stdout + p.stderr)[-1500:]


def normalise(cfg, ar):
    """A worker's art request as the bead's metadata: the pack path expanded, and a check that is not a known id
    replaced by the plain `image` check with the worker's words kept as a note for the art director (the measured
    check is then the importing worker's)."""
    pack = os.path.expanduser(ar["pack"].replace("$TF_WIP_DIR", cfg["wip"]).replace("${TF_WIP_DIR}", cfg["wip"])).rstrip("/")
    known = ar.get("check") in checks(cfg)
    return {"pack": pack, "pipeline": ar["pipeline"], "check": ar["check"] if known else "image",
            "check_note": "" if known else str(ar.get("check", ""))[:1500], "route": ar.get("route", "")}


# the run ------------------------------------------------------------------------------------------------------
def render_dir(cfg, bead):
    meta = bead.get("metadata") or {}
    return os.path.join(cfg["wip"], "renders", meta.get("pipeline", "misc"), os.path.basename(meta.get("pack", "").rstrip("/")) or bead["id"])


def prompt(cfg, bead):
    meta = bead.get("metadata") or {}
    tools = os.path.dirname(HERE)
    out = render_dir(cfg, bead)
    check = " ".join(a.format(render="{the render}", pack=meta["pack"], tools=tools, game=cfg["repo"]) for a in checks(cfg)[meta["check"]])
    return "\n".join([
        f"You are the factory's art director on render request {bead['id']}: {bead['title']}",
        "You hold the only browser session (the `playwright-chrome` tools drive the user's own Chrome, signed in "
        "to ChatGPT and Gemini). You render and check; you do not judge design, cut, import, commit or approve.",
        "", "## The request", bead.get("description", ""),
        f"- Pack directory: `{meta['pack']}` (the prompt, the guide and reference images, the layout).",
        f"- Pipeline: `{meta['pipeline']}`. Route: `{meta.get('route') or 'the pipeline default: ChatGPT first, Gemini as the fallback'}`.",
        f"- Check: `{check}` (exit 0 passes).",
        (f"- The requester will also measure this at import; aim for it and say in `notes` what you saw: {meta['check_note']}"
         if meta.get("check_note") else ""),
        f"- Deliver renders to `{out}` as `a1.png`, `a2.png`, ... and append one JSON line per attempt to "
        "`ledger.jsonl` there (attempt, route, chat URL, the prompt's sha256, the check's result).",
        f"- At most {meta.get('limit', 3)} renders. Every attempt is kept.",
        (f"- Earlier attempts and their faults: {meta['failure']}" if meta.get("failure") else ""),
        "", "## How",
        f"- The sending scripts and their rules are in the tools repo `{tools}`: `hw/webui/README.md` (heroes, "
        "the ChatGPT and Gemini snippets, `cgrab.sh` / `grab.sh` for the download), `items/README.md` (item cards), "
        "`specs/` (prompt rules). Read the one for this pipeline before you send anything. The pack's own "
        "`PROMPT.md` or `prompt.txt` is the message to send, with the pack's guide images attached.",
        "- Browser etiquette, without exception: never `bringToFront`, never open a new tab or window (navigate "
        "the existing tab), start a ChatGPT chat from the \"game\" project page, upload through "
        f"`{cfg['repo']}/.playwright-mcp/up/`, move only your own files out of `~/Downloads`.",
        "- Normalise a render to the guide's size before the check; never reject for size alone. On a failed "
        "check, re-render with a targeted prompt that names the fault.",
        "- Never call a paid image API. Do not edit tracked files of either repo, and run no git or `bd` write.",
        *(["- " + open(cleared_file(cfg)).read().strip()] if os.path.exists(cleared_file(cfg)) else []),
        "", "## Result",
        "- `done`: `best` is the passing render's path, `attempts` lists every attempt.",
        "- `failed`: no attempt passed within the limit; say what each fault was.",
        "- `deferred`: the provider refused for quota in this run; give `provider` and `defer_until` (local time, "
        "`YYYY-MM-DD HH:MM`) and try the fallback route first if the request allows it. A refusal recorded "
        "earlier (a ledger line, a pack note, a README's date, an older deferral) is history, not the present: the "
        "user's plan and quota change. Never defer without sending this request in the browser now and reading "
        "the provider's own refusal; quote its words in `summary`.",
        "- `needs-user`: a sign-in prompt, a CAPTCHA, Chrome not running or the extension not connected; say "
        "which in `question`. Do not try to get round any of these.",
    ])


def requests(q):
    """Ready render requests, by priority then age."""
    out = [b for b in q.ready() if "lane:art" in fqueue.labels(b) and (b.get("metadata") or {}).get("pack")]
    return sorted(out, key=lambda b: (b.get("priority", 2), b.get("created_at", "")))


def _ask(q, bid, text, phase_reason):
    q.gate(bid, text)
    q.reopen(bid)
    q.set_phase(bid, "waiting-user", phase_reason)


def maybe_start(cfg, q, state):
    """Start the art director on the next request when the browser is free; returns a log line or ''."""
    if any(c["kind"] == "art" for c in state["children"].values()) or holder(cfg) or os.path.exists(pause_file(cfg)):
        return ""
    if not os.path.exists(cfg["browser_mcp"]):
        return ""
    for bead in requests(q):
        meta = bead["metadata"]
        if bead["id"] in state["children"]:
            continue
        if meta.get("check") not in checks(cfg) or not os.path.isdir(meta["pack"]):
            _ask(q, bead["id"], f"This render request cannot start: its check `{meta.get('check')}` is not in "
                 f"art_checks.json, or its pack `{meta['pack']}` is missing.", "bad request")
            return f"{bead['id']}: bad render request -> waiting-user"
        os.makedirs(render_dir(cfg, bead), exist_ok=True)
        before = {bead["id"]: {"phase": fqueue.phase(bead) or "", "status": bead.get("status", "open")}}
        q.hold(bead["id"])
        q.set_phase(bead["id"], "running", "art director")
        child = dict(fruns.start(cfg, bead, "art", "", kind="art"), before=before)
        take(cfg, f"art director on {bead['id']}", child["pid"])
        state["children"][bead["id"]] = child
        fstate.save(cfg, state)
        return f"{bead['id']}: art director started"
    return ""


def apply(q, cfg, bead, res, child):
    """Apply an art director's result; returns one line for the log."""
    release(cfg)
    bid = bead["id"]
    meta = bead.get("metadata") or {}
    s = res.get("structured") or {}
    q.meta(bid, {"run": child["rundir"], "cost": round((meta.get("cost") or 0) + (res.get("cost") or 0), 4),
                 "summary": s.get("summary", "")[:2000]})
    status = s.get("status")
    if status == "done":
        best = s.get("best") or ""
        inside = os.path.realpath(best).startswith(os.path.realpath(render_dir(cfg, bead)) + os.sep)
        ok, text = run_check(cfg, meta["check"], best, meta["pack"]) if inside and os.path.exists(best) else (False, f"no render at {best}")
        with open(os.path.join(render_dir(cfg, bead), "ledger.jsonl"), "a") as f:
            f.write(json.dumps({"by": "dispatcher", "file": best, "check": "pass" if ok else "fail",
                                "at": time.strftime("%Y-%m-%d %H:%M:%S")}) + "\n")
        if ok:
            q.meta(bid, {"render": best, "fails": 0, "failure": ""})
            q.close(bid, f"rendered: {best}")
            return f"{bid}: rendered ({os.path.basename(best)}), check passes"
        status, s = "failed", dict(s, summary=f"the dispatcher's own run of the check failed on {best}: {text}")
    if status == "deferred":
        until = s.get("defer_until") or time.strftime("%Y-%m-%d %H:%M", time.localtime(time.time() + 3600))
        ledger = os.path.join(cfg["factory_dir"], "art")
        os.makedirs(ledger, exist_ok=True)
        with open(os.path.join(ledger, "quota.jsonl"), "a") as f:
            f.write(json.dumps({"provider": s.get("provider", ""), "until": until, "bead": bid}) + "\n")
        q.reopen(bid)
        # bd reads `YYYY-MM-DD HH:MM` as natural language (and gets a time in the past); it wants the full ISO form.
        m = re.match(r"(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2})(:\d{2})?", until)
        when = f"{m.group(1)}T{m.group(2)}{m.group(3) or ':00'}" if m else "+1h"
        try:
            q.bd("update", bid, "--defer", when)
        except fqueue.QueueError as e:
            print(f"factory: {bid}: defer to {when} refused ({e}); deferring one hour")
            q.bd("update", bid, "--defer", "+1h")
        q.set_phase(bid, "deferred", f"{s.get('provider', 'provider')} quota until {until}")
        return f"{bid}: deferred to {until} ({s.get('provider', 'quota')})"
    if status == "needs-user":
        text = s.get("question") or s.get("summary") or "the browser needs you"
        with open(pause_file(cfg), "w") as f:
            f.write(f"{bid}: {text}\n")
        _ask(q, bid, f"The art lane is paused: {text} Put it right, then answer `ready` (or anything): "
             "the lane resumes on your answer.", "browser needs the user")
        return f"{bid}: the browser needs the user -> art lane paused"
    fails = (meta.get("fails") or 0) + 1
    fail = s.get("summary") or res.get("error") or "the art director's run did not report"
    attempts = "; ".join(f"{os.path.basename(a.get('file', '?'))} ({a.get('route')}): {a.get('notes', a.get('check'))}" for a in s.get("attempts") or [])
    q.meta(bid, {"fails": fails, "failure": (fail + (" Attempts: " + attempts if attempts else ""))[:3000]})
    if fails < cfg["max_fails"] and not child.get("stopped"):
        q.reopen(bid)
        q.set_phase(bid, "rework", "render failed")
        return f"{bid}: render failed ({fail[:80]}) -> again"
    q.meta(bid, {"fails": 0})
    _ask(q, bid, f"No render passed its check in {fails} runs. Last: {fail[:300]} The attempts are in "
         f"{render_dir(cfg, bead)}. Answer what to change in the pack or the prompt, or `drop`.", "render limit")
    return f"{bid}: render failed {fails} times -> waiting-user"


def resume_if_answered(cfg, q):
    """The art lane's pause ends when the user answers the gate of the bead that raised it."""
    try:
        with open(pause_file(cfg)) as f:
            bid = f.read().split(":", 1)[0].strip()
    except FileNotFoundError:
        return ""
    if fqueue.gates(q.show(bid), "open"):
        return ""
    os.remove(pause_file(cfg))
    return f"art lane resumed ({bid} answered)"
