"""The factory's tests: the transitions of PLAN.md 3.2 against a real `bd` in a temporary git repo, with a fake
`claude`.   python3 -I -m unittest discover -s factory/tests -t factory   (or: python3 -I factory/tests/test_factory.py)
"""
import json
import os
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
import fconfig     # noqa: E402
import fqueue      # noqa: E402
import fruns       # noqa: E402
import fstate      # noqa: E402

DONE = {"structured": {"status": "done", "summary": "did it", "gate": {"play": "pass"}}, "commit": True}
FAILED = {"structured": {"status": "failed", "summary": "could not", "gate": {"play": "fail"}}}


def git(repo, *args):
    subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True)


class FactoryCase(unittest.TestCase):
    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="sf-test-"))
        repo = os.path.join(self.tmp, "game")
        os.makedirs(repo)
        git(repo, "init", "-q", "-b", "mainline")
        git(repo, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "--allow-empty", "-m", "base")
        env = dict(os.environ, BD_NON_INTERACTIVE="1", BEADS_ACTOR="factory")
        subprocess.run(["bd", "init", "--stealth", "--skip-agents", "--skip-hooks", "--non-interactive", "-p", "tf"],
                       cwd=repo, env=env, check=True, capture_output=True)
        self.fake = os.path.join(self.tmp, "fake")
        os.makedirs(self.fake)
        os.environ["FAKE_CLAUDE_DIR"] = self.fake
        self.cfg = fconfig.load()
        self.cfg.update(repo=repo, wip=os.path.join(self.tmp, "wip"), factory_dir=os.path.join(self.tmp, "wip", "factory"),
                        claude_cmd=[sys.executable, "-I", os.path.join(HERE, "fake_claude.py")], wrap=[],
                        npm_ci=False, user_settings=os.path.join(self.tmp, "none.json"), code_slots=1,
                        limits={"worker": 60})
        self.q = fqueue.Queue(repo)
        self.plan([])

    def tearDown(self):
        for child in fstate.load(self.cfg)["children"].values():
            try:
                os.killpg(child["pid"], signal.SIGKILL)
            except ProcessLookupError:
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

    def settle(self, timeout=30):
        """Wait for every live child to write its result, then tick to apply it."""
        end = time.time() + timeout
        while time.time() < end:
            kids = fstate.load(self.cfg)["children"].values()
            if all(os.path.exists(os.path.join(c["rundir"], "result.json")) or not fstate.alive(c["pid"]) for c in kids):
                break
            time.sleep(0.1)
        return self.tick()

    def wait_calls(self, n, timeout=20):
        end = time.time() + timeout
        while len(self.calls()) < n and time.time() < end:
            time.sleep(0.1)
        return self.calls()

    def bead(self, bid):
        return self.q.show(bid)

    def ready_ids(self):
        return [b["id"] for b in self.q.ready()]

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
        for d in blockers:
            self.q.close(d["id"], "done")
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


if __name__ == "__main__":
    unittest.main()
