"""The factory's tests: the transitions of PLAN.md 3.2 against a real `bd` in a temporary git repo, with a fake
`claude`.   python3 -I -m unittest discover -s factory/tests -t factory   (or: python3 -I factory/tests/test_factory.py)
"""
import atexit
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import dispatch    # noqa: E402
import fapply      # noqa: E402
import fconfig     # noqa: E402
import fhouse      # noqa: E402
import fintake     # noqa: E402
import fpage       # noqa: E402
import fqueue      # noqa: E402
import fruns       # noqa: E402
import fstate      # noqa: E402
import ftools      # noqa: E402

APPROVE = {"structured": {"verdict": "approve", "summary": "fine"}}
FINDINGS = {"structured": {"verdict": "findings", "summary": "no", "findings": [{"file": "a.ts", "line": 3, "problem": "off by one", "fix": "use <"}]}}
DONE = {"structured": {"status": "done", "summary": "did it", "gate": {"play": "pass"}}, "commit": True}
ALREADY = {"structured": {"status": "already-done", "summary": "tf-other did it", "gate": {"play": "not-run"}}}
FAILED = {"structured": {"status": "failed", "summary": "could not", "gate": {"play": "fail"}}}


def git(repo, *args):
    subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True)


_TEMPLATE = os.environ.get("FACTORY_TEST_TEMPLATE", "")


def template():
    """A directory holding the empty game repo (with its `bd` queue) and the empty tools repo, built once per run
    and copied by every setUp: `bd init` is 5 s, a copy is 0.05 s, and the queue stores no absolute path. A
    parallel run builds it in the parent and hands it to its shards in FACTORY_TEST_TEMPLATE."""
    global _TEMPLATE
    if _TEMPLATE:
        return _TEMPLATE
    root = os.path.realpath(tempfile.mkdtemp(prefix="sf-template-"))
    atexit.register(shutil.rmtree, root, ignore_errors=True)
    repo = os.path.join(root, "game")
    os.makedirs(repo)
    git(repo, "init", "-q", "-b", "mainline")
    git(repo, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "--allow-empty", "-m", "base")
    env = dict(os.environ, BD_NON_INTERACTIVE="1", BEADS_ACTOR="factory")
    subprocess.run(["bd", "init", "--stealth", "--skip-agents", "--skip-hooks", "--non-interactive", "-p", "tf"],
                   cwd=repo, env=env, check=True, capture_output=True)
    with open(os.path.join(repo, ".git", "info", "exclude"), "a") as f:       # as the game repo ignores its worktrees
        f.write(".claude/\n")
    tools = os.path.join(root, "tools")
    os.makedirs(tools)
    git(tools, "init", "-q", "-b", "main")
    git(tools, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "--allow-empty", "-m", "base")
    _TEMPLATE = root
    return root


class FactoryBase(unittest.TestCase):
    """The fixture and its helpers. It holds no test: every case class inherits from it, so each test runs once."""

    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="sf-test-"))
        repo = os.path.join(self.tmp, "game")
        tools = os.path.join(self.tmp, "tools")
        shutil.copytree(os.path.join(template(), "game"), repo, symlinks=True)
        shutil.copytree(os.path.join(template(), "tools"), tools, symlinks=True)
        self.fake = os.path.join(self.tmp, "fake")
        os.makedirs(self.fake)
        os.environ["FAKE_CLAUDE_DIR"] = self.fake
        self.cfg = fconfig.load()
        self.cfg.update(repo=repo, wip=os.path.join(self.tmp, "wip"), factory_dir=os.path.join(self.tmp, "wip", "factory"),
                        claude_cmd=[sys.executable, "-I", os.path.join(HERE, "fake_claude.py")], wrap=[],
                        npm_ci=False, user_settings=os.path.join(self.tmp, "none.json"), code_slots=1,
                        limits={"worker": 60, "reviewer": 60, "batch": 120, "art": 60}, notify=False, backup_dir="",
                        auth_probe=[],               # no test depends on the live sign-in
                        play_gate=["sh", "-c", "test ! -f FAIL"], batch_min=1, batch_wait=0,
                        tools_repo=tools, tools_mainline="main",
                        browser_mcp=os.path.join(self.fake, "plan.json"),          # any file that exists
                        art_checks={"good": ["grep", "-q", "render", "{render}"]})
        self.q = fqueue.Queue(repo)
        self.plan([])

    def tearDown(self):
        for child in fstate.load(self.cfg)["children"].values():
            try:
                os.killpg(child["pid"], signal.SIGKILL)
            except (ProcessLookupError, PermissionError):   # gone, or a finished group macOS will not signal
                pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    # helpers
    def plan(self, steps):
        with open(os.path.join(self.fake, "plan.json"), "w") as f:
            json.dump(steps, f)

    def calls(self):
        p = os.path.join(self.fake, "calls.jsonl")
        return [json.loads(x) for x in open(p)] if os.path.exists(p) else []

    def add(self, title="t", areas=("docs",), **kw):
        return self.q.create(title, "do " + title, "it works", ["lane:code"] + [f"area:{a}" for a in areas], **kw)

    def tick(self):
        return dispatch.tick(self.cfg)

    def settle(self, timeout=90):
        """Wait for every live child (runs and the batch) to write its result, then tick to apply it."""
        end = time.time() + timeout
        while time.time() < end:
            state = fstate.load(self.cfg)
            kids = list(state["children"].values())
            if (state.get("batch") or {}).get("status") == "running":
                kids.append(state["batch"])
            if all(os.path.exists(os.path.join(c["rundir"], "result.json")) or not fstate.alive(c["pid"]) for c in kids):
                break
            time.sleep(0.1)
        return self.tick()

    def run_until(self, done, ticks=12):
        for _ in range(ticks):
            if done():
                return True
            self.settle()
        return done()

    def closed(self, bid):
        return self.bead(bid)["status"] == "closed"

    def page(self):
        with open(os.path.join(self.cfg["wip"], "review", "factory", "index.html")) as f:
            return f.read()

    def wait_calls(self, n, timeout=20):
        end = time.time() + timeout
        while len(self.calls()) < n and time.time() < end:
            time.sleep(0.1)
        return self.calls()

    def bead(self, bid):
        return self.q.show(bid)

    def ready_ids(self):
        return [b["id"] for b in self.q.ready()]

    def out(self, name, **kw):
        import argparse
        import contextlib
        import io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            getattr(cli(), "cmd_" + name)(self.cfg, self.q, argparse.Namespace(**kw))
        return buf.getvalue()

    def untouched(self, bid, phase="", status="open"):
        b = self.bead(bid)
        self.assertEqual((b["status"], fqueue.phase(b)), (status, phase))
        self.assertEqual(fqueue.gates(b, "open") + fqueue.gates(b, "closed"), [])
        return b


class FactoryCase(FactoryBase):
    # the transitions
    def test_done_goes_to_review_and_stays(self):
        bid = self.add()
        self.plan([DONE])
        self.assertIn(bid, self.tick())
        b = self.bead(bid)
        self.assertEqual((b["status"], b["assignee"], fqueue.phase(b)), ("in_progress", "factory", "running"))
        self.settle()
        b = self.bead(bid)
        self.assertEqual((b["status"], fqueue.phase(b)), ("in_progress", "review"))
        self.assertEqual(b["metadata"]["branch"], f"f/{bid}")
        self.assertEqual(self.tick(), "started: nothing")          # a bead in review is never handed out again
        self.assertEqual(fqueue.phase(self.bead(bid)), "review")
        call = self.wait_calls(1)[0]
        self.assertEqual(call["actor"], "worker-1")
        self.assertTrue(call["cwd"].endswith(".claude/worktrees/f-slot-1"))
        self.assertIn("--strict-mcp-config", call["argv"])

    def test_failure_retries_once_then_waits_for_the_user(self):
        bid = self.add()
        self.plan([FAILED, FAILED])
        self.tick()
        self.settle()                                  # applies the failure and starts the retry in the same tick
        self.assertEqual(self.bead(bid)["metadata"]["fails"], 1)
        self.assertIn("This is a re-entry", self.wait_calls(2)[1]["argv"][1])
        self.assertIn("could not", self.calls()[1]["argv"][1])
        self.settle()
        b = self.bead(bid)
        self.assertEqual((b["status"], fqueue.phase(b)), ("open", "waiting-user"))
        self.assertEqual(len(fqueue.gates(b, "open")), 1)
        self.assertNotIn(bid, self.ready_ids())

    def test_done_without_a_commit_or_a_passing_gate_is_a_failure(self):
        bid = self.add()
        self.plan([{"structured": DONE["structured"]},
                   {"structured": {"status": "done", "summary": "x", "gate": {"play": "fail"}}, "commit": True}])
        self.tick()
        self.settle()
        self.assertIn("no commit", self.bead(bid)["metadata"]["failure"])
        self.settle()
        self.assertEqual(fqueue.phase(self.bead(bid)), "waiting-user")

    def test_question_then_answer_reaches_the_next_run(self):
        bid = self.add()
        self.plan([{"structured": {"status": "needs-user", "summary": "s", "gate": {"play": "not-run"},
                                   "question": {"text": "Red or blue?", "options": ["red", "blue"]}}}, DONE])
        self.tick()
        self.settle()
        b = self.bead(bid)
        self.assertEqual(fqueue.phase(b), "waiting-user")
        gate = fqueue.gates(b, "open")[0]
        self.assertIn("Red or blue?", gate["description"])
        fqueue.Queue(self.cfg["repo"], "factory-cli").resolve_gate(gate["id"], "blue")
        self.assertIn(bid, self.tick())
        prompt = self.wait_calls(2)[1]["argv"][1]
        self.assertIn("The user's answer: blue", prompt)
        self.settle()
        self.assertEqual(fqueue.phase(self.bead(bid)), "review")

    def test_blocked_waits_for_its_new_bead(self):
        bid = self.add()
        self.plan([{"structured": {"status": "blocked", "summary": "s", "gate": {"play": "not-run"},
                                   "new_beads": [{"title": "first", "description": "d", "blocks_me": True}],
                                   "art_requests": [{"pack": "/p/job1", "pipeline": "items", "check": "icheck"}]}}])
        self.tick()
        self.settle()
        b = self.bead(bid)
        self.assertEqual((b["status"], fqueue.phase(b)), ("open", "blocked"))
        self.assertNotIn(bid, self.ready_ids())
        blockers = [d for d in b["dependencies"] if d["issue_type"] != "gate" and d.get("dependency_type") == "blocks"]
        self.assertEqual(len(blockers), 2)
        art = next(d for d in blockers if "Render" in d["title"])
        self.assertEqual(self.bead(art["id"])["metadata"]["check"], "icheck")
        for d in blockers:                           # --force: the art lane has put a question on the bad request
            self.q.bd("close", d["id"], "--reason", "done", "--force")
        self.assertIn(bid, self.ready_ids())

    def test_a_killed_worker_is_retried_then_waits_for_the_user(self):
        bid = self.add()
        self.plan([{"sleep": 30}, {"sleep": 30}])
        for expected in ("rework", "waiting-user"):
            self.tick()
            child = fstate.load(self.cfg)["children"][bid]
            os.killpg(child["pid"], signal.SIGKILL)
            time.sleep(0.3)
            state = fstate.load(self.cfg)
            dispatch.reap(self.cfg, self.q, state)
            self.assertEqual(fqueue.phase(self.bead(bid)), expected)

    def test_stop_is_not_counted(self):
        bid = self.add()
        self.plan([{"sleep": 30}])
        self.tick()
        state = fstate.load(self.cfg)
        state["children"][bid]["stopped"] = True
        fstate.save(self.cfg, state)
        os.killpg(state["children"][bid]["pid"], signal.SIGKILL)
        time.sleep(0.3)
        dispatch.reap(self.cfg, self.q, fstate.load(self.cfg))
        b = self.bead(bid)
        self.assertEqual(fqueue.phase(b), "rework")
        self.assertFalse(b["metadata"].get("fails"))

    def test_pause_and_version_stop_the_tick(self):
        self.add()
        fstate.set_paused(self.cfg, True, "test")
        self.assertIn("paused", self.tick())
        fstate.set_paused(self.cfg, False)
        self.cfg["bd_version"] = "9.9"
        self.assertIn("tested on 9.9", self.tick())
        self.assertEqual(self.calls(), [])

    def test_areas_hold_while_a_worker_runs(self):
        self.cfg["code_slots"] = 2
        a = self.add("a", areas=("world",), priority=1)
        b = self.add("b", areas=("data",))                # world holds data
        c = self.add("c", areas=("ui",))
        self.plan([{"sleep": 30}, {"sleep": 30}])
        out = self.tick()
        self.assertIn(a, out)
        self.assertIn(c, out)
        self.assertNotIn(b, out)

    def test_a_bead_without_acceptance_or_lane_is_not_taken(self):
        self.q.create("raw", "d", "", ["lane:code", "area:docs"])
        self.q.create("triage", "d", "acc", ["lane:triage"])
        self.assertEqual(self.tick(), "started: nothing")

    def test_settings_carry_the_deny_rules_and_the_sandbox(self):
        s = fruns.settings(self.cfg)
        self.assertIn("Bash(git push:*)", s["permissions"]["deny"])
        self.assertIn("Bash(bd close:*)", s["permissions"]["deny"])
        self.assertTrue(s["sandbox"]["enabled"])
        self.assertFalse(s["sandbox"]["allowUnsandboxedCommands"])
        self.assertIn(self.cfg["repo"] + "/.beads", s["sandbox"]["filesystem"]["allowWrite"])


