"""The tick's read cache of `fqueue.Queue.cached` (no `bd`: the process call is replaced by a recorder).
    python3 -I factory/tests/test_fqueue.py
"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import fqueue  # noqa: E402


class Recorder(fqueue.Queue):
    """A Queue whose `bd` is a list of the commands it was asked to run."""

    def __init__(self):
        super().__init__("/nowhere")
        self.ran = []
        self.gate_text = "Ad-hoc gate blocking tf-1"

    def _run(self, args, check):
        super()._drop_on_write(args)
        self.ran.append(list(args))
        if args[0] == "version":
            return "bd version 1.4.2 (x)"
        if args[0] == "list" and "gate" in args:
            return json.dumps([{"id": "g1", "description": self.gate_text}])
        if args[0] in ("list", "ready"):
            return json.dumps([{"id": "tf-1", "labels": ["phase:review"], "n": len(self.ran)}])
        return "tf-9\n" if args[0] == "create" else "{}"

    def count(self, verb):
        return sum(1 for a in self.ran if a[0] == verb)


class QueueCacheCase(unittest.TestCase):
    def test_outside_the_tick_every_read_runs_bd(self):
        q = Recorder()
        q.listing("--status", "open"), q.listing("--status", "open"), q.ready(), q.ready(), q.version(), q.version()
        q.open_gates(), q.open_gates()
        self.assertEqual((q.count("list"), q.count("ready"), q.count("version")), (4, 2, 2))

    def test_in_the_tick_a_read_runs_once_per_set_of_arguments(self):
        q = Recorder()
        with q.cached():
            for _ in range(3):
                q.listing("--status", "open"), q.listing("--status", "in_progress"), q.ready(), q.version()
                self.assertEqual(q.open_gates(), {"tf-1": [{"id": "g1", "description": q.gate_text}]})
        self.assertEqual((q.count("list"), q.count("ready"), q.count("version")), (3, 1, 1))

    def test_a_write_drops_every_entry_and_a_read_that_changes_nothing_keeps_them(self):
        q = Recorder()
        with q.cached():
            q.listing("--status", "open"), q.ready(), q.version()
            q.show("tf-1"), q.bdj("history", "tf-1", "--events"), q.bd("backup", "sync", check=False)
            q.listing("--status", "open"), q.ready()
            self.assertEqual((q.count("list"), q.count("ready")), (1, 1))
            for n, write in enumerate((lambda: q.set_phase("tf-1", "review"), lambda: q.hold("tf-1"),
                                       lambda: q.create("t", "d"), lambda: q.bd("close", "tf-1", "--reason", "x"),
                                       lambda: q.bdj("gate", "create", "--type=human", "--blocks", "tf-1")), start=2):
                write()
                q.listing("--status", "open"), q.ready(), q.version()
                self.assertEqual((q.count("list"), q.count("ready"), q.count("version")), (n, n, n))

    def test_a_caller_that_changes_a_row_does_not_change_the_next_read(self):
        q = Recorder()
        with q.cached():
            q.listing()[0]["labels"].append("mine")
            q.open_gates()["tf-1"].clear()
            self.assertEqual(q.listing()[0]["labels"], ["phase:review"])
            self.assertEqual(len(q.open_gates()["tf-1"]), 1)

    def test_the_cache_ends_with_the_tick_also_on_an_error_and_a_nested_use_shares_it(self):
        q = Recorder()
        with self.assertRaises(ValueError):
            with q.cached():
                q.ready()
                with q.cached():
                    q.ready()
                q.ready()                        # the inner `with` did not end the outer one's cache
                raise ValueError("a tick that fails")
        self.assertEqual(q.count("ready"), 1)
        q.ready(), q.ready()
        self.assertEqual(q.count("ready"), 3)

    def test_a_gate_that_names_no_bead_is_none_in_the_tick_too(self):
        q = Recorder()
        q.gate_text = "something else"
        with q.cached():
            self.assertIsNone(q.open_gates())
            self.assertIsNone(q.open_gates())
        self.assertEqual(q.count("list"), 1)


if __name__ == "__main__":
    unittest.main()
