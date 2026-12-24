"""Applying a finished run to its bead: the transitions of PLAN.md 3.2. Only the dispatcher calls this."""
import fconfig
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
    if s.get("status") == "done" and not res.get("ahead"):
        return "the worker reported done but its branch has no commit ahead of mainline"
    if not s:
        return f"the run ended (exit {res.get('exit')}) without a structured result"
    return ""


def _file_new(q, bead, items, art=()):
    """File a worker's new beads and art requests; returns the ids that block the bead."""
    blockers = []
    known = fconfig.areas()["areas"]
    for nb in items:
        areas = [a for a in nb.get("areas", []) if a in known]
        ready = bool(nb.get("acceptance") and areas and len(areas) == len(nb.get("areas", [])))
        labs = ["lane:code" if ready else "lane:triage"] + [f"area:{a}" for a in areas]
        new = q.create(nb["title"], nb["description"], nb.get("acceptance", ""), labs,
                       deps=[f"discovered-from:{bead['id']}"])
        if nb.get("blocks_me"):
            blockers.append(new)
    for ar in art:
        new = q.create(f"Render: {ar['pipeline']} {ar['pack'].rstrip('/').rsplit('/', 1)[-1]}",
                       f"Art request filed for {bead['id']}. Pack: {ar['pack']}", "The check passes on a render.",
                       ["lane:art"], deps=[f"discovered-from:{bead['id']}"],
                       metadata={"pack": ar["pack"], "pipeline": ar["pipeline"], "check": ar["check"],
                                 "route": ar.get("route", "")})
        blockers.append(new)
    return blockers


def worker(q, cfg, bead, res, child):
    """Apply a worker's result; returns one line for the log."""
    bid = bead["id"]
    meta = bead.get("metadata") or {}
    s = res.get("structured") or {}
    q.meta(bid, {"run": child["rundir"], "cost": round((meta.get("cost") or 0) + (res.get("cost") or 0), 4)})
    fail = _fail_text(res)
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
    q.meta(bid, {"fails": 0, "summary": s.get("summary", "")[:2000], "guardrails": s.get("guardrails") or []})
    blockers = _file_new(q, bead, s.get("new_beads") or [], s.get("art_requests") or [])
    if s["status"] == "needs-user":
        qn = s.get("question") or {"text": s.get("summary", "the worker needs a decision")}
        opts = " Options: " + " | ".join(qn["options"]) if qn.get("options") else ""
        q.gate(bid, qn["text"] + opts)
        q.reopen(bid)
        q.set_phase(bid, "waiting-user", "question")
        return f"{bid}: question -> waiting-user"
    if s["status"] == "blocked":
        if not blockers:
            q.gate(bid, "The worker reported blocked but named no blocking bead: " + s.get("summary", "")[:300])
            q.reopen(bid)
            q.set_phase(bid, "waiting-user", "blocked without blockers")
            return f"{bid}: blocked without blockers -> waiting-user"
        for b in blockers:
            q.dep_add(bid, b)
        q.reopen(bid)
        q.set_phase(bid, "blocked", ",".join(blockers))
        return f"{bid}: blocked on {','.join(blockers)}"
    q.set_phase(bid, "review", "worker done")
    return f"{bid}: done -> review"


def context(q, bead):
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
        return f"You (or the factory) asked: {ask}\nThe user's answer: {g.get('close_reason', '')}"
    if ph == "blocked":
        return "The beads that blocked you are closed. Continue."
    return ""
