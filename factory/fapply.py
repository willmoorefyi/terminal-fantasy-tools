"""Applying a finished run to its bead: the transitions of PLAN.md 3.2. Only the dispatcher calls this."""
import os
import re
import subprocess

import fart
import fconfig
import fhouse
import fpage
import fqueue


def _fail_text(res):
    s = res.get("structured") or {}
    if res.get("error"):
        return res["error"]
    if res.get("timed_out"):
        return "the run passed its time limit"
    if s.get("status") == "failed":
        return "the worker reported failed: " + s.get("summary", "")
    if s.get("status") == "done" and (s.get("gate") or {}).get("play") != "pass":
        return "the worker reported done but the play gate did not pass: " + s.get("summary", "")
    if s.get("status") == "done" and not res.get("ahead") and not res.get("tools_ahead"):
        return "the worker reported done but its branch has no commit ahead of mainline (in either repo)"
    if s.get("status") == "already-done" and (res.get("ahead") or res.get("tools_ahead") or res.get("dirty")):
        return ("the worker reported already-done but left commits or uncommitted files: already-done means "
                "mainline satisfies the task with no change at all (report `done` for a change)")
    if not s:
        return f"the run ended (exit {res.get('exit')}) without a structured result"
    return ""


def _asked(gate):
    return (gate.get("description") or "").split("Reason:", 1)[-1].strip()


def rulings(q, full):
    """Every answer the user has given on this bead, and on the bead it was filed from, oldest first: they go into
    every later prompt (worker and reviewer), whatever sent the bead back, so nothing is asked twice."""
    out = []
    parent = (full.get("metadata") or {}).get("parent")
    rows = [(parent, q.show(parent))] if parent else []
    for bid, b in rows + [(full["id"], full)]:
        for g in fqueue.gates(b, "closed"):
            answer = (g.get("close_reason") or "").strip()
            if answer:
                out.append(f"- ({bid}) Asked: {' '.join(_asked(g).split())[:400]}\n  The user: {answer[:900]}")
    return "\n".join(out)


def _same_question(full, text):
    """The user's answer to this very question, if they have given one on this bead; else ''."""
    want = " ".join(text.split()).lower()
    for g in reversed(fqueue.gates(full, "closed")):
        if " ".join(_asked(g).split()).lower() == want and (g.get("close_reason") or "").strip():
            return g["close_reason"].strip()
    return ""


def _on_mainline(cfg, row):
    """True when a closed bead's branch is merged into `mainline` (a merged branch is deleted by the batch, so a
    branch that is gone counts; a bead that never had one, a render request or a note, has nothing to merge)."""
    branch = (row.get("metadata") or {}).get("branch") or f"f/{row['id']}"
    def git(*args):
        return subprocess.run(["git", "-C", cfg["repo"], *args], capture_output=True, text=True).returncode
    if git("rev-parse", "-q", "--verify", f"refs/heads/{branch}") != 0:
        return True
    return git("merge-base", "--is-ancestor", branch, cfg["mainline"]) == 0


def wait_over(q, cfg, bid):
    """Whether a bead that others wait on is finished for them: closed AND its branch on `mainline`. Phase
    `approved` (in progress, waiting for a batch) is not: the work is not on mainline yet. Returns '' when it is
    over, else why not."""
    row = q.show(bid)
    if row.get("status") != "closed":
        return f"{bid} is not closed ({row.get('status')}, phase {fqueue.phase(row) or 'none'})"
    if not _on_mainline(cfg, row):
        return f"{bid} is closed but its branch is not merged into {cfg['mainline']}"
    return ""


def still_waiting(q, cfg, bead):
    """Why a bead in phase `blocked` may not be run again yet: one line per bead of its `metadata.waits_on` that
    is not over (`wait_over`); [] when it may run. The queue's own `blocks` dependency is not enough: `bd dep add`
    refuses a pair that already has a `discovered-from` link (a follow-up waiting on the bead that filed it), and
    such a bead was listed by `bd ready` at once (tf-1nuf, 2026-12-27: five runs that could only report blocked)."""
    out = []
    for bid in (bead.get("metadata") or {}).get("waits_on") or []:
        try:
            why = wait_over(q, cfg, bid)
        except fqueue.QueueError as e:
            why = f"{bid} cannot be read ({str(e)[-80:]})"
        if why:
            out.append(why)
    return out