class F2Case(FactoryBase):
    def main_files(self):
        return os.listdir(self.cfg["repo"])

    def test_done_reviewed_merged_and_closed(self):
        bid = self.add()
        self.plan([DONE, APPROVE])
        self.tick()
        self.assertTrue(self.run_until(lambda: self.closed(bid)))
        self.assertTrue(any(f.startswith("work-") for f in self.main_files()))       # mainline moved in the checkout
        branches = subprocess.run(["git", "-C", self.cfg["repo"], "branch"], capture_output=True, text=True).stdout
        self.assertNotIn(f"f/{bid}", branches)
        self.assertNotIn("int-", branches)
        self.assertEqual(self.calls()[1]["actor"], "reviewer")
        self.assertTrue(self.calls()[1]["cwd"].endswith("f-review"))
        self.assertIn(bid, self.page())

    def test_already_done_is_closed_on_the_reviewers_word_with_nothing_merged(self):
        bid = self.add()
        self.plan([ALREADY, APPROVE])
        self.tick()
        self.assertTrue(self.run_until(lambda: self.closed(bid)))
        self.assertIn("made no change", self.calls()[1]["argv"][1])                 # the reviewer was told what to check
        self.assertFalse(any(f.startswith("work-") for f in self.main_files()))      # nothing merged, no batch
        self.assertEqual(fstate.load(self.cfg).get("merged", []), [])
        self.assertIn("already on mainline", self.bead(bid).get("close_reason", ""))

    def test_already_done_refuted_by_the_reviewer_or_with_a_commit_goes_back_to_the_worker(self):
        bid = self.add()
        self.plan([ALREADY, FINDINGS, dict(ALREADY, commit=True), DONE, APPROVE])
        self.tick()
        self.assertTrue(self.run_until(lambda: len(self.calls()) >= 3))
        self.assertIn("off by one", self.calls()[2]["argv"][1])                     # the reviewer's findings reached the worker
        self.assertTrue(self.run_until(lambda: self.closed(bid), ticks=20))
        self.assertIn("left commits", " ".join(c["argv"][1] for c in self.calls()))  # the claim with a commit was a failure
        self.assertTrue(any(f.startswith("work-") for f in self.main_files()))       # and the real work merged

    def test_a_question_answered_with_reject_closes_the_bead_without_another_run(self):
        bid = self.add()
        self.plan([FAILED, FAILED])
        self.tick()
        self.assertTrue(self.run_until(lambda: fqueue.phase(self.bead(bid)) == "waiting-user"))
        gate = fqueue.gates(self.bead(bid), "open")[0]
        fqueue.Queue(self.cfg["repo"], "factory-cli").resolve_gate(gate["id"], "reject\nduplicate of tf-other")
        self.settle()
        self.assertTrue(self.closed(bid))
        self.assertEqual(len(self.calls()), 2)                                       # no third run

    def test_the_users_answers_reach_every_later_run_and_an_answered_question_is_not_asked_again(self):
        bid = self.add()
        ask = {"structured": {"status": "needs-user", "summary": "s", "question": {"text": "Red or blue?"}, "gate": {"play": "not-run"}}}
        self.plan([ask, DONE, FINDINGS, ask, DONE, APPROVE])
        self.tick()
        self.assertTrue(self.run_until(lambda: fqueue.phase(self.bead(bid)) == "waiting-user"))
        fqueue.Queue(self.cfg["repo"], "factory-cli").resolve_gate(fqueue.gates(self.bead(bid), "open")[0]["id"], "blue, always")
        self.assertTrue(self.run_until(lambda: self.closed(bid), ticks=24))
        calls = self.calls()
        self.assertEqual(len(fqueue.gates(self.bead(bid), "closed")), 1)             # asked once, though the worker asked twice
        self.assertIn("blue, always", calls[2]["argv"][1])                           # the reviewer saw the ruling
        self.assertIn("blue, always", calls[3]["argv"][1])                           # and the run after the findings
        self.assertIn("already answered", calls[4]["argv"][1])                       # the repeat question came back with the answer

    def test_a_blocked_worker_waits_on_the_bead_it_names_and_goes_on_when_it_closes(self):
        self.cfg["code_slots"] = 1
        first = self.add("first", areas=("ui",))
        second = self.q.create("second", "after first", "acc", ["lane:code", "area:ui"], priority=1)
        self.plan([{"structured": {"status": "blocked", "summary": "needs first", "waits_on": [first], "gate": {"play": "not-run"}}},
                   DONE, APPROVE, DONE, APPROVE])
        self.tick()
        self.assertTrue(self.run_until(lambda: self.closed(first) and self.closed(second), ticks=30))
        self.assertEqual(fqueue.gates(self.bead(second), "closed") + fqueue.gates(self.bead(second), "open"), [])   # nobody was asked

    def _claimed(self, title="first"):
        """An open bead no worker is started on (the user's claim, on another area)."""
        bid = self.q.create(title, "do " + title, "acc", ["lane:code", "area:ui", "user-claim"])
        self.q.hold(bid)
        return bid

    def blocked_on(self, first):
        return {"structured": {"status": "blocked", "summary": "needs it", "waits_on": [first], "gate": {"play": "not-run"}}}

    def test_a_blocked_bead_is_not_run_again_while_what_it_waits_on_is_approved_but_not_merged(self):
        # tf-1nuf, 2026-12-27: a follow-up (`discovered-from` the bead that filed it) waiting on that bead. `bd dep
        # add` refuses a second link on the pair, so the queue called it ready while tf-u9v2 was only approved.
        self.cfg.update(batch_min=99, batch_wait=10 ** 6)                            # the approved bead stays unmerged
        first = self.add("first", areas=("ui",))
        self.plan([DONE, APPROVE, self.blocked_on(first), DONE, APPROVE])
        self.tick()
        self.assertTrue(self.run_until(lambda: fqueue.phase(self.bead(first)) == "approved"))
        self.assertEqual(self.bead(first)["status"], "in_progress")
        second = self.q.create("second", "after first", "acc", ["lane:code", "area:ui"], deps=[f"discovered-from:{first}"])
        self.assertTrue(self.run_until(lambda: fqueue.phase(self.bead(second)) == "blocked"))
        self.assertEqual(self.bead(second)["metadata"]["waits_on"], [first])
        self.assertNotIn(second, self.ready_ids())                                   # the discovered-from link became a blocking one
        for _ in range(3):
            self.assertEqual(self.settle(), "started: nothing")
        self.assertEqual(len(self.calls()), 3)                                       # first, its review, second once
        self.assertIn("would start: nothing", dispatch.tick(self.cfg, dry=True))
        self.cfg.update(batch_min=1, batch_wait=0)                                   # the batch merges and closes `first`
        self.assertTrue(self.run_until(lambda: self.closed(first)))
        self.assertTrue(self.run_until(lambda: self.closed(second), ticks=20))
        calls = self.calls()
        self.assertEqual(len(calls), 5)                                              # second ran once more, then its review
        self.assertNotIn("blocked you", calls[2]["argv"][1])
        self.assertIn(f"The beads that blocked you ({first}) are closed and merged into mainline. Continue.", calls[3]["argv"][1])

    def test_a_blocked_bead_is_no_candidate_at_any_state_of_what_it_waits_on_until_that_is_closed(self):
        # tf-ts0w, 2026-12-29 (the third report of the tf-1nuf loop): run again every tick while tf-7syu was in
        # progress at phase `approved`. Here the queue itself holds nothing (no blocking link): only `waits_on` does.
        first = self.q.create("first", "d", "acc", ["area:ui"])                      # no lane: the factory never runs it
        second = self.add("second")
        self.q.meta(second, {"waits_on": [first]})
        self.q.set_phase(second, "blocked", first)
        ids = lambda: [b["id"] for b in dispatch.candidates(self.q, self.cfg, fstate.load(self.cfg))]   # noqa: E731
        self.assertIn(second, self.ready_ids())
        self.assertNotIn(second, ids())                                              # first is open
        self.q.hold(first)
        for ph in ("running", "review", "approved", "batch"):
            self.q.set_phase(first, ph)
            self.assertNotIn(second, ids(), ph)
            note = fapply.context(self.q, self.cfg, self.bead(second))               # were it run all the same: the truth
            self.assertIn(f"{first} is not closed (in_progress, phase {ph})", note)
            self.assertNotIn("are closed", note)
        self.q.close(first, "merged")                                                # it never had a branch: nothing to merge
        self.assertIn(second, ids())
        self.assertIn(f"The beads that blocked you ({first}) are closed and merged into mainline.",
                      fapply.context(self.q, self.cfg, self.bead(second)))

    def test_a_closed_bead_whose_branch_is_not_on_mainline_does_not_end_the_wait_and_the_page_says_so(self):
        self.cfg.update(batch_min=99, batch_wait=10 ** 6)
        first = self.add("first", areas=("ui",))
        self.plan([DONE, APPROVE, self.blocked_on(first), DONE])
        self.tick()
        self.assertTrue(self.run_until(lambda: fqueue.phase(self.bead(first)) == "approved"))
        second = self.q.create("second", "after first", "acc", ["lane:code", "area:ui"])
        self.assertTrue(self.run_until(lambda: fqueue.phase(self.bead(second)) == "blocked"))
        self.q.bd("close", first, "--reason", "by hand", "--force")                  # closed, its branch never merged
        self.assertIn(second, self.ready_ids())
        self.assertEqual(self.settle(), "started: nothing")
        self.assertEqual(len(self.calls()), 3)
        self.assertIn(f"{second} is blocked and will not run: {first} is closed but its branch is not merged", self.page())
        git(self.cfg["repo"], "merge", "-q", "--no-ff", "--no-edit", f"f/{first}")   # the branch reaches mainline
        self.tick()
        self.assertEqual(len(self.wait_calls(4)), 4)
        self.assertIn("are closed and merged into mainline", self.calls()[3]["argv"][1])

    def test_a_bead_waiting_on_an_open_gated_bead_it_was_discovered_from_is_not_run_again_until_that_closes(self):
        # tf-0qa3 on 2026-12-28: filed by tf-hvv2 (a `discovered-from` link), it reported blocked on tf-hvv2, which was
        # open and held by a human gate. `bd dep add` refused the pair, and the bead was run again and again.
        self.cfg["code_slots"] = 2
        first = self.add("first", areas=("ui",))
        self.q.gate(first, "2 runs failed")                                          # open and gated: not in `bd ready`
        second = self.q.create("second", "after first", "acc", ["lane:code", "area:docs"],
                               deps=[f"discovered-from:{first}"], metadata={"parent": first})
        blocked = {"structured": {"status": "blocked", "summary": "needs first", "waits_on": [first], "gate": {"play": "not-run"}}}
        self.plan([blocked, DONE, APPROVE, DONE, APPROVE])
        self.tick()
        self.assertTrue(self.run_until(lambda: fqueue.phase(self.bead(second)) == "blocked"))
        for _ in range(3):
            self.settle()
        self.assertEqual(len(self.calls()), 1)                                       # not run again while first is open
        self.assertNotIn(second, self.ready_ids())
        self.assertEqual(self.bead(second)["metadata"]["waits_on"], [first])
        self.q.resolve_gate(fqueue.gates(self.bead(first), "open")[0]["id"], "go on")
        self.assertTrue(self.run_until(lambda: self.closed(first) and self.closed(second), ticks=30))
        again = [c for c in self.calls() if "are closed" in c["argv"][1]]
        self.assertEqual(len(again), 1)                                              # told so once, when it was true
        self.assertEqual(fqueue.gates(self.bead(second), "closed") + fqueue.gates(self.bead(second), "open"), [])

    def test_a_blocked_bead_that_bd_calls_ready_is_still_held_while_what_it_waits_on_is_open(self):
        first = self.add("first", areas=("ui",))
        second = self.add("second")
        self.q.gate(first, "held")
        self.q.meta(second, {"waits_on": [first]})
        self.q.set_phase(second, "blocked", first)                                   # no blocking dep: `bd ready` lists it
        self.assertIn(second, self.ready_ids())
        self.assertEqual(self.tick(), "started: nothing")
        self.assertEqual(self.calls(), [])

    def test_a_blocker_that_waits_on_the_bead_itself_is_named_as_still_open(self):
        first = self._claimed()
        second = self.add("second")
        self.q.dep_add(first, second)                                                # first waits on second: a cycle if added
        self.plan([{"structured": {"status": "blocked", "summary": "needs first", "waits_on": [first], "gate": {"play": "not-run"}}},
                   DONE])
        self.tick()
        self.settle()
        calls = self.wait_calls(2)
        self.assertEqual(len(calls), 2)                                              # it cannot wait: it goes on, told the truth
        self.assertNotIn("are closed", calls[1]["argv"][1])
        self.assertIn(f"You reported blocked on {first}, still open", calls[1]["argv"][1])

    def test_a_process_left_in_a_slot_is_ended_and_the_main_checkout_is_never_swept(self):
        import frun_child
        repo = self.cfg["repo"]
        slot = os.path.join(repo, ".claude", "worktrees", "f-slot-9")
        os.makedirs(slot)
        left = subprocess.Popen(["sleep", "300"], cwd=slot, start_new_session=True)      # a dev server in its own group
        mine = subprocess.Popen(["sleep", "300"], cwd=repo, start_new_session=True)
        try:
            self.assertEqual(frun_child.sweep(repo), 0)
            self.assertEqual(frun_child.sweep(slot), 1)
            self.assertIsNotNone(left.wait(timeout=10))
            self.assertIsNone(mine.poll())
        finally:
            for p in (left, mine):
                p.kill()

    def test_a_bead_returns_to_another_slot_than_the_one_that_holds_its_branch(self):
        import frun_child
        repo = self.cfg["repo"]
        wt = os.path.join(repo, ".claude", "worktrees")
        git(repo, "branch", "f/x", self.cfg["mainline"])
        git(repo, "worktree", "add", "-q", os.path.join(wt, "f-slot-2"), "f/x")       # its earlier run was in slot 2
        job = {"repo": repo, "kind": "worker", "worktree": "f-slot-1", "mainline": self.cfg["mainline"], "branch": "f/x", "npm_ci": False}
        slot = frun_child.prepare_slot(job)
        head = subprocess.run(["git", "-C", slot, "branch", "--show-current"], capture_output=True, text=True).stdout.strip()
        self.assertEqual(head, "f/x")

    def slot_job(self, branch):
        return {"repo": self.cfg["repo"], "kind": "worker", "worktree": "f-slot-1", "mainline": self.cfg["mainline"],
                "branch": branch, "npm_ci": False, "cmd": ["claude", "-p", "the task", "--model", "m"]}

    def commit(self, wt, name, text):
        os.makedirs(os.path.dirname(os.path.join(wt, name)), exist_ok=True)
        with open(os.path.join(wt, name), "w") as f:
            f.write(text)
        git(wt, "add", "-f", name)
        git(wt, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", name)

    def test_a_slot_cut_before_a_mainline_change_under_claude_starts_at_mainline_s_content_and_clean(self):
        import frun_child
        repo, agent = self.cfg["repo"], os.path.join(".claude", "agents", "reviewer.md")
        self.commit(repo, agent, "old name\n")
        slot = frun_child.prepare_slot(self.slot_job("f/x"))              # the bead's first run: the branch is cut here
        self.commit(slot, "work.txt", "work\n")
        self.commit(repo, agent, "new name\n")                            # mainline renames while the bead waits
        job = self.slot_job("f/x")
        slot = frun_child.prepare_slot(job)                               # the re-entry: the dispatcher's side merges
        with open(os.path.join(slot, agent)) as f:
            self.assertEqual(f.read(), "new name\n")
        out = lambda *a: subprocess.run(["git", "-C", slot, *a], capture_output=True, text=True)      # noqa: E731
        self.assertEqual(out("status", "--porcelain").stdout, "")
        self.assertEqual(out("merge-base", "--is-ancestor", self.cfg["mainline"], "HEAD").returncode, 0)
        self.assertTrue(os.path.exists(os.path.join(slot, "work.txt")))  # the worker's commit is kept
        self.assertEqual(job["cmd"][2], "the task")                       # nothing to tell the worker
        # a slot left with a stale tracked file (a merge that stopped halfway) is put right by the next start
        with open(os.path.join(slot, agent), "w") as f:
            f.write("stale\n")
        slot = frun_child.prepare_slot(self.slot_job("f/y"))
        with open(os.path.join(slot, agent)) as f:
            self.assertEqual(f.read(), "new name\n")
        self.assertEqual(out("status", "--porcelain").stdout, "")

    def test_a_branch_that_conflicts_with_mainline_is_left_unmerged_and_the_worker_is_told(self):
        import frun_child
        repo = self.cfg["repo"]
        slot = frun_child.prepare_slot(self.slot_job("f/x"))
        self.commit(slot, "same.txt", "one\n")
        self.commit(repo, "same.txt", "two\n")
        job = self.slot_job("f/x")
        slot = frun_child.prepare_slot(job)
        out = lambda *a: subprocess.run(["git", "-C", slot, *a], capture_output=True, text=True)      # noqa: E731
        self.assertEqual(out("status", "--porcelain").stdout, "")         # the merge was aborted
        self.assertNotEqual(out("merge-base", "--is-ancestor", self.cfg["mainline"], "HEAD").returncode, 0)
        self.assertIn("merge conflict in: same.txt", job["cmd"][2])
        self.assertTrue(job["cmd"][2].startswith("the task"))
        self.assertEqual(job["cmd"][3:], ["--model", "m"])

    def test_a_blocked_bead_with_no_commit_is_run_again_on_a_branch_that_has_mainline_s_claude_change(self):
        """The case of 2026-12-25 (tf-op0, then tf-auzb), through the dispatcher and in both repos: a worker reported
        `blocked` with nothing committed, mainline then changed a file under `.claude/`, and the bead was run again.
        The worker's own merge cannot write there (its sandbox), so the run must start with it done."""
        self.cfg["code_slots"] = 1
        repo, tools, agent = self.cfg["repo"], self.cfg["tools_repo"], os.path.join(".claude", "agents", "reviewer.md")
        for r in (repo, tools):
            self.commit(r, agent, "old name\n")
        first = self.add("first", areas=("ui",))
        second = self.q.create("second", "after first", "acc", ["lane:code", "area:ui", "area:tools"], priority=1)
        probe = {"file": agent, "game": self.cfg["mainline"], "tools": self.cfg["tools_mainline"]}
        self.plan([{"structured": {"status": "blocked", "summary": "needs first", "waits_on": [first], "gate": {"play": "not-run"}},
                    "litter": {agent: "half a merge\n", "left-over.txt": "x\n"}},     # what a merge that stopped leaves
                   DONE, APPROVE, dict(DONE, probe=probe), APPROVE])
        self.tick()
        self.wait_calls(1)
        for r in (repo, tools):                                           # mainline renames while the bead waits
            self.commit(r, agent, "new name\n")
        self.assertTrue(self.run_until(lambda: self.closed(first) and self.closed(second), ticks=30))
        again = [c for c in self.calls() if c["actor"] == "worker-1" and f"bead {second}" in c["argv"][1]][1]
        for side in ("game", "tools"):
            self.assertEqual(again["found"][side], {"status": "", "behind": "0", "branch": f"f/{second}", "file": "new name\n"}, side)
        self.assertIn("This is a re-entry", again["argv"][1])
        self.assertIn(f"The dispatcher merged `{self.cfg['mainline']}` into it before this run", again["argv"][1])
        self.assertNotIn("merge it into the branch first", again["argv"][1])

    def test_an_index_mark_on_a_stale_file_does_not_survive_the_start_of_a_run(self):
        """`git reset --hard` skips a file marked skip-worktree or assume-unchanged: a worker that hid a stale
        protected file that way would keep it through every later start (tf-er7q)."""
        import frun_child
        repo, agent = self.cfg["repo"], os.path.join(".claude", "agents", "reviewer.md")
        self.commit(repo, agent, "old name\n")
        self.commit(repo, "docs/b.md", "b\n")
        slot = frun_child.prepare_slot(self.slot_job("f/x"))
        self.commit(slot, "work.txt", "work\n")
        git(slot, "update-index", "--skip-worktree", agent)
        git(slot, "update-index", "--assume-unchanged", "docs/b.md")
        for name in (agent, "docs/b.md"):
            with open(os.path.join(slot, name), "w") as f:
                f.write("stale\n")
        self.commit(repo, agent, "new name\n")
        slot = frun_child.prepare_slot(self.slot_job("f/x"))
        out = lambda *a: subprocess.run(["git", "-C", slot, *a], capture_output=True, text=True).stdout   # noqa: E731
        self.assertEqual(open(os.path.join(slot, agent)).read(), "new name\n")
        self.assertEqual(open(os.path.join(slot, "docs/b.md")).read(), "b\n")
        self.assertEqual(out("status", "--porcelain"), "")
        self.assertEqual(out("ls-files", "-v", agent, "docs/b.md").split(), ["H", agent, "H", "docs/b.md"])

    def test_findings_return_to_the_worker_then_to_the_user(self):
        bid = self.add()
        self.plan([DONE, FINDINGS, DONE, FINDINGS])
        self.tick()
        self.assertTrue(self.run_until(lambda: fqueue.phase(self.bead(bid)) == "waiting-user"))
        self.assertIn("off by one", self.calls()[2]["argv"][1])                     # the second worker run saw them
        self.assertIn(f"factory answer {bid}", self.page())

    def test_signoff_holds_the_merge_until_approved(self):
        bid = self.q.create("art", "d", "acc", ["lane:code", "area:docs", "signoff"])
        self.plan([DONE, APPROVE])
        self.tick()
        self.assertTrue(self.run_until(lambda: fqueue.phase(self.bead(bid)) == "approved"))
        self.settle()
        self.settle()
        self.assertFalse(self.closed(bid))                                           # no batch takes it
        self.assertIn("Sign-off", self.page())
        gate = fqueue.gates(self.bead(bid), "open")[0]
        fqueue.Queue(self.cfg["repo"], "factory-cli").resolve_gate(gate["id"], "approve")
        self.assertTrue(self.run_until(lambda: self.closed(bid)))

    def test_an_approval_given_as_an_answer_is_the_sign_off(self):
        ask = {"structured": {"status": "needs-user", "summary": "s", "gate": {"play": "not-run"},
                              "question": {"text": "The plan is ready: 2 decisions.", "options": ["approve"]}}}
        done = dict(DONE, structured=dict(DONE["structured"], signoff_answered=True))
        cli = fqueue.Queue(self.cfg["repo"], "factory-cli")
        yes = self.q.create("plan", "d", "acc", ["lane:code", "area:docs", "signoff"])
        self.plan([ask, done, APPROVE])
        self.tick()
        self.assertTrue(self.run_until(lambda: fqueue.gates(self.bead(yes), "open")))
        cli.resolve_gate(fqueue.gates(self.bead(yes), "open")[0]["id"], "answered: 1A 2A\n- 1. The plan: A (as written)")
        self.assertTrue(self.run_until(lambda: self.closed(yes), ticks=16))          # merged with no second question
        self.assertEqual(len(fqueue.gates(self.bead(yes), "closed")), 1)
        no = self.q.create("plan 2", "d", "acc", ["lane:code", "area:docs", "signoff"])
        self.plan([ask, done, APPROVE])
        self.tick()
        self.assertTrue(self.run_until(lambda: fqueue.gates(self.bead(no), "open")))
        cli.resolve_gate(fqueue.gates(self.bead(no), "open")[0]["id"], "answered: 1A 2B\n- 2. Voice: B")
        self.assertTrue(self.run_until(lambda: fqueue.phase(self.bead(no)) == "approved"))
        self.assertIn("Sign-off", fqueue.gates(self.bead(no), "open")[0]["description"])   # a change was asked: the result is shown

    def test_a_signoff_stands_when_the_batch_sends_the_bead_back(self):
        self.cfg["play_gate"] = ["sh", "-c", "! grep -q bad FAIL 2>/dev/null"]
        bid = self.q.create("art", "d", "acc", ["lane:code", "area:docs", "signoff"])
        self.plan([dict(DONE, write={"FAIL": "bad\n"}), APPROVE, dict(DONE, write={"FAIL": "good\n"}), APPROVE])
        self.tick()
        self.assertTrue(self.run_until(lambda: fqueue.phase(self.bead(bid)) == "approved"))
        gate = fqueue.gates(self.bead(bid), "open")[0]
        fqueue.Queue(self.cfg["repo"], "factory-cli").resolve_gate(gate["id"], "approve")
        self.assertTrue(self.run_until(lambda: self.closed(bid), ticks=20))          # merged with no second answer
        self.assertEqual(len(self.calls()), 4)                                       # it did go back and round again
        self.assertEqual(len(fqueue.gates(self.bead(bid), "closed")), 1)             # and the user was asked once

    def test_a_run_that_has_reported_is_seen_and_its_leftovers_are_found(self):
        import frun_child
        slot = os.path.join(self.tmp, "slot")
        os.makedirs(slot)
        d = os.path.join(os.path.expanduser("~/.claude/projects"), re.sub(r"[^A-Za-z0-9]", "-", os.path.realpath(slot)))
        os.makedirs(d)
        self.addCleanup(shutil.rmtree, d, True)
        log = os.path.join(d, "s.jsonl")
        with open(log, "w") as f:
            f.write('{"message":{"content":[{"type":"tool_use","name":"Bash"}]}}\n')
        os.utime(log, (time.time() - 120, time.time() - 120))
        self.assertFalse(frun_child.reported(slot, time.time() - 300))            # still working: the last tool is not the result
        with open(log, "a") as f:
            f.write('{"message":{"content":[{"type":"tool_use","name":"StructuredOutput"}]}}\n')
        self.assertFalse(frun_child.reported(slot, time.time() - 300))            # reported, but under a minute ago
        os.utime(log, (time.time() - 120, time.time() - 120))
        self.assertTrue(frun_child.reported(slot, time.time() - 300))
        sh = subprocess.Popen(["sh", "-c", "sleep 60 & wait"])
        self.addCleanup(sh.kill)
        time.sleep(0.5)
        self.assertEqual(len(frun_child.left_running(sh.pid)), 1)                    # the sleep under it

    def test_a_result_applied_twice_files_its_beads_once(self):
        bid = self.add()
        import fapply
        bead = self.bead(bid)
        items = [{"title": "follow-up", "description": "d", "acceptance": "a", "areas": ["ui"], "blocks_me": True}]
        first = fapply._file_new(self.q, self.cfg, bead, items)
        second = fapply._file_new(self.q, self.cfg, bead, items)
        self.assertEqual(first, second)
        self.assertEqual(len([b for b in self.q.listing("--all") if b["title"] == "follow-up"]), 1)

    def test_a_follow_up_with_signoff_is_filed_with_the_label_and_its_guide(self):
        import fapply
        bead = self.bead(self.add())
        nb = lambda t, **k: dict({"title": t, "description": "d", "acceptance": "a", "areas": ["ui"]}, **k)
        fapply._file_new(self.q, self.cfg, bead, [nb("needs the eye", signoff=True, guide="docs/agents/heroes.md"), nb("plain")])
        rows = {b["title"]: self.bead(b["id"]) for b in self.q.listing("--all")}
        self.assertIn("signoff", fqueue.labels(rows["needs the eye"]))
        self.assertEqual(rows["needs the eye"]["metadata"]["guide"], "docs/agents/heroes.md")
        self.assertEqual(rows["needs the eye"]["metadata"]["parent"], bead["id"])
        self.assertNotIn("signoff", fqueue.labels(rows["plain"]))
        self.assertNotIn("guide", rows["plain"].get("metadata") or {})

    def test_a_picked_follow_up_keeps_its_signoff(self):
        import fapply
        bid = self.q.create("audit", "d", "acc", ["lane:code", "area:docs", "signoff"])
        offers = [{"decision": 1, "option": "A", "bead": {"title": "layer fix", "description": "d", "acceptance": "a",
                                                          "areas": ["ui"], "signoff": True, "guide": "docs/agents/heroes.md"}}]
        self.q.meta(bid, {"on_answer": offers})
        filed, _ = fapply._followups(self.q, self.bead(bid), "1A")
        self.assertEqual(filed, 1)
        new = [self.bead(b["id"]) for b in self.q.listing("--all") if b["title"] == "layer fix"][0]
        self.assertIn("signoff", fqueue.labels(new))
        self.assertEqual(new["metadata"]["guide"], "docs/agents/heroes.md")

    def test_signoff_picks_file_the_follow_ups_and_merge(self):
        bid = self.q.create("proposals", "d", "acc", ["lane:code", "area:docs", "signoff"])
        nb = lambda t: {"title": t, "description": "d", "acceptance": "a", "areas": ["ui"]}
        offers = [{"decision": 2, "option": "A", "bead": nb("map screen")},
                  {"decision": 3, "option": "A", "bead": nb("auto battle")}]
        self.plan([dict(DONE, structured=dict(DONE["structured"], on_answer=offers)), APPROVE])
        self.tick()
        self.assertTrue(self.run_until(lambda: fqueue.phase(self.bead(bid)) == "approved"))
        gate = fqueue.gates(self.bead(bid), "open")[0]
        fqueue.Queue(self.cfg["repo"], "factory-cli").resolve_gate(gate["id"], "1A 2A 3B")
        self.assertTrue(self.run_until(lambda: self.closed(bid)))                    # merged, not sent back
        titles = [b["title"] for b in self.q.listing("--all")]
        self.assertIn("map screen", titles)
        self.assertNotIn("auto battle", titles)
        self.assertEqual(len(fqueue.gates(self.bead(bid), "closed")), 1)             # the user was asked once

    def test_signoff_fix_request_returns_to_the_worker(self):
        bid = self.q.create("art", "d", "acc", ["lane:code", "area:docs", "signoff"])
        self.plan([DONE, APPROVE, DONE])
        self.tick()
        self.run_until(lambda: fqueue.phase(self.bead(bid)) == "approved")
        gate = fqueue.gates(self.bead(bid), "open")[0]
        fqueue.Queue(self.cfg["repo"], "factory-cli").resolve_gate(gate["id"], "make the roof red")
        self.settle()
        self.assertIn("make the roof red", self.wait_calls(3)[2]["argv"][1])

    def test_a_failing_branch_is_dropped_and_the_rest_merge(self):
        self.cfg["batch_min"] = 2
        self.cfg["batch_wait"] = 3600
        good = self.add("good")
        bad = self.add("bad", areas=("ui",))
        self.plan([DONE, APPROVE, dict(DONE, write={"FAIL": "x"}), APPROVE])
        self.tick()
        self.assertTrue(self.run_until(lambda: self.closed(good), ticks=16))
        b = self.bead(bad)
        self.assertNotEqual(b["status"], "closed")                                   # returned (and perhaps re-taken)
        self.assertIn("Returned by batch", b["metadata"]["failure"])
        self.assertNotIn("FAIL", self.main_files())

    def test_a_conflicting_branch_is_returned(self):
        self.cfg["batch_min"] = 2
        self.cfg["batch_wait"] = 3600
        a = self.add("a")
        b = self.add("b", areas=("ui",))
        self.plan([dict(DONE, write={"same.txt": "one\n"}), APPROVE, dict(DONE, write={"same.txt": "two\n"}), APPROVE])
        self.tick()
        self.assertTrue(self.run_until(lambda: self.closed(a), ticks=16))
        self.assertIn("merge conflict", self.bead(b)["metadata"]["failure"])

    def test_a_dirty_checkout_holds_the_fast_forward(self):
        bid = self.add()
        with open(os.path.join(self.cfg["repo"], "untracked.txt"), "w") as f:
            f.write("mine\n")
        self.plan([DONE, APPROVE])
        self.tick()
        self.run_until(lambda: (fstate.load(self.cfg).get("batch") or {}).get("hold"), ticks=8)
        self.assertFalse(self.closed(bid))
        self.assertIn("not clean", self.page())
        os.remove(os.path.join(self.cfg["repo"], "untracked.txt"))
        self.assertTrue(self.run_until(lambda: self.closed(bid)))

    def test_mainline_moving_during_a_batch_rebuilds_it(self):
        bid = self.add()
        with open(os.path.join(self.cfg["repo"], "untracked.txt"), "w") as f:      # hold the batch at the fast-forward
            f.write("mine\n")
        self.plan([DONE, APPROVE])
        self.tick()
        self.run_until(lambda: (fstate.load(self.cfg).get("batch") or {}).get("hold"), ticks=8)
        os.remove(os.path.join(self.cfg["repo"], "untracked.txt"))
        git(self.cfg["repo"], "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "--allow-empty", "-m", "the user's commit")
        self.settle()
        with open(os.path.join(self.cfg["factory_dir"], "factory.log")) as f:
            self.assertIn("it will be rebuilt", f.read())
        self.assertNotEqual(fqueue.phase(self.bead(bid)), "rework")                 # not failed: rebuilt
        self.assertTrue(self.run_until(lambda: self.closed(bid)))

    def test_a_question_without_a_reference_is_refused_and_one_with_it_is_linked(self):
        bid = self.add()
        ask = {"structured": {"status": "needs-user", "summary": "s", "gate": {"play": "not-run"}, "question": {"text": "A or B?"}}}
        self.plan([dict(ask, no_ref=True), ask])
        self.tick()
        self.settle()
        self.assertIn("reference is missing", self.bead(bid)["metadata"]["failure"])
        self.assertTrue(self.run_until(lambda: fqueue.phase(self.bead(bid)) == "waiting-user"))
        self.settle()
        self.assertIn(f"refs/{bid}/index.html", self.page())
        with open(os.path.join(self.cfg["wip"], "review", "factory", "refs", bid, "index.html")) as f:
            self.assertIn("<table>", f.read())

    def test_a_plan_without_a_momus_review_is_refused(self):
        bid = self.add()
        plan = dict(DONE, write={"NEW_PLAN.md": "# plan\n"})
        self.plan([plan, dict(DONE, write={"NEW_PLAN.md": "# plan, reviewed\n"}), APPROVE])
        self.tick()
        self.settle()
        self.assertIn("no Momus review", self.bead(bid)["metadata"]["failure"])
        ref = os.path.join(self.cfg["wip"], "review", "factory", "refs", bid)
        os.makedirs(ref, exist_ok=True)
        with open(os.path.join(ref, "momus.md"), "w") as f:
            f.write("OKAY\n")
        self.assertTrue(self.run_until(lambda: self.closed(bid), ticks=20))

    def test_the_audit_names_a_foreign_writer(self):
        bid = self.add()
        self.tick()
        fqueue.Queue(self.cfg["repo"], "worker-1").bd("update", bid, "-p", "0")
        self.tick()
        self.assertIn("audit: worker-1", self.page())


ART = {"structured": {"status": "done", "summary": "drawn", "attempts": [{"file": "a1.png", "route": "chatgpt", "check": "pass"}]}, "render": "a1.png"}
BLOCKED_ON_ART = {"structured": {"status": "blocked", "summary": "needs a render", "gate": {"play": "not-run"}}, "commit": True}


class F3Case(FactoryBase):
    def pack(self):
        d = os.path.join(self.cfg["wip"], "packs", "item-art", "pi1")
        os.makedirs(d, exist_ok=True)
        return d

    def request(self, **meta):
        return self.q.create("Render: item-art pi1", "d", "acc", ["lane:art"],
                             metadata=dict({"pack": self.pack(), "pipeline": "item-art", "check": "good"}, **meta))

    def test_a_worker_s_render_request_is_drawn_and_the_worker_is_told_where(self):
        bid = self.add()
        blocked = dict(BLOCKED_ON_ART, structured=dict(BLOCKED_ON_ART["structured"],
                       art_requests=[{"pack": self.pack(), "pipeline": "item-art", "check": "good"}]))
        self.plan([blocked, ART, DONE])
        self.tick()
        self.assertTrue(self.run_until(lambda: len(self.calls()) >= 3))
        calls = self.calls()
        self.assertEqual(calls[1]["actor"], "art-director")
        self.assertEqual(calls[1]["cwd"], self.cfg["repo"])
        self.assertIn("--mcp-config", calls[1]["argv"])
        self.assertIn("renders/item-art/pi1/a1.png", calls[2]["argv"][1])           # the worker's re-entry prompt
        with open(os.path.join(self.cfg["wip"], "renders", "item-art", "pi1", "ledger.jsonl")) as f:
            self.assertIn('"check": "pass"', f.read())
        self.assertFalse(os.path.exists(os.path.join(self.cfg["factory_dir"], "browser.lock.d")))

    def test_a_render_that_fails_the_dispatcher_s_check_is_drawn_again_then_asked(self):
        rid = self.request()
        bad = dict(ART, render_text="nothing\n")
        self.plan([bad, bad])
        self.tick()
        self.assertTrue(self.run_until(lambda: fqueue.phase(self.bead(rid)) == "waiting-user"))
        self.assertEqual(len(self.calls()), 2)
        self.assertIn("check failed", self.bead(rid)["metadata"]["failure"])

    def test_a_held_browser_starts_nothing_and_requests_run_one_at_a_time(self):
        import fart
        a, b = self.request(), self.request()
        fart.take(self.cfg, "me")
        self.plan([dict(ART, sleep=25), ART])          # outlasts the two ticks below, also in a parallel run
        self.tick()
        self.assertEqual(self.calls(), [])
        fart.release(self.cfg)
        self.tick()
        self.tick()
        self.assertEqual(len(self.wait_calls(1)), 1)                                   # the second waits for the first
        self.assertTrue(self.run_until(lambda: self.closed(a) and self.closed(b)))

    def test_quota_defers_and_a_browser_stop_pauses_the_lane_until_answered(self):
        a = self.request()
        self.plan([{"structured": {"status": "deferred", "summary": "limit", "provider": "chatgpt", "defer_until": "2099-01-01 00:00"}}])
        self.tick()
        self.settle()
        self.assertEqual(fqueue.phase(self.bead(a)), "deferred")
        self.settle()
        self.assertEqual(len(self.calls()), 1)                                         # deferred: not started again
        b = self.request()
        self.plan([{"structured": {"status": "needs-user", "summary": "s", "question": "ChatGPT asks to sign in"}}, ART])
        self.tick()
        self.settle()
        self.assertTrue(os.path.exists(os.path.join(self.cfg["factory_dir"], "PAUSE.art")))
        self.settle()
        self.assertEqual(len(self.calls()), 2)
        gate = fqueue.gates(self.bead(b), "open")[0]
        fqueue.Queue(self.cfg["repo"], "factory-cli").resolve_gate(gate["id"], "ready")
        self.assertTrue(self.run_until(lambda: self.closed(b)))

    def test_a_request_with_an_unknown_check_asks(self):
        rid = self.request(check="nope")
        self.tick()
        self.assertEqual(fqueue.phase(self.bead(rid)), "waiting-user")
        self.assertEqual(self.calls(), [])


class NightlyQuietCase(FactoryBase):
    """PLAN.md 4, "Quiet while the nightly runs": with the nightly's lock held a tick starts no child."""

    def request(self):
        pack = os.path.join(self.cfg["wip"], "packs", "item-art", "pi1")
        os.makedirs(pack, exist_ok=True)
        return self.q.create("Render: item-art pi1", "d", "acc", ["lane:art"],
                             metadata={"pack": pack, "pipeline": "item-art", "check": "good"})

    def lock(self, on=True, pid=None):
        d = os.path.join(self.cfg["wip"], "verify", ".nightly.lock.d")
        shutil.rmtree(d, ignore_errors=True)
        if on:
            os.makedirs(d)
            if pid is not None:
                with open(os.path.join(d, "pid"), "w") as f:
                    f.write(str(pid))

    def kinds(self):
        return sorted(c["kind"] for c in fstate.load(self.cfg)["children"].values())

    def test_no_worker_triage_or_art_director_starts_and_they_start_on_the_tick_after_the_lock_is_gone(self):
        self.add()
        self.q.create("a note", "a note", "", ["lane:triage"])
        self.request()
        self.plan([{"sleep": 30}] * 3)
        self.lock(pid=os.getpid())                      # a live holder, as the nightly's own pid
        for _ in range(2):
            self.assertIn("nightly verify is running", self.tick())
            self.assertEqual(self.kinds(), [])
        self.assertEqual(self.calls(), [])
        self.assertIn("nightly verify is running", dispatch.tick(self.cfg, dry=True))
        self.assertIn("nightly verify is running", self.page())
        self.lock(False)
        self.assertIn("in slot 1", self.tick())
        self.assertEqual(self.kinds(), ["art", "triage", "worker"])
        with open(os.path.join(self.cfg["factory_dir"], "factory.log")) as f:
            log = f.read()
        self.assertEqual(log.count("nightly: running"), 1)          # logged once, not every tick
        self.assertEqual(log.count("nightly: over"), 1)

    def test_a_live_run_finishes_but_no_review_or_batch_starts_until_the_lock_is_gone(self):
        bid = self.add()
        self.plan([DONE, APPROVE])
        self.tick()                                     # the worker starts before the nightly
        self.lock()                                     # the bare directory (the bead's fixture) holds too
        self.settle()                                   # its result is applied in the hold
        self.settle()
        self.assertEqual(fqueue.phase(self.bead(bid)), "review")
        self.assertEqual(len(self.calls()), 1)          # no reviewer
        self.lock(False)
        self.tick()
        self.assertEqual(self.kinds(), ["reviewer"])
        self.lock()
        self.settle()                                   # the review is applied in the hold
        self.settle()
        self.assertEqual(fqueue.phase(self.bead(bid)), "approved")
        self.assertFalse(fstate.load(self.cfg).get("batch"))
        self.lock(False)
        self.assertTrue(self.run_until(lambda: self.closed(bid)))

    def test_a_lock_whose_holder_is_dead_does_not_hold(self):
        p = subprocess.Popen(["true"])
        p.wait()
        self.lock(pid=p.pid)
        bid = self.add()
        self.plan([{"sleep": 30}])
        self.assertIn(bid, self.tick())


class F4Case(FactoryBase):
    def red(self, check="tests", record="nightly.txt"):
        """A red report; `record` is the file its line goes to: nightly.txt (the nightly's own run) or latest.txt
        (any verify.sh run: a worker's or the integrate step's side run)."""
        d = os.path.join(self.cfg["wip"], "verify", "2026-01-01T0230-abc")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "report.md"), "w") as f:
            f.write("# verify\nLast green: x; range `aaa..bbb`.\n\n| Check | Status | Wall | Peak RSS | First failure lines |\n|---|---|---|---|---|\n"
                    f"| {check} | FAIL | 10 s | 1 GB | FAIL tests/x.test.ts |\n| strict | ok | 3 s | 1 GB |  |\n")
        self.record(f"2026-01-01 03:00 RED abc {d}", record)

    def record(self, line, name):
        os.makedirs(os.path.join(self.cfg["wip"], "verify"), exist_ok=True)
        with open(os.path.join(self.cfg["wip"], "verify", name), "a") as f:
            f.write(line + "\n")

    def test_a_side_run_files_no_bead_and_does_not_lift_ignore_nightly(self):
        import fintake
        self.red(record="latest.txt")                                                # a worker's red run: not the nightly's
        self.tick()
        self.tick()
        self.assertEqual(self.nightly_beads(), [])
        with open(fintake.ignore_file(self.cfg), "w") as f:
            f.write("x")
        self.record("2026-01-01 04:00 GREEN def /nowhere", "latest.txt")             # a green side run
        self.tick()
        self.assertTrue(os.path.exists(fintake.ignore_file(self.cfg)))
        self.assertEqual(self.nightly_beads(), [])
        self.red()                                                                   # the nightly's own red run
        self.tick()
        self.tick()
        self.assertEqual(len(self.nightly_beads()), 1)                               # two ticks, one bead per failed check
        self.assertTrue(os.path.exists(fintake.ignore_file(self.cfg)))
        self.record("2026-01-02 03:00 GREEN def /nowhere", "nightly.txt")            # the nightly's green lifts it
        self.tick()
        self.assertFalse(os.path.exists(fintake.ignore_file(self.cfg)))

    def nightly_beads(self):
        return [b for b in self.q.listing("--all") if any(lab.startswith("nightly:") for lab in fqueue.labels(b))]

    def test_a_red_report_files_one_bead_and_holds_ordinary_merges_until_its_fix_passes_the_check(self):
        self.cfg["verify_gate"] = ["sh", "-c", "echo verified $0 >> VERIFIED", ]
        self.cfg["code_slots"] = 1
        plain = self.add("plain", areas=("ui",))
        self.plan([DONE, APPROVE, DONE, APPROVE])
        self.tick()
        self.assertTrue(self.run_until(lambda: fqueue.phase(self.bead(plain)) == "approved" or self.closed(plain), ticks=3) or True)
        self.red()
        self.tick()
        self.tick()
        beads = self.nightly_beads()
        self.assertEqual(len(beads), 1)                                              # two ticks, one bead
        self.assertEqual((beads[0]["priority"], beads[0]["issue_type"]), (0, "bug"))
        fix = beads[0]["id"]
        self.assertTrue(self.run_until(lambda: self.closed(fix), ticks=16))
        self.assertIn("VERIFIED", os.listdir(self.cfg["repo"]) + os.listdir(os.path.join(self.cfg["repo"], ".claude", "worktrees", "f-int")))
        self.assertTrue(self.run_until(lambda: self.closed(plain)))

    def test_with_the_nightly_red_an_approved_bead_waits_and_ignore_nightly_lifts_it(self):
        import fintake
        self.red()
        self.plan([])                                                                # the nightly bead's own runs fail: it stays open
        bid = self.add("plain", areas=("ui",))
        self.q.bd("update", bid, "-p", "0")
        self.plan([DONE, APPROVE])
        self.tick()
        self.run_until(lambda: fqueue.phase(self.bead(bid)) == "approved", ticks=8)
        self.settle()
        self.settle()
        self.assertFalse(self.closed(bid))
        self.assertIn("the nightly is red", self.page())
        with open(fintake.ignore_file(self.cfg), "w") as f:
            f.write("x")
        self.assertTrue(self.run_until(lambda: self.closed(bid)))

    def test_notes_are_written_up_asked_about_or_dropped(self):
        ids = [self.q.create(t, t, "", ["lane:triage"]) for t in ("fix the inn", "make it better", "old thing")]
        triage = {"structured": {"summary": "s", "beads": [
            {"id": ids[0], "action": "ready", "title": "Fix the inn's price", "description": "d", "acceptance": "npm run play passes", "areas": ["ui"], "priority": 1, "signoff": True},
            {"id": ids[1], "action": "ask", "question": "Better how?"},
            {"id": ids[2], "action": "drop", "why": "done already"}]}}
        self.plan([triage, DONE])
        self.tick()
        self.settle()
        a, b, c = (self.bead(i) for i in ids)
        self.assertIn("lane:code", fqueue.labels(a))
        self.assertIn("signoff", fqueue.labels(a))
        self.assertEqual((a["title"], a["priority"], a["acceptance_criteria"]), ("Fix the inn's price", 1, "npm run play passes"))
        self.assertEqual(fqueue.phase(b), "waiting-user")
        self.assertEqual(c["status"], "closed")
        self.assertEqual(self.calls()[0]["actor"], "triage")
        self.assertEqual(self.calls()[0]["cwd"], self.cfg["repo"])
        gate = fqueue.gates(b, "open")[0]
        fqueue.Queue(self.cfg["repo"], "factory-cli").resolve_gate(gate["id"], "faster battles")
        self.settle()
        self.assertIn("faster battles", self.bead(ids[1])["description"])

    def test_a_request_is_drafted_revised_on_a_remark_and_queued_as_the_user_edits_it(self):
        bid = self.q.create("the inn overcharges", "the inn overcharges", "", ["lane:triage", "draft"])
        entry = {"id": bid, "action": "ready", "title": "Fix the inn's price", "description": "d1", "acceptance": "npm run play passes", "areas": ["ui"], "priority": 1}
        self.plan([{"structured": {"summary": "s", "beads": [entry]}}, {"structured": {"summary": "s", "beads": [dict(entry, description="d2")]}}, DONE])
        self.tick()
        self.settle()
        b = self.bead(bid)
        self.assertEqual(fqueue.phase(b), "waiting-user")                             # drafted, not queued
        self.assertEqual((b["metadata"]["draft"]["title"], b["title"]), ("Fix the inn's price", "the inn overcharges"))
        item = [i for i in fpage.data(self.cfg, self.q, fstate.load(self.cfg))["items"] if i["id"] == bid][0]
        self.assertEqual((item["kind"], item["draft"]["description"]), ("draft", "d1"))
        cli = fqueue.Queue(self.cfg["repo"], "factory-cli")
        with self.assertRaises(ValueError):
            fintake.draft_answer(cli, bid, {"action": "revise", "note": ""})
        fintake.draft_answer(cli, bid, {"action": "revise", "note": "all the inns, not one"})
        self.settle()
        self.settle()
        again = self.calls()[1]["argv"][1]
        self.assertIn("all the inns, not one", again)                                # the remark and the earlier draft reached triage
        self.assertIn('"description": "d1"', again)
        b = self.bead(bid)
        self.assertEqual(b["metadata"]["draft"]["description"], "d2")
        with self.assertRaises(ValueError):
            fintake.draft_answer(cli, bid, {"action": "approve", "title": "T", "desc": "D", "acceptance": "A", "areas": ["nope"]})
        fintake.draft_answer(cli, bid, {"action": "approve", "gate": fqueue.gates(b, "open")[0]["id"], "title": "Fix every inn's price",
                                        "desc": "mine", "acceptance": "A", "areas": ["ui", "data"], "priority": 3, "signoff": True})
        b = self.bead(bid)
        self.assertEqual((b["title"], b["description"], b["acceptance_criteria"], b["priority"]), ("Fix every inn's price", "mine", "A", 3))
        self.assertTrue({"lane:code", "area:ui", "area:data", "signoff"} <= set(fqueue.labels(b)))
        self.assertFalse({"lane:triage", "draft"} & set(fqueue.labels(b)))
        self.assertEqual(fqueue.phase(b), "")
        self.assertTrue(self.run_until(lambda: len(self.calls()) >= 3))                # a worker takes it
        self.assertTrue(self.calls()[2]["actor"].startswith("worker"))

    def test_a_request_the_agent_would_drop_comes_back_to_the_user(self):
        bid = self.q.create("n", "n", "", ["lane:triage", "draft"])
        self.plan([{"structured": {"summary": "s", "beads": [{"id": bid, "action": "drop", "why": "The menu shows it already."}]}}])
        self.tick()
        self.settle()
        b = self.bead(bid)
        self.assertEqual(fqueue.phase(b), "waiting-user")
        self.assertIn("The menu shows it already.", fqueue.gates(b, "open")[0]["description"])
        fqueue.Queue(self.cfg["repo"], "factory-cli").resolve_gate(fqueue.gates(b, "open")[0]["id"], "drop")
        self.settle()
        self.assertTrue(self.closed(bid))

    def test_a_rejected_draft_is_closed(self):
        bid = self.q.create("n", "n", "", ["lane:triage", "draft"])
        self.plan([{"structured": {"summary": "s", "beads": [{"id": bid, "action": "ready", "title": "T", "description": "d", "acceptance": "a", "areas": ["ui"]}]}}])
        self.tick()
        self.settle()
        fintake.draft_answer(fqueue.Queue(self.cfg["repo"], "factory-cli"), bid, {"action": "reject", "note": "no"})
        self.assertTrue(self.closed(bid))


