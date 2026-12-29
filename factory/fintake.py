"""Intake (PLAN.md 8): the nightly's red checks become priority 0 beads, and bare notes (`lane:triage`) are
written up by a read-only triage run into beads a worker can take."""
import json
import os
import re
import time

import fconfig
import fqueue
import fruns
import fstate

BATCH = 5                    # notes per triage run
ROW = re.compile(r"^\|\s*([a-z0-9_-]+)\s*\|\s*FAIL\s*\|[^|]*\|[^|]*\|(.*)\|\s*$")


# the nightly --------------------------------------------------------------------------------------------------
def ignore_file(cfg):
    return os.path.join(cfg["factory_dir"], "IGNORE_NIGHTLY")


def nightly(cfg, q, state):
    """Read the newest line of verify/nightly.txt once; a RED report files one bead per failed check that has no
    open bead yet, a GREEN one lifts `--ignore-nightly`. Returns log lines.

    nightly.txt is written by nightly/nightly-verify.sh alone, one line per run of its own. latest.txt is not read:
    every run of the game's scripts/verify.sh under the verify root appends there (a worker's, the integrate step's,
    on any branch, with any --only), and on 2026-12-29 a worker's red side run was filed as a red nightly."""
    try:
        with open(os.path.join(cfg["wip"], "verify", "nightly.txt")) as f:
            last = [ln for ln in f.read().splitlines() if ln.strip()][-1]
    except (FileNotFoundError, IndexError):
        return []
    if last == state.get("nightly_seen"):
        return []
    state["nightly_seen"] = last
    parts = last.split()
    if len(parts) < 5:
        return []
    status, commit, report = parts[2], parts[3], parts[4]
    if status == "GREEN":
        if os.path.exists(ignore_file(cfg)):
            os.remove(ignore_file(cfg))
        return [f"nightly: green at {commit}"]
    try:
        with open(os.path.join(report, "report.md")) as f:
            text = f.read()
    except FileNotFoundError:
        return [f"nightly: red at {commit}, but {report}/report.md is missing"]
    rng = re.search(r"range `([^`]+)`", text)
    open_checks = {lab.split(":", 1)[1] for b in q.listing("--status", "open") + q.listing("--status", "in_progress")
                   for lab in fqueue.labels(b) if lab.startswith("nightly:")}
    lines = []
    for ln in text.splitlines():
        m = ROW.match(ln)
        if not m or m.group(1) in open_checks:
            continue
        check, first = m.group(1), m.group(2).strip()
        bid = q.create(
            f"Nightly verify is red: {check}",
            f"The nightly `npm run verify` of {' '.join(parts[:2])} at {commit} failed its `{check}` check. First failure "
            f"lines: {first}\nLog: {os.path.join(report, check + '.log')} (report: {report}/report.md). Commit range since the "
            f"last green: {rng.group(1) if rng else 'unknown'}. Find the cause (a real defect is fixed, never relaxed; a "
            "balance guardrail is re-baselined with a note; a test that only timed out under load gets a bound that "
            f"fits, with the measured time). Do not run the whole verify suite: `npm run verify -- --only {check}` is "
            "run by the integrate step on your branch before it merges.",
            f"`npm run verify -- --only {check}` passes on the branch (the integrate step runs it), and `npm run play` passes.",
            ["lane:code", "area:tests-infra", f"nightly:{check}"], 0, kind="bug")
        lines.append(f"nightly: red {check} at {commit} -> {bid}")
    return lines or [f"nightly: red at {commit}, every failed check already has a bead"]


def red_checks(q, beads=None):
    """{check: bead id} of the open nightly beads; the integrate step batches only these while any is open."""
    rows = beads if beads is not None else q.listing("--status", "open") + q.listing("--status", "in_progress")
    return {lab.split(":", 1)[1]: b["id"] for b in rows for lab in fqueue.labels(b) if lab.startswith("nightly:")}


# triage -------------------------------------------------------------------------------------------------------
def notes(q):
    out = [b for b in q.ready() if "lane:triage" in fqueue.labels(b) and not fqueue.phase(b)]
    return sorted(out, key=lambda b: (b.get("priority", 2), b.get("created_at", "")))