def stuck_waits(q, cfg, beads):
    """Notices for the page: a blocked bead that waits on a closed bead whose branch never reached mainline (the
    user rejected it, or closed it by hand) would wait for ever with nobody told."""
    out = []
    for b in beads:
        if fqueue.phase(b) == "blocked":
            out += [f"{b['id']} is blocked and will not run: {why}" for why in still_waiting(q, cfg, b) if "is closed but" in why]
    return out


def _waits(q, cfg, bead, s):
    """The beads a blocked worker says it waits on: `waits_on`, else the ids its summary names. Returns
    (ids not over yet, ids that are over: closed and merged)."""
    named = list(s.get("waits_on") or []) or re.findall(r"\b" + re.escape(bead["id"].split("-")[0]) + r"-[a-z0-9]{2,6}\b", s.get("summary", ""))
    live, shut = [], []
    for bid in dict.fromkeys(named):
        if bid == bead["id"]:
            continue
        try:
            row = q.show(bid)
        except fqueue.QueueError:
            continue                              # not a bead id (a word with a hyphen in the summary)
        if row.get("issue_type") in ("gate", "event"):
            continue
        (live if wait_over(q, cfg, bid) else shut).append(bid)
    return live, shut


def _file_new(q, cfg, bead, items, art=()):
    """File a worker's new beads and art requests; returns the ids that block the bead."""
    blockers = []
    known = fconfig.areas()["areas"]
    # A result may be applied twice (an apply that failed part-way is tried again next tick): a bead this parent
    # already filed under the same title, still open, is reused, never filed again.
    mine = {}
    for b in q.listing("--status", "open") + q.listing("--status", "in_progress") + q.listing("--status", "deferred"):
        if (b.get("metadata") or {}).get("parent") == bead["id"] or f"filed for {bead['id']}." in (b.get("description") or ""):
            mine.setdefault(b["title"], b["id"])
    for nb in items:
        if nb["title"] in mine:
            if nb.get("blocks_me"):
                blockers.append(mine[nb["title"]])
            continue
        areas = [a for a in nb.get("areas", []) if a in known]
        ready = bool(nb.get("acceptance") and areas and len(areas) == len(nb.get("areas", [])))
        labs = ["lane:code" if ready else "lane:triage"] + [f"area:{a}" for a in areas]
        new = q.create(nb["title"], nb["description"], nb.get("acceptance", ""), labs,
                       priority=bead.get("priority", 4) if nb.get("blocks_me") else 4, deps=[f"discovered-from:{bead['id']}"], metadata={"parent": bead["id"]})
        if nb.get("blocks_me"):
            blockers.append(new)
    for ar in art:
        title = f"Render: {ar['pipeline']} {ar['pack'].rstrip('/').rsplit('/', 1)[-1]}"
        if title in mine:
            blockers.append(mine[title])
            continue
        new = q.create(title,
                       f"Art request filed for {bead['id']}. Pack: {ar['pack']}", "The check passes on a render.",
                       ["lane:art"], priority=bead.get("priority", 2), deps=[f"discovered-from:{bead['id']}"],
                       metadata=fart.normalise(cfg, ar))
        blockers.append(new)
    return blockers


PLAN_FILE = re.compile(r"(?i)plan[^/]*\.md$")
PLAN_LINES = 40


def plans_written(cfg, bid):
    """The plan documents a bead's branch writes: a new `*PLAN*.md`, or one that gains PLAN_LINES lines or more
    (a result note appended to an old plan is not a new plan). Both repos."""
    out = []
    for repo, main in ((cfg["repo"], cfg["mainline"]), (cfg.get("tools_repo"), cfg.get("tools_mainline"))):
        if not repo:
            continue
        p = subprocess.run(["git", "-C", repo, "diff", "--numstat", f"{main}...f/{bid}"], capture_output=True, text=True)
        for line in p.stdout.splitlines() if p.returncode == 0 else []:
            added, _, path = line.split("\t", 2)
            if PLAN_FILE.search(path) and added.isdigit():
                new = subprocess.run(["git", "-C", repo, "cat-file", "-e", f"{main}:{path}"], capture_output=True).returncode != 0
                if new or int(added) >= PLAN_LINES:
                    out.append(path)
    return out