class F5Case(FactoryBase):
    def setUp(self):
        super().setUp()
        self.cfg["code_slots"] = 2

    def test_disjoint_areas_run_at_once_and_merge_in_one_batch(self):
        self.cfg["batch_min"] = 2
        self.cfg["batch_wait"] = 3600
        a, b = self.add("a", areas=("ui",)), self.add("b", areas=("docs",))
        self.plan([dict(DONE, sleep=4), dict(DONE, sleep=4), APPROVE, APPROVE])
        self.tick()
        calls = self.wait_calls(2)
        self.assertEqual(sorted(os.path.basename(c["cwd"]) for c in calls), ["f-slot-1", "f-slot-2"])
        self.assertTrue(self.run_until(lambda: self.closed(a) and self.closed(b), ticks=16))
        self.assertEqual(len(fstate.load(self.cfg)["merged"]), 1)

    def test_one_area_runs_in_turn_and_a_claimed_area_starts_nothing(self):
        a, b = self.add("a", areas=("ui",)), self.add("b", areas=("ui",))
        c = self.add("c", areas=("docs",))
        claim = self.q.create("Claimed by the user: docs", "x", "", ["user-claim", "area:docs"])
        self.q.hold(claim)
        self.plan([dict(DONE, sleep=15), DONE, DONE])  # outlasts the two ticks below, also in a parallel run
        self.tick()
        self.tick()
        self.assertEqual(len(self.wait_calls(1)), 1)                                   # b waits for a's area; c is claimed
        self.assertEqual(self.bead(c)["status"], "open")
        self.q.bd("close", claim, "--reason", "unclaimed", "--force")
        self.assertTrue(self.run_until(lambda: len(self.calls()) >= 3))