def prompt(cfg, beads):
    areas = fconfig.areas()["areas"]
    def one(b):
        text = f"### {b['id']} (priority {b.get('priority', 2)}): {b['title']}\n{b.get('description', '')}"
        if "draft" in fqueue.labels(b):
            text += ("\n\n(For review: the user reads your write-up and approves, edits or remarks on it before it is "
                     "queued. The text above is the conversation, the user's newest remark last.)")
            old = (b.get("metadata") or {}).get("draft")
            if old:
                text += ("\nYour earlier draft, which the user's newest remark is about. Change what the remark asks "
                         "and keep the rest:\n" + json.dumps(old, indent=1))
        return text
    body = "\n\n".join(one(b) for b in beads)
    return "\n".join([
        "You are the factory's triage run. Each note below is a task someone filed in a few words. Read the game "
        "repo (you are in its main checkout, read-only) and write each one up so that a worker with no other "
        "context can do it. You change nothing: your answer is the structured list.",
        "", "## The notes", body,
        "", "## For each note, one entry",
        "- `ready`: give `title` (imperative, under 100 characters), `description` (what and why, the files and "
        "functions involved as you found them, the scenario id or command that shows the problem), `acceptance` "
        "(commands and what they must show; always ends with `npm run play` passes), `areas` from this list only: "
        f"{', '.join(areas)} (the areas whose files the change touches; `tools` if it changes the tools repo), "
        "`priority` (keep the note's: a new task starts at 4, the lowest, and the user raises it; give 0 only "
        "for broken play and never 1 to 3 on your own), `signoff` true when the user must see the result before it merges (art, a look, a design "
        "call), and `guide` (the `docs/agents/*.md` file of the area, from AGENTS.md's table) when one fits.",
        "- `ask`: the note cannot be written up without the user: it is ambiguous in a way the code does not "
        "settle, or it is larger than about a day's work and needs a plan first. Give `question`: what you need "
        "to know, with the options you see and your recommendation. Do not guess a design ruling.",
        "- `drop`: it is already done on `" + cfg["mainline"] + "` or duplicates an open bead (`bd list --status open`); "
        "say which in `why`.",
        "- Split nothing and merge nothing: one entry per note id, no new ids.",
    ])


def maybe_start(cfg, q, state):
    if any(c["kind"] == "triage" for c in state["children"].values()):
        return ""
    beads = [b for b in notes(q) if b["id"] not in state["children"]][:BATCH]
    if not beads:
        return ""
    before = {b["id"]: {"phase": fqueue.phase(b) or "", "status": b.get("status", "open")} for b in beads}
    for b in beads:
        q.hold(b["id"])
        q.set_phase(b["id"], "running", "triage")
    lead = dict(beads[0], triage_prompt=prompt(cfg, beads))
    child = fruns.start(cfg, lead, "triage", "", kind="triage")
    child["beads"] = [b["id"] for b in beads]
    child["before"] = before
    state["children"][beads[0]["id"]] = child
    fstate.save(cfg, state)
    return f"triage started on {', '.join(child['beads'])}"


def _back(q, bid, why):
    """Back to an open bead with no phase (a note again, or a ready bead)."""
    q.reopen(bid)
    for lab in fqueue.labels(q.show(bid)):
        if lab.startswith("phase:"):
            q.bd("update", bid, "--remove-label", lab)


def apply(q, cfg, bead, res, child):
    """Apply a triage run's list; returns one line for the log."""
    known = fconfig.areas()["areas"]
    by_id = {e.get("id"): e for e in (res.get("structured") or {}).get("beads") or []}
    done = []
    for bid in child.get("beads", [bead["id"]]):
        e = by_id.get(bid)
        full = q.show(bid)
        fails = ((full.get("metadata") or {}).get("fails") or 0) + (0 if e else 1)
        if not e:                                # the run died or skipped it: once more, then the user
            q.meta(bid, {"fails": fails})
            if fails < cfg["max_fails"]:
                _back(q, bid, "triage did not answer")
                done.append(f"{bid} again")
                continue
            e = {"action": "ask", "question": "Triage could not write this note up in two runs. Say more about what you want, or `drop`."}
        if e["action"] == "drop" and "draft" in fqueue.labels(full):    # the user's own request never vanishes unseen
            q.gate(bid, "The agent would not file this: " + e.get("why", "it is a duplicate or already done") +
                   " Answer `drop` to close it, or say what is still missing and the agent writes it up.")
            q.reopen(bid)
            q.set_phase(bid, "waiting-user", "triage would drop")
            done.append(f"{bid} asks (would drop)")
        elif e["action"] == "drop":
            q.bd("close", bid, "--reason", "dropped at triage: " + e.get("why", "duplicate or already done"), "--force")
            done.append(f"{bid} dropped")
        elif (e["action"] == "ready" and e.get("acceptance") and e.get("areas") and all(a in known for a in e["areas"])
              and "draft" in fqueue.labels(full)):          # filed for review: the user approves or edits the write-up first
            draft = {"title": (e.get("title") or full["title"])[:120], "description": e.get("description") or full.get("description", ""),
                     "acceptance": e["acceptance"], "areas": e["areas"], "priority": min(4, max(0, int(e.get("priority", 4)))),
                     "signoff": bool(e.get("signoff")), "guide": e.get("guide", "")}
            q.meta(bid, {"draft": draft, "fails": 0})
            q.gate(bid, f"{DRAFT_ASK} {draft['title']}")
            q.reopen(bid)
            q.set_phase(bid, "waiting-user", "draft")
            done.append(f"{bid} drafted")
        elif e["action"] == "ready" and e.get("acceptance") and e.get("areas") and all(a in known for a in e["areas"]):
            args = ["update", bid, "-d", e.get("description") or bead.get("description", ""), "--acceptance", e["acceptance"],
                    "--remove-label", "lane:triage", "--add-label", "lane:code", "-p", str(min(4, max(0, int(e.get("priority", 4)))))]
            for a in e["areas"]:
                args += ["--add-label", f"area:{a}"]
            if e.get("signoff"):
                args += ["--add-label", "signoff"]
            if e.get("title"):
                args += ["--title", e["title"][:120]]
            q.bd(*args)
            q.meta(bid, {"guide": e.get("guide", ""), "triaged": time.strftime("%Y-%m-%d"), "fails": 0})
            _back(q, bid, "triaged")
            done.append(f"{bid} ready")
        else:
            q.gate(bid, e.get("question") or "Triage could not give this note an acceptance and areas. Say more, or `drop`.")
            q.reopen(bid)
            q.set_phase(bid, "waiting-user", "triage asks")
            done.append(f"{bid} asks")
    return "triage: " + ", ".join(done)