def momus_refusal(cfg, bid):
    """The user's rule of 2026-12-26: a plan is reviewed by Momus before the user sees it. '' when it holds."""
    plans = plans_written(cfg, bid)
    if not plans or os.path.exists(os.path.join(fpage.ref_dir(cfg, bid), "momus.md")):
        return ""
    return (f"the plan {', '.join(plans)} has no Momus review: have Momus review it, fix what it finds, and write its "
            f"verdict to {fpage.ref_dir(cfg, bid)}/momus.md (standing rules, 'Plans')")


def worker(q, cfg, bead, res, child):
    """Apply a worker's result; returns one line for the log."""
    bid = bead["id"]
    meta = bead.get("metadata") or {}
    s = res.get("structured") or {}
    q.meta(bid, {"run": child["rundir"], "cost": round((meta.get("cost") or 0) + (res.get("cost") or 0), 4)})
    fail = _fail_text(res)
    wants_ref = s.get("status") == "needs-user" or (s.get("status") == "done" and "signoff" in fqueue.labels(bead))
    if not fail and wants_ref and not fpage.has_ref(cfg, bid):
        fail = ("the user's reference is missing: a question or a sign-off bead needs "
                f"{fpage.ref_dir(cfg, bid)}/ref.md (standing rules, 'When the user must decide')")
    if not fail and s.get("status") in ("done", "needs-user"):
        fail = momus_refusal(cfg, bid)
    if not fail and s.get("housekeeping"):       # refused before the user is asked (PLAN.md 22)
        fail = fhouse.ask_refusal(cfg, s)
    free = res.get("exit") == 144 or child.get("stopped")      # the Mac slept, or `factory stop`: not counted
    if free:
        q.meta(bid, {"failure": "the run was interrupted (sleep or stop); start again"})
        q.reopen(bid)
        q.set_phase(bid, "rework", "interrupted")
        return f"{bid}: interrupted -> rework"
    if fail:
        fails = (meta.get("fails") or 0) + 1
        q.meta(bid, {"fails": fails, "failure": fail})
        if fails < cfg["max_fails"]:
            q.reopen(bid)
            q.set_phase(bid, "rework", fail[:200])
            return f"{bid}: failed ({fail[:80]}) -> rework"
        q.gate(bid, f"{fails} runs failed. Last: {fail[:300]} Log: {child['rundir']}")
        q.meta(bid, {"fails": 0})
        q.reopen(bid)
        q.set_phase(bid, "waiting-user", "run limit")
        return f"{bid}: failed {fails} times -> waiting-user"
    q.meta(bid, {"fails": 0, "failure": "", "summary": s.get("summary", "")[:2000], "guardrails": s.get("guardrails") or [],
                 "housekeeping": "", "housekeeping_result": ""})
    blockers = _file_new(q, cfg, bead, s.get("new_beads") or [], s.get("art_requests") or [])
    if s.get("on_answer") is not None and s["status"] == "done":
        q.meta(bid, {"on_answer": s["on_answer"]})      # filed by signoff() from the user's picks
    if s["status"] == "needs-user":
        qn = s.get("question") or {"text": s.get("summary", "the worker needs a decision")}
        opts = " Options: " + " | ".join(qn["options"]) if qn.get("options") else ""
        before = _same_question(q.show(bid), qn["text"] + opts)
        if before:                               # asked and answered already: the answer goes back, the user is not asked
            q.meta(bid, {"failure": "You asked the user a question they have already answered on this bead. Their "
                                    f"answer stands, act on it and do not ask again: {before[:900]}"})
            q.reopen(bid)
            q.set_phase(bid, "rework", "question already answered")
            return f"{bid}: asked an answered question -> rework with the answer"
        hk = s.get("housekeeping")
        if hk:                                   # the dispatcher says what a yes removes, in its own words
            opts += (" On your approval (approve, yes, or option A of every decision) the dispatcher itself "
                     "removes: " + fhouse.describe(hk) + ".")
        gid = q.gate(bid, qn["text"] + opts)
        if hk:                                   # tied to this gate: only its answer can approve the removals
            q.meta(bid, {"housekeeping": {"remove": hk["remove"], "close": bool(hk.get("close")), "gate": gid}})
        q.reopen(bid)
        q.set_phase(bid, "waiting-user", "question")
        return f"{bid}: question -> waiting-user"
    if s["status"] == "blocked":
        live, shut = _waits(q, cfg, bead, s)
        blockers += [b for b in live if b not in blockers]
        if not blockers and shut:                # what it waited for is closed since: go on, nobody is asked
            q.meta(bid, {"failure": f"You reported blocked on {', '.join(shut)}, which is closed now. Merge mainline and continue."})
            q.reopen(bid)
            q.set_phase(bid, "rework", "blockers closed")
            return f"{bid}: blocked on closed {','.join(shut)} -> rework"
        if not blockers:
            q.gate(bid, "The worker reported blocked but named no blocking bead: " + s.get("summary", "")[:300])
            q.reopen(bid)
            q.set_phase(bid, "waiting-user", "blocked without blockers")
            return f"{bid}: blocked without blockers -> waiting-user"
        held = []
        for b in blockers:
            try:
                q.dep_add(bid, b)
                held.append(b)
            except fqueue.QueueError as e:
                if "already exists" in str(e):   # another link (discovered-from) joins the pair: `waits_on` holds it
                    held.append(b)
                else:                            # a cycle: the named bead already waits on this one. Not a blocker.
                    print(f"factory: {bid}: {b} is not added as a blocker ({str(e)[-120:]})")
        blockers = held or blockers
        q.meta(bid, {"waits_on": held})          # what `dispatch.candidates` checks before the bead is run again
                                                 # (a cycle's bead is left out: two beads must not wait on each other)
        q.reopen(bid)
        q.set_phase(bid, "blocked", ",".join(blockers))
        return f"{bid}: blocked on {','.join(blockers)}"
    if s["status"] == "done" and s.get("signoff_answered") and "signoff" in fqueue.labels(bead):
        gid = answered_signoff(q.show(bid))
        if gid:                                  # the user approved this already, as the answer to a question
            q.meta(bid, {"signed": True, "signoff_seen": gid})
    # already-done: nothing to merge; the reviewer checks the claim against mainline and its approval closes the bead
    q.meta(bid, {"already": s["status"] == "already-done"})
    q.set_phase(bid, "review", "worker " + s["status"])
    return f"{bid}: {s['status']} -> review"