class ToolsCase(FactoryBase):
    def test_a_tools_only_change_is_reviewed_and_merged_into_the_tools_repo(self):
        bid = self.add(areas=("tools",))
        done = {"structured": DONE["structured"], "tools_write": {"hw/new.py": "x = 1\n"}}
        self.plan([done, APPROVE])
        self.tick()
        self.assertTrue(self.run_until(lambda: self.closed(bid)))
        tools = self.cfg["tools_repo"]
        self.assertTrue(os.path.exists(os.path.join(tools, "hw", "new.py")))
        self.assertIn("checked out (detached) at", self.calls()[1]["argv"][1])      # the reviewer was shown it
        self.assertNotIn(f"f/{bid}", subprocess.run(["git", "-C", tools, "branch"], capture_output=True, text=True).stdout)
        self.assertEqual(subprocess.run(["git", "-C", tools, "status", "--porcelain"], capture_output=True, text=True).stdout, "")

    def test_a_change_to_the_factory_s_own_code_is_left_for_the_user(self):
        bid = self.add(areas=("tools",))
        done = {"structured": DONE["structured"], "tools_write": {"factory/dispatch.py": "boom\n"}}
        self.plan([done, APPROVE])
        self.tick()
        self.assertTrue(self.run_until(lambda: self.closed(bid)))
        tools = self.cfg["tools_repo"]
        self.assertFalse(os.path.exists(os.path.join(tools, "factory", "dispatch.py")))
        self.assertIn(f"f/{bid}", subprocess.run(["git", "-C", tools, "branch"], capture_output=True, text=True).stdout)
        reason = self.bead(bid)["close_reason"]
        self.assertTrue(reason.startswith("merged in batch "), reason)
        self.assertIn(f"NOT IN FORCE YET: its tools-repo branch `f/{bid}` waits for a hand merge", reason)
        for _ in range(3):                       # the page names the branch on every later tick, not only at the batch
            self.tick()
            page = self.page()
            self.assertIn("Needs you (1)", page)
            self.assertRegex(page, rf"<td>{bid}</td><td><code>f/{bid}</code></td><td>1 commit</td><td>closed \d min ago</td>")
            self.assertIn("changes factory/", page)
            self.assertIn(f"git -C {tools} merge --no-ff f/{bid}", page)
        self.assertEqual([w["branch"] for w in fpage.data(self.cfg, self.q, fstate.load(self.cfg))["tools_waiting"]], [f"f/{bid}"])
        git(tools, "-c", "user.name=u", "-c", "user.email=u@example.invalid", "merge", "-q", "--no-ff", "--no-edit", f"f/{bid}")
        self.tick()                              # the user's hand merge: the notice is gone on the next tick
        self.assertNotIn(f"f/{bid}", self.page())
        self.assertIn("Needs you (0)", self.page())
        self.assertEqual(fstate.load(self.cfg)["tools_waiting"], [])

    def test_a_tools_branch_is_listed_only_for_a_bead_closed_as_merged(self):
        tools = self.cfg["tools_repo"]
        open_bead, rejected, merged = self.add("a"), self.add("b"), self.add("c")
        for bid in (open_bead, rejected, merged):
            git(tools, "branch", f"f/{bid}")
            wt = os.path.join(self.tmp, f"wt-{bid}")
            git(tools, "worktree", "add", "-q", wt, f"f/{bid}")
            os.makedirs(os.path.join(wt, "factory"))
            with open(os.path.join(wt, "factory", f"{bid}.py"), "w") as f:
                f.write("x = 1\n")
            git(wt, "add", "-A")
            git(wt, "-c", "user.name=w", "-c", "user.email=w@example.invalid", "commit", "-q", "-m", "work")
        git(tools, "branch", "f/not-a-bead", f"f/{merged}")
        self.q.bd("close", rejected, "--reason", "rejected by the user", "--force")
        self.q.bd("close", merged, "--reason", "merged in batch 20261225-191410", "--force")      # a close of before this pass
        rows = ftools.waiting(self.cfg, self.q)
        self.assertEqual([(w["bead"], w["commits"], w["factory"]) for w in rows], [(merged, 1, True)])
        self.assertIn("NOT in force", ftools.notices(rows)[0])
        self.assertEqual([ftools.age(s) for s in (0, 3599, 3600, 2 * 86400)], ["0 min", "59 min", "1 h", "2 days"])


