"""When a blocked bead's wait is over (PLAN.md "Blocked on work another bead does"): every bead of its
`metadata.waits_on` is closed and its branch is merged into mainline. One rule, read by the dispatcher
(`dispatch.candidates`), the re-entry note (`fapply._context`) and the page (`fpage.data`)."""
import subprocess

import fqueue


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
    if fqueue.phase(bead) != "blocked":
        return []
    out = []
    for bid in (bead.get("metadata") or {}).get("waits_on") or []:
        try:
            why = wait_over(q, cfg, bid)
        except fqueue.QueueError as e:
            why = f"{bid} cannot be read ({str(e)[-80:]})"
        if why:
            out.append(why)
    return out