def _context(q, cfg, bead):
    """What a re-entry's prompt adds (PLAN.md 3.2 "Re-entry"); '' for a new bead."""
    ph = fqueue.phase(bead)
    meta = bead.get("metadata") or {}
    if ph == "rework":
        return "\n".join(x for x in (meta.get("findings"), meta.get("failure")) if x) or "The last run did not finish."
    if ph == "waiting-user":
        closed = fqueue.gates(q.show(bead["id"]), "closed")
        if not closed:
            return "The user's gate was resolved without an answer."
        g = closed[-1]
        ask = (g.get("description") or "").split("Reason:", 1)[-1].strip()
        return (f"You (or the factory) asked: {ask}\nThe user's answer: {g.get('close_reason', '')}"
                + ("\n" + meta["housekeeping_result"] if meta.get("housekeeping_result") else ""))
    if ph == "blocked":
        waits = (bead.get("metadata") or {}).get("waits_on") or []
        late = still_waiting(q, cfg, bead)
        if late:                                 # never said of a bead that is not over (`dispatch.candidates` skips it)
            lines = ["You are run again though what you wait on is not finished: " + "; ".join(late) + "."]
        elif waits:
            lines = [f"The beads that blocked you ({', '.join(waits)}) are closed and merged into {cfg['mainline']}. Continue."]
        else:                                    # blocked before `waits_on` was kept, or on a cycle: nothing is claimed
            lines = ["You reported blocked and the factory holds no record of the beads you waited on. If they are "
                     f"closed and merged into {cfg['mainline']}, continue; if not, report blocked with `waits_on` again."]
        for d in q.show(bead["id"]).get("dependencies") or []:
            render = (q.show(d["id"]).get("metadata") or {}).get("render") if d.get("issue_type") != "gate" else None
            if render:
                lines.append(f"Render request {d['id']} delivered `{render}` (its check passed; the other attempts "
                             "and ledger.jsonl are beside it). Import it.")
        return "\n".join(lines)
    return ""