class HouseCase(FactoryCase):
    """PLAN.md 22: an approved removal of merged worktrees and branches is the dispatcher's, not the worker's."""
    def old(self, name="old", repo=None):
        repo = repo or self.cfg["repo"]
        wt = os.path.join(repo, ".claude", "worktrees", name)
        git(repo, "worktree", "add", "-q", "-b", name + "-work", wt)
        return wt

    def ask(self, wt, name="old", **kw):
        return {"structured": {"status": "needs-user", "summary": "s", "gate": {"play": "not-run"},
                               "question": {"text": "Remove the merged worktree?", "options": ["1A remove", "1B keep"]},
                               "housekeeping": dict({"remove": [{"repo": "game", "worktree": wt, "branch": name + "-work"}]}, **kw)}}

    def answer(self, bid, text):
        gate = fqueue.gates(self.bead(bid), "open")[0]
        fqueue.Queue(self.cfg["repo"], "factory-cli").resolve_gate(gate["id"], text)
        return gate

    def test_an_empty_housekeeping_list_on_a_finished_result_is_no_housekeeping(self):
        # tf-0uce0 and tf-prwe, 2026-12-29: `"housekeeping": {"remove": []}` on a `done` result failed the run
        bid = self.add("work")
        self.plan([dict(DONE, structured=dict(DONE["structured"], housekeeping={"remove": []})), APPROVE])
        self.tick()
        self.assertTrue(self.run_until(lambda: self.closed(bid), ticks=30))
        self.assertEqual(len(self.calls()), 2)                                       # one worker run, one review

    def listed(self, repo=None):
        return subprocess.run(["git", "-C", repo or self.cfg["repo"], "worktree", "list"], capture_output=True, text=True).stdout

    def branches(self):
        return subprocess.run(["git", "-C", self.cfg["repo"], "branch"], capture_output=True, text=True).stdout

    def test_an_approved_removal_is_carried_out_by_the_dispatcher_and_closes_the_bead(self):
        wt, bid = self.old(), self.add()
        self.plan([self.ask(wt, close=True)])
        self.tick()
        self.settle()
        self.assertEqual(fqueue.phase(self.bead(bid)), "waiting-user")
        self.assertIn(wt, self.listed())                                             # nothing before the answer
        gate = self.answer(bid, "answered: 1A\n- 1. The worktree: A (remove)")
        self.assertIn("the dispatcher itself removes: worktree " + wt, gate["description"])
        self.tick()
        self.assertTrue(self.closed(bid))
        self.assertNotIn(wt, self.listed())
        self.assertFalse(os.path.exists(wt))
        self.assertNotIn("old-work", self.branches())
        self.assertEqual(len(self.calls()), 1)                                       # no second run

    def test_without_close_the_worker_is_run_again_and_told_what_was_removed(self):
        wt, bid = self.old(), self.add()
        self.plan([self.ask(wt), DONE])
        self.tick()
        self.settle()
        self.answer(bid, "yes")
        self.tick()
        self.assertNotIn(wt, self.listed())
        self.assertIn("- removed worktree " + wt, self.wait_calls(2)[1]["argv"][1])
        self.settle()
        self.assertEqual(fqueue.phase(self.bead(bid)), "review")
        self.assertFalse(self.bead(bid)["metadata"].get("housekeeping_result"))

    def test_another_answer_removes_nothing(self):
        wt, bid = self.old(), self.add()
        self.plan([self.ask(wt, close=True), DONE])
        self.tick()
        self.settle()
        self.answer(bid, "answered: 1B\n- 1. The worktree: B (keep)")
        self.tick()
        self.assertIn(wt, self.listed())
        self.assertIn("old-work", self.branches())
        self.assertFalse(self.closed(bid))
        self.assertIn("the dispatcher removed nothing", self.wait_calls(2)[1]["argv"][1])

    def test_a_dirty_worktree_or_an_unmerged_branch_is_refused_before_the_user_is_asked(self):
        wt, bid = self.old(), self.add()
        with open(os.path.join(wt, "left.txt"), "w") as f:
            f.write("unsaved\n")
        self.plan([self.ask(wt)])
        self.tick()
        self.settle()
        b = self.bead(bid)
        self.assertIn("it is not clean: 1 changed or untracked file(s)", b["metadata"]["failure"])
        self.assertEqual(fqueue.gates(b, "open"), [])
        git(wt, "add", "left.txt")
        git(wt, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "unmerged")
        item = {"repo": "game", "worktree": wt, "branch": "old-work"}
        self.assertIn("is not merged into mainline", fhouse.refusal(self.cfg, item))
        self.assertIn("branch old-work is refused: it is not merged into mainline",
                      fhouse.refusal(self.cfg, {"repo": "game", "branch": "old-work"}))
        self.assertEqual(fhouse.carry(self.cfg, item)[0], False)
        self.assertIn(wt, self.listed())

    def test_a_worktree_dirtied_after_the_question_is_refused_at_the_answer_and_the_worker_is_told(self):
        wt, bid = self.old(), self.add()
        self.plan([self.ask(wt, close=True), DONE])
        self.tick()
        self.settle()
        with open(os.path.join(wt, "late.txt"), "w") as f:
            f.write("new work\n")
        self.answer(bid, "approve")
        self.tick()
        self.assertIn(wt, self.listed())
        self.assertIn("old-work", self.branches())                                   # all of a removal or none of it
        self.assertFalse(self.closed(bid))
        prompt = self.wait_calls(2)[1]["argv"][1]
        self.assertIn("- REFUSED: worktree " + wt + " is refused: it is not clean", prompt)

    def test_the_main_checkout_the_factory_s_worktrees_and_the_mainline_are_never_removed(self):
        repo, tools = self.cfg["repo"], self.cfg["tools_repo"]
        slot = self.old("f-slot-9")
        self.assertIn("main checkout", fhouse.refusal(self.cfg, {"repo": "game", "worktree": repo}))
        self.assertIn("factory's own", fhouse.refusal(self.cfg, {"repo": "game", "worktree": slot}))
        self.assertIn("not a worktree", fhouse.refusal(self.cfg, {"repo": "game", "worktree": self.tmp}))
        self.assertIn("not a worktree", fhouse.refusal(self.cfg, {"repo": "tools", "worktree": slot}))
        self.assertIn("mainline", fhouse.refusal(self.cfg, {"repo": "game", "branch": "mainline"}))
        self.assertIn("mainline", fhouse.refusal(self.cfg, {"repo": "tools", "branch": "main"}))
        self.assertIn("not a branch name", fhouse.refusal(self.cfg, {"repo": "game", "branch": "-D"}))
        self.assertIn("checked out in", fhouse.refusal(self.cfg, {"repo": "game", "branch": "f-slot-9-work"}))
        other = self.old("spare", tools)                                             # the tools repo is the same route
        self.assertEqual(fhouse.carry(self.cfg, {"repo": "tools", "worktree": other, "branch": "spare-work"})[0], True)
        self.assertNotIn(other, self.listed(tools))

    def test_housekeeping_outside_a_question_or_badly_written_is_a_failure(self):
        wt, bid = self.old(), self.add()
        self.plan([dict(DONE, structured=dict(DONE["structured"], housekeeping={"remove": [{"repo": "game", "worktree": wt}]}))])
        self.tick()
        self.settle()
        self.assertIn("only on the user's approval", self.bead(bid)["metadata"]["failure"])
        self.assertIn(wt, self.listed())
        self.assertTrue(fhouse.shape({"remove": [{"repo": "game"}]}))
        self.assertTrue(fhouse.shape({"remove": [{"repo": "other", "branch": "x"}]}))
        self.assertTrue(fhouse.shape({"remove": []}))
        for no in ("answered: 1A 2B", "1B", "approve the first only", "changes requested: 1A", "reject", ""):
            self.assertIsNone(fhouse.YES.match(no), no)
        for yes in ("answered: 1A", "approve: 1A 2A", "1A", "yes", "Approve.", "ok"):
            self.assertIsNotNone(fhouse.YES.match(yes), yes)


