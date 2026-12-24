"""The user's page, notifications, the audit and the backup (PLAN.md 9, 3.2 "The audit", SF-3)."""
import html
import os
import subprocess
import time

import fqueue
import fstate

ALLOWED_ACTORS = {"factory", "factory-cli"}


def needs_user(q, open_beads):
    """(bead, gate) for every open human gate on a bead, oldest first."""
    out = []
    for b in open_beads:
        if fqueue.phase(b) in ("waiting-user", "approved"):
            for g in fqueue.gates(q.show(b["id"]), "open"):
                out.append((b, g))
    return sorted(out, key=lambda x: x[1].get("created_at", ""))


def _ask(gate):
    return (gate.get("description") or "").split("Reason:", 1)[-1].strip()


def notify(cfg, state, items, notices):
    """One macOS notification per new needs-user item or notice (text kept plain: it is quoted into AppleScript)."""
    seen = set(state.get("notified", []))
    new = [(f"gate:{g['id']}", f"{b['id']} needs you") for b, g in items] + [(f"note:{n}", n) for n in notices]
    for key, text in new:
        if key in seen or not cfg["notify"]:
            continue
        safe = "".join(c for c in text if c.isalnum() or c in " -_.:,")[:120]
        subprocess.run(["osascript", "-e", f'display notification "{safe}" with title "factory"'],
                       capture_output=True, timeout=20)
    state["notified"] = [k for k, _ in new]


def build(cfg, q, state, notices):
    """Write $TF_WIP_DIR/review/factory/index.html; returns the needs-user items."""
    rows = [b for b in q.listing("--status", "open") + q.listing("--status", "in_progress")
            if b.get("issue_type") not in ("gate", "event")]
    items = needs_user(q, rows)
    e = html.escape
    out = ["<!doctype html><meta charset=utf-8><meta http-equiv=refresh content=120><title>factory</title>",
           "<style>body{font:14px/1.5 -apple-system,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem}"
           "code{background:#eee;padding:.1rem .3rem}h2{margin-top:2rem;border-bottom:1px solid #ccc}"
           ".ask{background:#fff7d6;padding:.6rem;margin:.5rem 0;border-left:4px solid #e0a800}"
           ".note{background:#fde;padding:.6rem;margin:.5rem 0}td{padding:.1rem .8rem .1rem 0;vertical-align:top}</style>",
           f"<h1>Factory</h1><p>{time.strftime('%Y-%m-%d %H:%M')} &middot; "
           f"{'<b>PAUSED</b> (factory resume)' if fstate.paused(cfg) else 'running'}</p>"]
    out.append(f"<h2>Needs you ({len(items) + len(notices)})</h2>")
    for n in notices:
        out.append(f"<div class=note>{e(n)}</div>")
    for b, g in items:
        meta = b.get("metadata") or {}
        kind = "Sign-off" if fqueue.phase(b) == "approved" else "Question"
        hint = "approve | reject WHY | what to fix" if kind == "Sign-off" else "your answer"
        out.append(f"<div class=ask><b>{kind}: {e(b['id'])} {e(b['title'])}</b><br>{e(_ask(g))}<br>"
                   f"branch <code>{e(meta.get('branch', ''))}</code> &middot; diff: "
                   f"<code>git -C {e(cfg['repo'])} diff {e(cfg['mainline'])}...{e(meta.get('branch', ''))}</code><br>"
                   f"answer: <code>factory answer {e(b['id'])} \"{hint}\"</code></div>")
    if not items and not notices:
        out.append("<p>Nothing.</p>")
    out.append("<h2>In flight</h2><table>")
    kids = dict(state.get("children", {}))
    for b in sorted(rows, key=lambda b: (fqueue.phase(b) or "zz", b.get("priority", 2))):
        ph = fqueue.phase(b)
        if not ph or (ph == "waiting-user"):
            continue
        k = kids.get(b["id"])
        run = f"{k['kind']}, {int((time.time() - k['started']) / 60)} min" if k else ""
        out.append(f"<tr><td>{e(ph)}</td><td>{e(b['id'])}</td><td>{e(b['title'][:90])}</td><td>{run}</td></tr>")
    batch = state.get("batch")
    if batch:
        out.append(f"<tr><td>batch</td><td>{e(batch['id'])}</td><td>{e(', '.join(batch['beads']))}</td>"
                   f"<td>{e(batch.get('hold') or batch['status'])}</td></tr>")
    out.append("</table>")
    ready = [b for b in q.ready() if not fqueue.phase(b)]
    out.append(f"<p>{len(ready)} ready and not started.</p><h2>Merged</h2><table>")
    for rec in reversed(state.get("merged", [])):
        out.append(f"<tr><td>{e(rec['merged_at'])}</td><td>{e(rec['batch'])}</td><td>{e(', '.join(rec['beads']))}</td>"
                   f"<td>gate {rec.get('seconds')} s</td></tr>")
    out.append("</table>")
    d = os.path.join(cfg["wip"], "review", "factory")
    os.makedirs(d, exist_ok=True)
    tmp = os.path.join(d, "index.html.tmp")
    with open(tmp, "w") as f:
        f.write("\n".join(out))
    os.replace(tmp, os.path.join(d, "index.html"))
    return items


def audit(cfg, q, state):
    """Queue events since the last tick by an actor that may not write the queue (PLAN.md 3.2); returns notices."""
    since = state.get("audit_at") or time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 300))
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    user = subprocess.run(["git", "-C", cfg["repo"], "config", "user.name"], capture_output=True, text=True).stdout.strip()
    allowed = ALLOWED_ACTORS | {user}
    notices = []
    for b in q.listing("--all", "--updated-after", since):
        for ev in q.bdj("history", b["id"], "--events"):
            if ev.get("created_at", "") >= since and ev.get("actor") not in allowed:
                notices.append(f"audit: {ev.get('actor')} made a queue change ({ev.get('event_type')}) on {b['id']}")
    state["audit_at"] = now
    return sorted(set(notices))


def backup(cfg, q, state):
    """The Dolt-native backup, once a day (SF-3). beads also backs up by itself once backup.enabled is set."""
    if not cfg["backup_dir"] or time.time() - state.get("backup_at", 0) < 86400:
        return ""
    if not state.get("backup_init"):
        os.makedirs(cfg["backup_dir"], exist_ok=True)
        q.bd("backup", "init", cfg["backup_dir"], check=False)
        q.bd("config", "set", "backup.enabled", "true", check=False)
        state["backup_init"] = True
    out = q.bd("backup", "sync", check=False)
    state["backup_at"] = time.time()
    return "backup: " + (out.strip().splitlines()[-1][:120] if out.strip() else "sync run")