def context(q, cfg, bead):
    """The re-entry text, plus the note of a run cut off by the sign-in (AUTH_EXPIRY_PLAN.md 4.2), which is given
    once, for every phase (a ready bead included), and cleared here."""
    text = _context(q, cfg, bead)
    note = (bead.get("metadata") or {}).get("auth_note")
    if note:
        q.meta(bead["id"], {"auth_note": ""})
        text = (text + "\n" + note).strip()
    return text


def reviewer(q, cfg, bead, res, child):
    """Apply a reviewer's result (PLAN.md 5.3); returns one line for the log."""
    import time
    bid = bead["id"]
    meta = bead.get("metadata") or {}
    s = res.get("structured") or {}
    if s.get("verdict") not in ("approve", "findings"):          # a dead or broken reviewer: start it again, twice
        tries = (meta.get("review_fails") or 0) + 1
        q.meta(bid, {"review_fails": tries})
        if tries < cfg["max_fails"] + 1:
            return f"{bid}: the reviewer ended without a verdict ({res.get('error') or res.get('exit')}); it is started again"
        q.gate(bid, f"The reviewer failed {tries} times on this bead. Log: {child['rundir']}")
        q.reopen(bid)
        q.set_phase(bid, "waiting-user", "reviewer failed")
        return f"{bid}: reviewer failed {tries} times -> waiting-user"
    q.meta(bid, {"review_fails": 0, "review": s.get("summary", "")[:2000]})
    if s["verdict"] == "approve" and meta.get("already"):
        q.close(bid, "already on mainline, nothing to merge (the reviewer confirmed): " + (meta.get("summary") or "")[:400])
        return f"{bid}: already on mainline (reviewer confirmed) -> closed"
    if s["verdict"] == "approve":
        q.meta(bid, {"approved_at": time.time(), "findings": ""})
        q.set_phase(bid, "approved", "reviewer approved")
        # The user signs a bead off once: when the batch sent it back (a conflict with mainline, a failed gate) and
        # the reviewer has passed it again, the sign-off stands. Only the user's own change request asks again.
        ask = "signoff" in fqueue.labels(bead) and not meta.get("signed")
        if ask:
            q.gate(bid, f"Sign-off: {bead['title']}. Branch {meta.get('branch')}. {meta.get('summary', '')[:600]}")
        return f"{bid}: approved" + (" (waits for sign-off)" if ask else " (the user's sign-off stands)" if meta.get("signed") else "")
    rounds = (meta.get("reviews") or 0) + 1
    text = "The reviewer's findings:\n" + "\n".join(
        f"- {f.get('file')}:{f.get('line', '')} {f.get('problem')} Fix: {f.get('fix', '')}" for f in s.get("findings") or [])
    q.meta(bid, {"reviews": rounds, "findings": text[:3000]})
    if rounds >= cfg["max_reviews"]:
        q.gate(bid, f"The reviewer rejected this bead {rounds} times. Worker: {meta.get('summary', '')[:300]} "
                    f"Reviewer: {text[:600]} Answer with what to do (or 'approve' to accept it as it is).")
        q.meta(bid, {"reviews": 0})
        q.reopen(bid)
        q.set_phase(bid, "waiting-user", "review limit")
        return f"{bid}: rejected {rounds} times -> waiting-user"
    q.reopen(bid)
    q.set_phase(bid, "rework", "review findings")
    return f"{bid}: findings -> rework"