class BranchCase(FactoryBase):
    """PLAN.md 25: the `f/{id}` branch of a closed bead is deleted once it is merged, in both repos, with
    `git branch -d` through the housekeeping routine; anything else is left in place with a logged reason."""
    def names(self, repo):
        out = subprocess.run(["git", "-C", repo, "for-each-ref", "--format=%(refname:short)", "refs/heads/"],
                             capture_output=True, text=True).stdout
        return out.split()

    def log(self):
        with open(os.path.join(self.cfg["factory_dir"], "factory.log")) as f:
            return f.read()

    def test_a_merged_branch_of_a_closed_bead_is_deleted_in_both_repos_and_logged(self):
        bid = self.add(areas=("tools",))
        self.plan([dict(DONE, tools_write={"hw/new.py": "x = 1\n"}), APPROVE])
        self.tick()
        self.assertTrue(self.run_until(lambda: self.closed(bid)))
        repo, tools = self.cfg["repo"], self.cfg["tools_repo"]
        self.assertNotIn(f"f/{bid}", self.names(repo))                 # the idle slot that held it was detached first
        self.assertNotIn(f"f/{bid}", self.names(tools))
        self.assertTrue(os.path.exists(os.path.join(tools, "hw", "new.py")))        # merged, so nothing is lost
        self.assertIn(f"{bid}: closed and merged, deleted branch f/{bid} (game repo)", self.log())
        self.assertIn(f"{bid}: closed and merged, deleted branch f/{bid} (tools repo)", self.log())
        self.assertEqual(fstate.load(self.cfg).get("branch_kept"), {})

    def test_an_unmerged_branch_is_left_with_one_logged_reason_until_it_is_merged_by_hand(self):
        bid = self.add(areas=("tools",))
        self.plan([{"structured": DONE["structured"], "tools_write": {"factory/dispatch.py": "boom\n"}}, APPROVE])
        self.tick()
        self.assertTrue(self.run_until(lambda: self.closed(bid)))
        tools = self.cfg["tools_repo"]
        self.settle()
        self.settle()
        self.assertIn(f"f/{bid}", self.names(tools))
        line = f"{bid}: branch f/{bid} (tools repo) left in place: its bead is closed, but branch f/{bid} is refused: it is not merged into main"
        self.assertEqual(self.log().count(line), 1)                                  # said once, not on every tick
        self.assertNotIn(f"f/{bid}", self.names(self.cfg["repo"]))                   # the game branch had no such hold
        git(tools, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "merge", "-q", "--no-ff", "--no-edit", f"f/{bid}")
        self.tick()
        self.assertNotIn(f"f/{bid}", self.names(tools))
        self.assertIn(f"{bid}: closed and merged, deleted branch f/{bid} (tools repo)", self.log())

    def test_a_branch_checked_out_elsewhere_or_of_a_bead_open_again_is_left(self):
        repo = self.cfg["repo"]
        bid = self.q.create("old", "do old", "it works", ["area:docs"])              # no lane: the factory starts no run
        other = self.q.create("live", "do live", "it works", ["area:docs"])
        wt = os.path.join(repo, ".claude", "worktrees", "mine")
        git(repo, "worktree", "add", "-q", "-b", f"f/{bid}", wt)                    # the user's worktree, not an f-* one
        git(repo, "branch", f"f/{other}")
        git(repo, "branch", "f/not-a-bead")
        self.q.close(bid, "done by hand")
        self.tick()
        for name in (f"f/{bid}", f"f/{other}", "f/not-a-bead"):
            self.assertIn(name, self.names(repo))
        self.assertIn(f"{bid}: branch f/{bid} (game repo) left in place: its bead is closed, but branch f/{bid} is refused: "
                      f"it is checked out in {wt}", self.log())
        self.assertNotIn(other + ":", self.log())                                    # a bead in flight is not news
        self.assertNotIn("not-a-bead", self.log())
        self.q.reopen(bid)
        git(repo, "worktree", "remove", wt)
        self.tick()
        self.assertIn(f"f/{bid}", self.names(repo))                                  # open again: it may run again
        self.assertIn(f"{bid}: branch f/{bid} (game repo) left in place: its bead is open again", self.log())
        self.q.close(bid, "done by hand")
        self.q.close(other, "done by hand")
        self.tick()
        self.assertEqual([n for n in self.names(repo) if n.startswith("f/")], ["f/not-a-bead"])

    def test_nothing_in_the_route_forces_a_deletion_or_reaches_a_remote(self):
        here = os.path.dirname(HERE)
        calls = []
        for name in ("fbranch.py", "fhouse.py"):                                     # every git call of the route
            with open(os.path.join(here, name)) as f:
                calls += [line.strip() for line in f if "_git(" in line and "def _git" not in line]
        self.assertTrue(any('"branch", "-d"' in c for c in calls))
        self.assertFalse(any("subprocess" in line for line in open(os.path.join(here, "fbranch.py"))))
        for word in ('"-D"', '"--force"', '"-f"', '"push"', '"--delete"', '"-r"', "remotes"):
            self.assertEqual([c for c in calls if word in c], [], word)


