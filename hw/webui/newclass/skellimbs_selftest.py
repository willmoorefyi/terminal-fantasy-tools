"""The limb audit's selftest (checks.py skeleton-limbs-selftest, also run by skeleton-selftest): the pure rules on
given numbers, then real frames of the game's atlas whole, with a limb painted out and with an arm behind the body."""
from __future__ import annotations

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import skel as K  # noqa: E402
import skelcheck as V  # noqa: E402
from skellimbs import *  # noqa: E402,F401,F403
from skellimbs import Game  # noqa: E402


def painted_out(rgba: np.ndarray, box: tuple, over: tuple | None = None) -> np.ndarray:
    """The cell with the px of the box (x0, y0, x1, y1; the last column and row left out) made empty, and the figure
    px of the box `over` (the part of the limb that lies over the body) painted in one outfit colour."""
    out = rgba.copy()
    for b in box if isinstance(box[0], tuple) else (box,):
        out[b[1]:b[3], b[0]:b[2]] = 0
    if over:
        part = out[over[1]:over[3], over[0]:over[2]]; part[part[..., 3] > 128] = (60, 90, 60, 255)
    return out


# the limbs of two real frames as boxes of cell px, read off the sheets. The ninja's VICTORY: the far arm raised
# beside the head, slim legs apart. The thief's READY: the near arm bent at the right side, under its scarf tails
# (a thin part in an arm's reach passes for a limb, the check's stated limit, so the tails go with the arm)
NINJA, THIEF = ("ninja", "victory"), ("thief", "ready")
FAR_ARM, NEAR_ARM = ((0, 0, 30, 20), (0, 20, 27, 33)), (50, 22, 80, 57)
LEGS = {"f": (0, 60, 40, 80), "n": (41, 60, 80, 80)}


def real(G: "Game", cls: str, frame: str):
    """(the cell, its skeleton, its grip, the class's telling colours) of a real key frame."""
    sh = G.atlas["sheets"][f"{cls}@hw"]; approved = json.loads((G.repo / "assets-src/gen/approved" / cls / "hw/battle.json").read_text())
    keys = [f for f in sh["poses"] if f in approved["poses"]]; sks, _, _ = key_skeletons(G, cls, keys)
    tell = telling([np.asarray(G.cell(sh, f)) for f in keys], [tuple(v) for v in approved["hand_colours"]])
    return np.asarray(G.cell(sh, frame)), sks[frame], sh["grips"].get(frame), tell, sks, sh