def rejected(q, bead):
    """A waiting-user bead whose question the user answered with 'reject...': closed, not run again (the worker
    would only be told the user said no). Returns a log line or ''."""
    full = q.show(bead["id"])
    closed = fqueue.gates(full, "closed")
    if fqueue.gates(full, "open") or not closed:
        return ""
    answer = (closed[-1].get("close_reason") or "").strip()
    if not answer.lower().startswith("reject"):
        return ""
    q.bd("close", full["id"], "--reason", "rejected by the user: " + answer[:400], "--force")
    return f"{full['id']}: rejected by the user, closed (branch {(full.get('metadata') or {}).get('branch') or 'none'} kept)"


# A sign-off is approved by "approve...", "yes", "ok", "accept...", or by option A of every decision ("1A", "1A 2A"):
# the standing rules make option A of a sign-off reference "as built".
APPROVES = re.compile(r"(?i)(approve|(accept|yes|ok|lgtm)[\s.!]*$|(\d+\s*A\b[\s,;]*)+$)")


def answered_signoff(full):
    """The id of the bead's last answered question if that answer approves everything (the user's words, or option
    A of every decision), else ''. A draft's approval is not one: it approved the task, not its result."""
    closed = [g for g in fqueue.gates(full, "closed") if "Draft task for your review" not in (g.get("description") or "")]
    if not closed:
        return ""
    first = (closed[-1].get("close_reason") or "").strip().split("\n", 1)[0]
    first = re.sub(r"(?i)^answered:\s*", "", first).strip()
    return closed[-1]["id"] if first and APPROVES.match(first) else ""


PICKS = re.compile(r"\b(\d+)\s*([A-Za-z])\b")
ONLY_PICKS = re.compile(r"(?i)(\d+\s*[A-Z]\b[\s,;]*)+$")


def _followups(q, full, answer):
    """File the worker's `on_answer` beads the user's sign-off answer picks (once); returns (filed, picks_only):
    picks_only is True when the answer is letters alone and every letter that is not A sits on a decision that only
    chooses follow-ups, so nothing is left for a worker to change and the user is not asked again."""
    offered = (full.get("metadata") or {}).get("on_answer") or []
    if not offered:
        return 0, False
    picks = {int(n): c.upper() for n, c in PICKS.findall(answer.split("\n", 1)[0])}   # the site adds detail lines
    plain = bool(APPROVES.match(answer)) and not picks
    chosen = [o["bead"] for o in offered
              if (plain and o["option"].upper() == "A") or picks.get(o["decision"]) == o["option"].upper()]
    _file_new(q, None, full, chosen)
    q.meta(full["id"], {"on_answer": []})
    own = {o["decision"] for o in offered}
    return len(chosen), bool(ONLY_PICKS.match(answer)) and all(c == "A" or n in own for n, c in picks.items())


def signoff(q, bead):
    """An approved sign-off bead whose gate the user has resolved (PLAN.md 7.4): 'approve...' leaves it for the
    next batch, 'reject...' drops it, anything else is a fix request. Returns a log line or ''."""
    full = q.show(bead["id"])
    if "signoff" not in fqueue.labels(full) or fqueue.gates(full, "open"):
        return ""
    closed = fqueue.gates(full, "closed")
    if not closed:
        return ""
    answer = (closed[-1].get("close_reason") or "").strip()
    meta = full.get("metadata") or {}
    if meta.get("signoff_seen") == closed[-1]["id"]:
        return ""
    q.meta(full["id"], {"signoff_seen": closed[-1]["id"], "answer": answer})
    if answer.lower().startswith("reject"):
        q.bd("close", full["id"], "--reason", "rejected at sign-off: " + answer, "--force")
        return f"{full['id']}: rejected at sign-off, closed (branch {meta.get('branch')} kept)"
    filed, picks_only = _followups(q, full, answer.strip())
    note = f" ({filed} follow-up bead(s) filed from the picks)" if filed else ""
    if APPROVES.match(answer.strip()) or picks_only:
        q.meta(full["id"], {"signed": True})
        return f"{full['id']}: sign-off approved" + note
    q.meta(full["id"], {"findings": "The user's sign-off answer asks for a change: " + answer, "signed": False})
    q.reopen(full["id"])
    q.set_phase(full["id"], "rework", "sign-off fix")
    return f"{full['id']}: sign-off asks for a fix -> rework" + note