for _case in (F2Case, F3Case, F4Case, F5Case, ToolsCase, HouseCase, BranchCase):                       # the later cases reuse the fixture, not the first case's tests
    for _name in [n for n in dir(FactoryCase) if n.startswith("test_")]:
        setattr(_case, _name, None)


AUTH = {"stderr": "Midway session expired", "raw": "", "exit": 1}      # a run that ended on the sign-in
NOTE = "was cut off at"                                              # of the auth_note a worker's next run is given


def cli():
    """The `factory` script as a module (it has no .py suffix), loaded once."""
    if "factory_cli" not in sys.modules:
        import importlib.machinery
        import importlib.util
        loader = importlib.machinery.SourceFileLoader("factory_cli", os.path.join(os.path.dirname(HERE), "factory"))
        mod = importlib.util.module_from_spec(importlib.util.spec_from_loader("factory_cli", loader))
        loader.exec_module(mod)
        sys.modules["factory_cli"] = mod
    return sys.modules["factory_cli"]


class AuthCase(FactoryBase):
    """AUTH_EXPIRY_PLAN.md 6: a run that ends on the sign-in is not a failed run, and the factory holds itself."""

    def held(self):
        return fstate.auth_held(self.cfg)

    def test_01_a_worker_s_run_from_a_ready_bead_goes_back_ready_and_the_next_run_is_told_once(self):
        bid = self.add()
        self.plan([AUTH, DONE, DONE])
        self.tick()
        self.assertIn("held", self.settle())
        b = self.untouched(bid)
        self.assertFalse(b.get("assignee"))
        self.assertFalse(b["metadata"].get("fails"))
        self.assertEqual(b["metadata"]["auth_fails"], 1)
        self.assertIn("Midway session expired", self.held()["line"])
        with open(os.path.join(self.cfg["factory_dir"], "factory.log")) as f:
            self.assertIn(f"{bid}: the sign-in expired; not counted", f.read())
        self.assertEqual(self.tick().count("held"), 1)                               # held: nothing starts
        self.assertEqual(len(self.calls()), 1)
        self.assertTrue(fstate.auth_clear(self.cfg))
        self.assertIn(bid, self.tick())
        self.assertEqual(self.wait_calls(2)[1]["argv"][1].count(NOTE), 1)
        self.assertFalse(self.bead(bid)["metadata"].get("auth_note"))
        self.settle()
        self.assertEqual(fqueue.phase(self.bead(bid)), "review")
        self.assertEqual(self.bead(bid)["metadata"]["auth_fails"], 0)

    def test_02_a_worker_s_run_from_rework_goes_back_to_rework(self):
        bid = self.add()
        self.plan([FAILED, AUTH, DONE])
        self.tick()
        self.settle()                                                                # the failure, and the retry starts
        self.assertTrue(self.run_until(self.held))
        b = self.bead(bid)
        self.assertEqual((b["status"], fqueue.phase(b), b["metadata"]["fails"]), ("open", "rework", 1))
        self.assertIn("could not", b["metadata"]["failure"])
        self.assertEqual(fqueue.gates(b, "open"), [])
        fstate.auth_clear(self.cfg)
        self.tick()
        prompt = self.wait_calls(3)[2]["argv"][1]
        self.assertEqual(prompt.count(NOTE), 1)
        self.assertIn("could not", prompt)

    def test_03_a_reviewer_s_run_goes_back_to_review(self):
        bid = self.add()
        self.plan([DONE, AUTH])
        self.tick()
        self.assertTrue(self.run_until(self.held))
        self.assertEqual(len(self.calls()), 2)
        b = self.untouched(bid, "review", "in_progress")
        self.assertFalse(b["metadata"].get("review_fails"))
        self.assertFalse(b["metadata"].get("auth_note"))                             # the note is a worker's only

    def test_04_an_art_run_goes_back_open_and_frees_the_browser(self):
        import fart
        d = os.path.join(self.cfg["wip"], "packs", "item-art", "pi1")
        os.makedirs(d)
        rid = self.q.create("Render: item-art pi1", "d", "acc", ["lane:art"],
                            metadata={"pack": d, "pipeline": "item-art", "check": "good"})
        self.plan([AUTH])
        self.tick()
        self.assertTrue(self.run_until(self.held))
        b = self.untouched(rid)
        self.assertFalse(b["metadata"].get("fails"))
        self.assertFalse(b.get("defer_until"))
        self.assertIsNone(fart.holder(self.cfg))

    def test_05_a_triage_run_puts_every_note_back(self):
        ids = [self.q.create(t, t, "", ["lane:triage"]) for t in ("one", "two", "three")]
        self.plan([AUTH])
        self.tick()
        self.assertTrue(self.run_until(self.held))
        self.assertEqual(len(self.calls()), 1)
        for bid in ids:
            self.assertFalse(self.untouched(bid)["metadata"].get("fails"))

    def test_06_while_held_nothing_starts_and_an_answer_is_still_applied(self):
        asked = self.q.create("art", "d", "acc", ["lane:code", "area:docs", "signoff"])
        self.plan([DONE, APPROVE])
        self.tick()
        self.assertTrue(self.run_until(lambda: fqueue.gates(self.bead(asked), "open")))
        gate = fqueue.gates(self.bead(asked), "open")[0]
        fstate.auth_set(self.cfg, "by the test")
        self.add("ready", areas=("ui",))
        rev, app = self.add("rev", areas=("a",)), self.add("app", areas=("b",))
        for bid, ph in ((rev, "review"), (app, "approved")):
            self.q.hold(bid)
            self.q.set_phase(bid, ph)
        d = os.path.join(self.cfg["wip"], "packs", "item-art", "pi1")
        os.makedirs(d)
        self.q.create("Render: item-art pi1", "d", "acc", ["lane:art"], metadata={"pack": d, "pipeline": "item-art", "check": "good"})
        self.q.create("a note", "a note", "", ["lane:triage"])
        fqueue.Queue(self.cfg["repo"], "factory-cli").resolve_gate(gate["id"], "approve")
        self.assertIn("held: the sign-in expired", self.tick())
        self.tick()
        self.assertEqual(len(self.calls()), 2)                                       # the two runs before the hold only
        state = fstate.load(self.cfg)
        self.assertEqual((state["children"], state.get("batch")), ({}, None))
        self.assertTrue(self.bead(asked)["metadata"]["signed"])                      # the answer was taken
        self.assertFalse(self.closed(asked))                                         # and no batch merged it
        self.assertIn("held: the sign-in expired", self.out("status"))
        self.assertIn("held: the sign-in expired", self.page())
        self.assertIn("held: the sign-in expired", dispatch.tick(self.cfg, dry=True))

    def test_07_08_a_failing_probe_holds_before_any_run_and_a_passing_one_lifts_it(self):
        bid = self.add()
        self.cfg["auth_probe"] = [["false"]]
        self.assertIn("held", self.tick())
        self.assertTrue(self.held()["line"].startswith("probe: false: exit 1"))
        self.assertEqual(self.calls(), [])
        self.assertFalse(os.path.exists(os.path.join(self.cfg["factory_dir"], "runs")))
        self.assertEqual(self.bead(bid)["status"], "open")
        self.cfg["auth_probe"] = [["true"]]
        self.assertIn(bid, self.tick())
        self.assertIsNone(self.held())
        self.assertEqual(fqueue.phase(self.bead(bid)), "running")

    def test_09_one_notification_when_held_and_one_when_running_again(self):
        from unittest import mock
        self.cfg.update(notify=True, auth_probe=[["false"]])
        with mock.patch.object(fpage, "_send") as send:
            for _ in range(4):
                self.tick()
            self.cfg["auth_probe"] = [["true"]]
            self.tick()
            self.tick()
            fstate.auth_set(self.cfg, "x")
            self.out("auth", action="clear")
        texts = [c.args[2] for c in send.call_args_list]
        self.assertEqual(len([t for t in texts if t.startswith("Factory held")]), 1)
        self.assertEqual(len([t for t in texts if t.startswith("Factory running again")]), 1)
        self.assertEqual(len(texts), 2)

    def test_10_a_finished_run_is_applied_whatever_its_tools_printed(self):
        bid = self.add()
        self.plan([dict(DONE, stderr="ExpiredToken: the security token included in the request is expired")])
        self.tick()
        self.settle()
        self.assertEqual(fqueue.phase(self.bead(bid)), "review")
        self.assertIsNone(self.held())

    def test_11_a_run_that_dies_without_a_sign_in_line_is_counted(self):
        bid = self.add()
        self.plan([{"stderr": "boom", "raw": "", "exit": 1}, DONE])
        self.tick()
        self.settle()
        self.assertEqual(self.bead(bid)["metadata"]["fails"], 1)
        self.assertIsNone(self.held())

    def test_12_a_stopped_run_that_ended_on_the_sign_in_is_a_sign_in_failure(self):
        bid = self.add()
        self.plan([dict(AUTH, sleep=1)])
        self.tick()
        state = fstate.load(self.cfg)
        state["children"][bid]["stopped"] = True
        fstate.save(self.cfg, state)
        self.settle()
        b = self.untouched(bid)
        self.assertEqual((b["metadata"]["auth_fails"], b["metadata"].get("fails") or 0), (1, 0))
        self.assertTrue(self.held())

    def test_13_three_sign_in_failures_while_the_probe_passes_are_counted_as_a_failure(self):
        self.cfg["auth_probe"] = [["true"]]
        bid = self.add()
        self.plan([AUTH, AUTH, AUTH, DONE])
        self.tick()
        self.settle()
        self.settle()
        self.assertEqual(self.bead(bid)["metadata"]["auth_fails"], 2)
        self.assertFalse(self.bead(bid)["metadata"].get("fails"))
        self.settle()
        m = self.bead(bid)["metadata"]
        self.assertEqual((m["fails"], m["auth_fails"]), (1, 0))
        self.assertIn("Midway session expired", m["failure"])
        self.assertIn("sign-in", m["failure"])

    def test_13b_a_result_between_sign_in_failures_resets_their_count(self):
        self.cfg["auth_probe"] = [["true"]]
        bid = self.add()
        self.plan([AUTH, AUTH, DONE])
        self.tick()
        self.settle()
        self.settle()
        self.assertEqual(self.bead(bid)["metadata"]["auth_fails"], 2)
        self.settle()
        b = self.bead(bid)
        self.assertEqual((fqueue.phase(b), b["metadata"]["auth_fails"]), ("review", 0))

    def test_14_the_user_s_pause_and_the_hold_are_separate(self):
        fstate.auth_set(self.cfg, "x")
        self.out("pause", why="mine")
        self.cfg["auth_probe"] = [["true"]]
        self.tick()
        self.assertIsNone(self.held())
        self.assertTrue(fstate.paused(self.cfg))                                     # the lift did not resume it
        self.cfg["auth_probe"] = []
        fstate.auth_set(self.cfg, "x")
        self.out("resume", ignore_nightly=False)
        self.assertFalse(fstate.paused(self.cfg))
        self.assertTrue(self.held())                                                 # the resume did not lift it
        self.assertIn("Cause: x", self.out("auth", action=None))
        self.assertIn("lifted", self.out("auth", action="clear"))
        self.assertIsNone(self.held())
        self.assertIn("not held", self.out("auth", action=None))

    def test_15_an_expired_sign_in_costs_two_runs_and_no_question(self):
        self.cfg["code_slots"] = 2
        ids = [self.add(f"t{n}", areas=(f"a{n}",)) for n in range(10)]
        self.plan([AUTH] * 10)
        self.tick()                                                                  # 15a: no probe; two runs start
        for _ in range(8):
            self.settle()
        self.assertEqual(len(self.calls()), 2)
        self.assertFalse(self.q.open_gates())
        for bid in ids:
            b = self.bead(bid)
            self.assertEqual((b["status"], fqueue.phase(b), (b.get("metadata") or {}).get("fails") or 0), ("open", "", 0))
        fstate.auth_clear(self.cfg)                                                  # 15b: the probe holds before any run
        self.cfg["auth_probe"] = [["false"]]
        for _ in range(3):
            self.tick()
        self.assertEqual(len(self.calls()), 2)
        self.assertFalse(self.q.open_gates())