DRAFT_ASK = "Draft task for your review:"


def draft_answer(q, bid, form):
    """The user's word on a drafted task (the site's draft page, through `factory draft`): approve it as edited
    into the queue, send it back to triage with a remark, or reject it. Returns one line."""
    full = q.show(bid)
    gates = fqueue.gates(full, "open")
    meta = full.get("metadata") or {}
    if "draft" not in fqueue.labels(full) or not gates or not meta.get("draft"):
        raise ValueError(f"{bid} has no draft waiting on the user")
    gate = gates[-1]
    if form.get("gate") and form["gate"] != gate["id"]:
        raise ValueError("this page is out of date: the draft changed. Reload it.")
    action, remark = form.get("action"), (form.get("note") or "").strip()
    if action == "reject":
        q.resolve_gate(gate["id"], "reject: " + (remark or "not wanted"))
        q.bd("close", bid, "--reason", "rejected by the user as a draft: " + remark[:300], "--force")
        return f"{bid}: draft rejected, closed"
    if action == "revise":
        if not remark:
            raise ValueError("say what the agent should change")
        q.resolve_gate(gate["id"], "revise: " + remark)
        q.bd("update", bid, "-d", (full.get("description") or "") + f"\n\nThe user's remark on the draft ({time.strftime('%Y-%m-%d %H:%M')}): {remark}")
        _back(q, bid, "draft remark")
        return f"{bid}: draft sent back to triage with the user's remark"
    if action != "approve":
        raise ValueError("action is approve, revise or reject")
    known = fconfig.areas()["areas"]
    title, desc, acc = (str(form.get(k) or "").strip() for k in ("title", "desc", "acceptance"))
    areas = [str(a) for a in form.get("areas") or []]
    prio = int(form.get("priority", meta["draft"].get("priority", 4)))
    if not title or not desc or not acc:
        raise ValueError("a task needs a title, a description and an acceptance")
    if not areas or any(a not in known for a in areas):
        raise ValueError(f"choose at least one area from: {', '.join(known)}")
    if not 0 <= prio <= 4:
        raise ValueError("priority is 0 to 4")
    q.resolve_gate(gate["id"], "approve: the draft, as the user left it")
    args = ["update", bid, "--title", title[:160], "-d", desc, "--acceptance", acc, "-p", str(prio),
            "--remove-label", "lane:triage", "--remove-label", "draft", "--add-label", "lane:code"]
    for a in areas:
        args += ["--add-label", f"area:{a}"]
    if form.get("signoff"):
        args += ["--add-label", "signoff"]
    q.bd(*args)
    q.meta(bid, {"guide": meta["draft"].get("guide", ""), "triaged": time.strftime("%Y-%m-%d"), "note": (full.get("description") or "")[:2000]})
    _back(q, bid, "draft approved")
    return f"{bid}: draft approved -> ready"


def answered(q):
    """A triage question the user answered goes back to triage with the answer in its description."""
    lines = []
    for b in q.ready():
        if "lane:triage" in fqueue.labels(b) and fqueue.phase(b) == "waiting-user":
            full = q.show(b["id"])
            if fqueue.gates(full, "open"):
                continue
            closed = fqueue.gates(full, "closed")
            answer = closed[-1].get("close_reason", "") if closed else ""
            if answer.strip().lower().startswith(("drop", "reject")):
                q.bd("close", b["id"], "--reason", "dropped by the user at triage: " + answer, "--force")
                lines.append(f"{b['id']}: dropped by the user")
                continue
            q.bd("update", b["id"], "-d", (b.get("description") or "") + f"\n\nThe user's answer to triage ({time.strftime('%Y-%m-%d')}): {answer}")
            _back(q, b["id"], "answered")
            lines.append(f"{b['id']}: answered -> triage")
    return lines