def selftest() -> bool:
    good = True

    def say(ok: bool, text: str) -> None:
        nonlocal good
        good &= bool(ok); print(f"{'PASS' if ok else 'FAIL'} selftest limbs: {text}")
    A = arm_rule                                          # side, tell, hand px, cover, on a limb, hand on figure, fist, thin
    say(A("n", True, 9, 1.0, 0.0, True, False, False)[0] == "OK" and A("f", True, 0, 0.0, 0.0, False, True, False)[0] == "OK"
        and A("f", False, 0, 0.9, 0.8, True, False, False)[0] == "OK" and A("n", False, 0, 0.0, 0.0, False, False, True)[0] == "OK",
        "an arm is OK by a hand at the joint, a hand elsewhere, a forearm on a limb clear of the body, or a thin limb in reach")
    say(A("f", True, 0, 1.0, 0.0, True, False, False)[0] == "HIDDEN" and A("n", False, 0, 1.0, 0.0, True, False, False)[0] == "HIDDEN"
        and A("n", True, 0, 1.0, 0.0, True, False, False)[0] == "INSIDE",
        "an arm over the body with no hand: the far arm HIDDEN, the near arm HIDDEN without telling colours, else settled by the class's keys")
    say(A("n", True, 0, 0.1, 0.0, False, False, False)[0] == "MISSING" and A("f", False, 0, 0.3, 0.0, False, False, False)[0] == "MISSING",
        "an arm in the open with nothing under it and nothing in reach is MISSING")
    say(settle(24, 25)[0] == "MISSING" and settle(5, 25)[0] == "HIDDEN" and settle(0, 0)[0] == "HIDDEN", "a near arm over the body with no hand is MISSING where the class shows the hand on most keys, else HIDDEN")
    R = legs_rule                                         # rows with two runs, widest run, cover n, cover f, foot n, foot f, feet apart
    say(set(v for v, _ in R(5, 6, 0.2, 0.2, False, False, 14).values()) == {"OK"} and set(v for v, _ in R(0, 16, 1.0, 1.0, True, True, 13).values()) == {"OK"},
        "two runs below the knee, or one wide mass over both shins, are two legs")
    say(R(0, 7, 1.0, 0.1, True, False, 14)["f"][0] == "MISSING" and R(0, 7, 1.0, 0.1, True, False, 14)["n"][0] == "OK" and R(0, 7, 0.0, 1.0, False, True, 14)["n"][0] == "MISSING"
        and R(0, 7, 1.0, 1.0, True, True, 3)["f"][0] == "HIDDEN", "one narrow leg: the other is MISSING when the model's feet are apart, HIDDEN when one foot is behind the other")
    say(frame_verdict([("a", "OK", ""), ("b", "HIDDEN", ""), ("c", "MISSING", "")]) == "MISSING" and frame_verdict([("a", "EXTRA", ""), ("b", "HIDDEN", "")]) == "EXTRA"
        and frame_verdict([("a", "OK", "")]) == "OK", "a frame's verdict is its worst part's")
    m = np.zeros((20, 20), bool); m[5:15, 5:15] = True; m[9:11, 15:20] = True
    say(not opened(m, 1)[9, 18] and opened(m, 1)[10, 10]
        and row_runs(np.array([0, 1, 1, 0, 1, 0, 0, 1, 1], bool)) == [(1, 5), (7, 9)], "the opening and the row runs on a drawn mask")
    try:                                                  # real frames of the game checkout (C.GAME)
        G = Game(Path(C.GAME)); cell, sk, grip, tell, sks, sh = real(G, *NINJA); tcell, tsk, tgrip, ttell, _, _ = real(G, *THIEF)
    except (OSError, KeyError) as e:
        say(False, f"no {NINJA[0]} / {THIEF[0]} sheet in the game checkout {C.GAME} ({type(e).__name__}: {e})"); return good
    name, tname = f"the {NINJA[0]}'s {NINJA[1].upper()}", f"the {THIEF[0]}'s {THIEF[1].upper()}"

    def read(c, k, g, t):                                 # one frame as the audit reads it: a class that shows its near hand on every key
        r = judge(c, k, g, t)
        r["parts"] = [(n, settle(1, 1)[0], x) if v == "INSIDE" else (n, v, x) for n, v, x in r["parts"]]
        return finish(r)

    def bad(r):
        return [n for n, v, _ in r["parts"] if v != "OK"]
    for nm, w in ((name, read(cell, sk, grip, tell)), (tname, read(tcell, tsk, tgrip, ttell))):
        say(w["verdict"] == "OK", f"a whole frame ({nm}) is {w['verdict']}" + (f": {w['why']}" if w["why"] else ""))
    r = read(painted_out(cell, FAR_ARM), sk, grip, tell)
    say(r["verdict"] == "MISSING" and bad(r) == ["far arm"] and "forearm_f" in r["marks"] and "hand_f" in r["marks"], f"{name} with the far arm painted out is {r['verdict']} for {', '.join(bad(r)) or 'nothing'}" + ("" if bad(r) else f" ({r['parts'][:2]})"))
    r = read(painted_out(tcell, NEAR_ARM), tsk, tgrip, ttell)
    say(r["verdict"] == "MISSING" and bad(r) == ["near arm"] and "forearm_n" in r["marks"] and "hand_n" in r["marks"], f"{tname} with the near arm (and its scarf tails) painted out is {r['verdict']} for {', '.join(bad(r)) or 'nothing'}" + ("" if bad(r) else f" ({r['parts'][:2]})"))
    for s in "fn":
        r = read(painted_out(cell, LEGS[s]), sk, grip, tell)
        say(r["verdict"] == "MISSING" and bad(r) == [f"{SIDE[s]} leg"] and f"shin_{s}" in r["marks"], f"{name} with the {SIDE[s]} leg painted out below the knee is {r['verdict']} for {', '.join(bad(r)) or 'nothing'}" + (f" ({r['why']})" if r["verdict"] != "MISSING" else ""))
    import copy
    behind = copy.deepcopy(sk); j = behind["j"]                # the far arm behind the body: the hand at the hips' middle, the elbow half way
    j["hand_f"] = [(j["hip_n"][0] + j["hip_f"][0]) / 2 + 1, j["hip_f"][1] - 6]; j["el_f"] = [(j["sh_f"][0] + j["hand_f"][0]) / 2 + 2, (j["sh_f"][1] + j["hand_f"][1]) / 2]
    r = read(painted_out(cell, FAR_ARM), behind, None, tell)
    say(r["verdict"] == "HIDDEN" and bad(r) == ["far arm"], f"{name} with no far arm in view and the model's far arm behind the body is {r['verdict']} for {', '.join(bad(r)) or 'nothing'}" + ("" if bad(r) else f" ({r['parts'][:2]})"))
    r = judge(np.zeros((80, 80, 4), np.uint8), sk, None, tell); d = judge(np.asarray(G.cell(sh, "down")), sks["down"], None, tell)
    say(r["verdict"] == "NOT-JUDGED" and "empty" in r["why"] and d["verdict"] == "NOT-JUDGED" and "lies down" in d["why"], "an empty cell and a figure lying down are NOT-JUDGED, each with its reason")
    return good