class StopCase(FactoryBase):
    """PLAN.md 3.2 "Run limits": a run ended by `factory stop` is not a failed run, whatever its kind. The worker's
    is FactoryCase.test_stop_is_not_counted."""

    def stop(self, kind, calls):
        """Wait for the run of that kind to be live, end it with the real `factory stop`, and apply its end."""
        self.wait_calls(calls)
        child = next(c for c in fstate.load(self.cfg)["children"].values() if c["kind"] == kind)
        self.assertIn("stopped the run", self.out("stop"))
        end = time.time() + 20
        while fstate.alive(child["pid"]) and time.time() < end:
            time.sleep(0.1)
        self.assertFalse(fstate.alive(child["pid"]))
        self.tick()                                                                  # paused: it reaps and starts nothing
        self.assertEqual(fstate.load(self.cfg)["children"], {})
        with open(os.path.join(self.cfg["factory_dir"], "factory.log")) as f:
            self.assertIn(f"the {kind} run was interrupted (sleep or stop); not counted", f.read())

    def until_reviewing(self):
        """Tick until the reviewer's run is live. Not `run_until` on the call count: `settle` waits for every live
        child, so when the tick that applies the worker's result also starts the review (a fast `bd`), it would
        wait the review out before the count is read (2026-12-30, bd 1.5)."""
        for _ in range(12):
            if any(c["kind"] == "reviewer" for c in fstate.load(self.cfg)["children"].values()):
                return self.wait_calls(2)
            self.settle()
        self.fail("no review started")

    def test_a_stopped_reviewer_leaves_the_bead_in_review_uncounted(self):
        bid = self.add()
        self.plan([DONE, {"sleep": 30}, APPROVE])
        self.tick()
        self.until_reviewing()
        self.stop("reviewer", 2)
        b = self.untouched(bid, "review", "in_progress")
        self.assertFalse(b["metadata"].get("review_fails"))
        fstate.set_paused(self.cfg, False)                                           # and the review starts again
        self.assertTrue(self.run_until(lambda: fqueue.phase(self.bead(bid)) == "approved" or self.closed(bid)))
        self.assertFalse(self.bead(bid)["metadata"].get("review_fails"))

    def test_a_stopped_triage_run_puts_every_note_back_uncounted(self):
        ids = [self.q.create(t, t, "", ["lane:triage"]) for t in ("one", "two", "three")]
        self.plan([{"sleep": 30}])
        self.tick()
        self.stop("triage", 1)
        for bid in ids:
            self.assertFalse(self.untouched(bid)["metadata"].get("fails"))

    def test_a_stopped_art_run_goes_back_open_unasked_however_often_and_frees_the_browser(self):
        import fart
        d = os.path.join(self.cfg["wip"], "packs", "item-art", "pi1")
        os.makedirs(d)
        rid = self.q.create("Render: item-art pi1", "d", "acc", ["lane:art"],
                            metadata={"pack": d, "pipeline": "item-art", "check": "good"})
        self.plan([{"sleep": 30}] * 3)
        for n in (1, 2, 3):                                                          # more stops than max_fails
            self.tick()
            self.stop("art", n)
            b = self.untouched(rid)
            self.assertFalse(b["metadata"].get("fails"))
            self.assertFalse(b.get("defer_until"))
            self.assertIsNone(fart.holder(self.cfg))
            fstate.set_paused(self.cfg, False)

    def test_a_run_that_had_reported_before_the_stop_is_applied(self):
        bid = self.add()
        self.plan([DONE, APPROVE])
        self.tick()
        self.until_reviewing()
        state = fstate.load(self.cfg)
        child = state["children"][bid]
        end = time.time() + 20
        while not os.path.exists(os.path.join(child["rundir"], "result.json")) and time.time() < end:
            time.sleep(0.1)
        child["stopped"] = True
        fstate.save(self.cfg, state)
        dispatch.reap(self.cfg, self.q, fstate.load(self.cfg))
        self.assertEqual(fqueue.phase(self.bead(bid)), "approved")


def test_ids():
    """Every test of this file as `Case.test_name`, each once."""
    loader = unittest.TestLoader()
    cases = [c for c in globals().values() if isinstance(c, type) and issubclass(c, unittest.TestCase)]
    cases.sort(key=lambda c: c.__name__)
    return [f"{c.__name__}.{n}" for c in cases for n in loader.getTestCaseNames(c)]


def run_parallel(jobs):
    """The whole file over `jobs` processes, each a plain `test_factory.py Case.test ...` run of its share. Every
    test has its own temporary repos, queue and FAKE_CLAUDE_DIR, so shards share nothing but the read-only
    template. The time of a test is `bd` processes started by the dispatcher (about 0.5 s each, a dozen a tick),
    which do not speed up; they do run side by side. Returns the exit code: 0 only if every shard passed and the
    shards together ran each test once."""
    ids = test_ids()
    shards = [ids[i::jobs] for i in range(jobs)]
    env = dict(os.environ, FACTORY_TEST_TEMPLATE=template(), FACTORY_TEST_JOBS="1")
    start = time.time()
    procs = [subprocess.Popen([sys.executable, "-I", os.path.abspath(__file__), "-v", *shard], env=env, text=True,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT) for shard in shards if shard]
    ran, bad = 0, 0
    for n, (p, shard) in enumerate(zip(procs, [x for x in shards if x]), 1):
        out = p.communicate()[0]
        m = re.search(r"^Ran (\d+) tests? in ", out, re.M)
        count = int(m.group(1)) if m else 0
        ran += count
        if p.returncode != 0 or count != len(shard):          # a shard runs exactly the tests it was given
            bad += 1
            print(f"---- shard {n} of {len(procs)}: exit {p.returncode}, ran {count} of {len(shard)} ----\n{out}", flush=True)
        else:
            print(f"shard {n} of {len(procs)}: {count} tests ok", flush=True)
    print(f"{'FAILED' if bad else 'OK'}: ran {ran} of {len(ids)} tests in {time.time() - start:.0f} s over {len(procs)} processes")
    return 1 if bad or ran != len(ids) else 0


if __name__ == "__main__":
    # A bare run is split over processes (FACTORY_TEST_JOBS, default 6; 1 is the plain serial run). A run that
    # names cases or tests, or passes any option, is unittest's own.
    JOBS = int(os.environ.get("FACTORY_TEST_JOBS", "6"))
    if len(sys.argv) == 1 and JOBS > 1:
        sys.exit(run_parallel(JOBS))
    unittest.main()
