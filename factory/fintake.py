"""Intake (PLAN.md 8): the nightly's red checks become priority 0 beads, and bare notes (`lane:triage`) are
written up by a read-only triage run into beads a worker can take."""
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
    """Read the newest line of verify/latest.txt once; a RED report files one bead per failed check that has no
    open bead yet, a GREEN one lifts `--ignore-nightly`. Returns log lines."""
    try:
        with open(os.path.join(cfg["wip"], "verify", "latest.txt")) as f:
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
    body = "\n\n".join(f"### {b['id']} (priority {b.get('priority', 2)}): {b['title']}\n{b.get('description', '')}" for b in beads)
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
        "`priority` (keep the note's unless it is clearly wrong: 0 broken play, 1 a playtest finding, 2 default, "
        "3-4 later), `signoff` true when the user must see the result before it merges (art, a look, a design "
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
    for b in beads:
        q.hold(b["id"])
        q.set_phase(b["id"], "running", "triage")
    lead = dict(beads[0], triage_prompt=prompt(cfg, beads))
    child = fruns.start(cfg, lead, "triage", "", kind="triage")
    child["beads"] = [b["id"] for b in beads]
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
        fails = ((q.show(bid).get("metadata") or {}).get("fails") or 0) + (0 if e else 1)
        if not e:                                # the run died or skipped it: once more, then the user
            q.meta(bid, {"fails": fails})
            if fails < cfg["max_fails"]:
                _back(q, bid, "triage did not answer")
                done.append(f"{bid} again")
                continue
            e = {"action": "ask", "question": "Triage could not write this note up in two runs. Say more about what you want, or `drop`."}
        if e["action"] == "drop":
            q.bd("close", bid, "--reason", "dropped at triage: " + e.get("why", "duplicate or already done"), "--force")
            done.append(f"{bid} dropped")
        elif e["action"] == "ready" and e.get("acceptance") and e.get("areas") and all(a in known for a in e["areas"]):
            args = ["update", bid, "-d", e.get("description") or bead.get("description", ""), "--acceptance", e["acceptance"],
                    "--remove-label", "lane:triage", "--add-label", "lane:code", "-p", str(min(4, max(0, int(e.get("priority", 2)))))]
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
