"""The skeleton pose model: one stick figure per key of a class, in the 80 x 80 native cell, the hero facing LEFT.

Joints: head, neck, sh_n / sh_f (shoulders), el_n / el_f, hand_n / hand_f, hip_n / hip_f, knee_n / knee_f,
foot_n / foot_f. `_n` is the limb NEARER the viewer (the hero's shoulder on the screen right), `_f` the limb FARTHER
from the viewer (the forward shoulder, on the screen left). A class declares once which arm holds the main weapon
(`main_arm: far | near` on the card); `arm_by_sequence: {<sequence>: near}` states another arm for one whole sequence.
The tool refuses a card whose main-weapon arm changes inside a sequence (validate).

Sources (skeleton_poses.yaml holds the stock poses, the bone lengths, the colours and the sequences):
  a non-attack key    its stock pose, fitted to the classic model's cell (feet, middle, height) with the main hand and
                      the rod's angle taken from the model's recorded grip; a key the card rewrites (`pose_overrides`)
                      takes the stock pose and the card's `skeleton_keys: {KEY: {...}}`; an entry that states no
                      `main` hand is still fitted to the model (it adds the other hand or the second rod)
  a move's key        the card: `skeleton: [{...}, ...]` on the move, one entry per key; without it the three stock
                      attack moments stand in and `card.py check` says so
An entry is a stock pose name and what it changes: {pose, lean, drop, air, main: [x, y], other: [x, y], foot_n, foot_f,
knee_n, knee_f, rod: <degrees> | none, rod2, float: [x, y], arm, joints: {name: [x, y]}} (skeleton_poses.yaml's head).
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

DATA = yaml.safe_load((C.HERE / "skeleton_poses.yaml").read_text())
BASE, BONES, POSES, KEY_POSE = DATA["base"], DATA["bones"], DATA["poses"], DATA["key_pose"]
COL = {k: tuple(v) for k, v in DATA["colours"].items()}
FIELDS = {"pose", "lean", "drop", "air", "main", "other", "foot_n", "foot_f", "knee_n", "knee_f", "rod", "rod2", "float", "drop_rod", "arm", "joints"}
ATK = ["atk_wind", "atk_hit", "atk_follow"]
REACH = BONES["upper_arm"] + BONES["forearm"]
FAR_NOTE = 1.3            # a stated hand farther than this x the arm's length from its shoulder is noted


def other(arm: str) -> str:
    return "near" if arm == "far" else "far"


def ik(a, b, l1: float, l2: float, pick) -> list[float]:
    """The middle joint of a two-bone limb from a to b: the bend `pick` prefers; a stretched limb's is its middle."""
    d = math.dist(a, b)
    if d >= l1 + l2 - 1e-6 or d < 1e-6:
        return [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]
    t = (l1 * l1 - l2 * l2 + d * d) / (2 * d); h = math.sqrt(max(0.0, l1 * l1 - t * t))
    ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d
    c = [[a[0] + ux * t + s * -uy * h, a[1] + uy * t + s * ux * h] for s in (1, -1)]
    return max(c, key=pick)


def build(spec: dict, arm: str, key: str = "") -> dict:
    """A skeleton from an entry (the stock pose it names already merged in by `spec_of`)."""
    lean, drop, air = float(spec.get("lean", 0)), float(spec.get("drop", 0)), float(spec.get("air", 0))
    j = {}
    for n in ("head", "neck", "sh_n", "sh_f"):
        j[n] = [BASE[n][0] + lean, BASE[n][1] + drop - air]
    for n in ("hip_n", "hip_f"):
        j[n] = [BASE[n][0] + lean * 0.3, BASE[n][1] + drop - air]
    for n in ("foot_n", "foot_f"):
        p = spec.get(n) or BASE[n]; j[n] = [float(p[0]), float(p[1]) - (0 if spec.get(n) else air)]
    m, o = arm[0], other(arm)[0]
    for n, side in (("main", m), ("other", o)):
        p = spec.get(n) or [j[f"sh_{side}"][0] - 2, j[f"sh_{side}"][1] + 20]
        j[f"hand_{side}"] = [float(p[0]), float(p[1])]
    for n, p in (spec.get("joints") or {}).items():
        j[{"main": f"hand_{m}", "other": f"hand_{o}"}.get(n, n)] = [float(p[0]), float(p[1])]
    for s in "nf":
        j.setdefault(f"el_{s}", ik(j[f"sh_{s}"], j[f"hand_{s}"], BONES["upper_arm"], BONES["forearm"], lambda p: p[1] + 0.5 * p[0]))   # down and back
        k = spec.get(f"knee_{s}")
        j.setdefault(f"knee_{s}", [float(k[0]), float(k[1])] if k else ik(j[f"hip_{s}"], j[f"foot_{s}"], BONES["thigh"], BONES["shin"], lambda p: -p[0]))  # forward
    rod = spec.get("rod", None)
    return {"key": key, "j": j, "head_r": BASE["head_r"], "arm": arm, "rod": None if rod in (None, "none") else float(rod),
            "rod2": None if spec.get("rod2") in (None, "none") else float(spec["rod2"]),
            "float": spec.get("float"), "drop_rod": spec.get("drop_rod"), "src": spec.get("_src", "stock")}


def main_hand(sk: dict) -> list[float]:
    return sk["j"][f"hand_{sk['arm'][0]}"]


def off_hand(sk: dict) -> list[float]:
    return sk["j"][f"hand_{other(sk['arm'])[0]}"]


def shoulder(sk: dict, arm: str | None = None) -> list[float]:
    return sk["j"][f"sh_{(arm or sk['arm'])[0]}"]


def direction(angle: float) -> tuple[float, float]:
    """The unit vector from a rod's butt to its tip: 0 = left, 90 = up (image coordinates)."""
    return -math.cos(math.radians(angle)), -math.sin(math.radians(angle))


def top(sk: dict) -> float:
    return min(sk["j"]["head"][1] - sk["head_r"], min(p[1] for p in sk["j"].values()))


def bottom(sk: dict) -> float:
    return max(p[1] for p in sk["j"].values())


def middle(sk: dict) -> float:
    j = sk["j"]
    return (j["neck"][0] + j["hip_n"][0] + j["hip_f"][0]) / 3


def moved(sk: dict, dx: float, dy: float, k: float = 1.0) -> dict:
    """The skeleton scaled by k about its lowest point's row and its middle, then moved."""
    cx, by = middle(sk), bottom(sk)
    f = lambda p: [cx + (p[0] - cx) * k + dx, by + (p[1] - by) * k + dy]   # noqa: E731
    out = dict(sk); out["j"] = {n: f(p) for n, p in sk["j"].items()}; out["head_r"] = sk["head_r"] * k
    for n in ("float", "drop_rod"):
        if sk.get(n):
            out[n] = f(sk[n])
    return out


# ---------------------------------------------------------------- the card
def sequences(c: dict) -> dict[str, list[str]]:
    """name -> keys: the stock sequences and one per move (its keys); the main-weapon arm is one arm in each."""
    out = {k: list(v) for k, v in DATA["sequences"].items()}
    for m in C.moves(c):
        out[m["id"]] = C.move_keys(m)
    return out


def main_arm(c: dict) -> str:
    return c.get("main_arm") if c.get("main_arm") in ("near", "far") else "far"


def seq_arm(c: dict, seq: str) -> str:
    return (c.get("arm_by_sequence") or {}).get(seq) or main_arm(c)


def key_arm(c: dict, key: str) -> str:
    """The arm that holds the main weapon on a key: its sequence's (a move's own, else the first stock sequence)."""
    m = C.move_of(c, key)
    if m:
        return seq_arm(c, m["id"])
    return next((seq_arm(c, s) for s, ks in DATA["sequences"].items() if key in ks), main_arm(c))


def entry(c: dict, key: str) -> tuple[dict, bool]:
    """The card's entry for a key ({} when it has none), and whether the card states it."""
    m = C.move_of(c, key)
    if m:
        sk = m.get("skeleton"); i = C.key_no(key) - 1
        if isinstance(sk, list) and i < len(sk) and isinstance(sk[i], dict):
            return sk[i], True
        n = len(C.move_keys(m))
        return {"pose": ATK[0 if i == 0 else 2 if i == n - 1 else 1]}, False
    e = (c.get("skeleton_keys") or {}).get(key)
    return (e, True) if isinstance(e, dict) else ({}, False)


def spec_of(c: dict, key: str) -> dict:
    e, stated = entry(c, key)
    name = e.get("pose") or KEY_POSE.get(key) or "ready"
    spec = dict(POSES[name]); spec.update({k: v for k, v in e.items() if k != "pose"})
    spec["_src"] = "card" if stated else "stock"
    return spec


KEEP_KEYS = ("CAST", "CHANT_B", "ITEM")      # the guide shows a stand-in with the rod in a fist; the other arm makes the gesture


def swapped(c: dict, model: str, key: str) -> bool:
    """The classic model moves its weapon to the other hand on this key (CAST, CHANT_B, ITEM) than on READY: the new
    class does not (the hand audit, 2026-12-21). The guide then shows the model's READY figure as a stand-in (the rod in
    READY's fist), the prompt changes only the other arm, and the skeleton is the stock pose fitted to READY's grip."""
    if key not in KEEP_KEYS or key in (c.get("pose_overrides") or {}) or c.get("base_group") in C.NO_FIST or C.rodless(c):      # (no rest rod: no hand to keep)
        return False
    try:
        m, _ = C.atlas(model)
    except OSError:
        return False

    def left(k):
        g = m["grips"].get(k.lower(), {})
        if not g.get("rod") or g.get("two_hand"):
            return None
        xs = np.nonzero(np.asarray(C.cell(model, k))[..., 3] > 128)[1]
        return bool(g["at"][0] < xs.mean()) if xs.size else None
    a, b = left("READY"), left(key)
    return a is not None and b is not None and a != b


STAND = ("ready", "ready_gauge", "victory", "victory_b", "cast", "chant_b", "item")      # the stock poses that stand upright
LOW = 0.92               # a guide cell under this share of the model's READY height crouches


def stands_low(c: dict, key: str, src: str) -> str | None:
    """A note when the card poses a move's key upright (its `skeleton` entry builds on a standing stock pose and sinks
    it by no more than READY does) and the guide's cell `src` crouches: image 2 would then show a smaller figure than
    sheet A's standing ones, and the render follows it (the dark fighter's first sheet C). None when they agree."""
    e, stated = entry(c, key)
    if not (C.is_move_key(key) and stated and e.get("pose") in STAND):
        return None
    if float(spec_of(c, key).get("drop", 0)) > POSES["ready"].get("drop", 0) or float(spec_of(c, key).get("air", 0)):
        return None
    try:
        hts = C.atlas(c["model"])[0]["native_heights"]
    except OSError:
        return None
    h, std = hts.get(src.lower()), hts["ready"]
    if h is None or h >= LOW * std:
        return None
    up = sorted((k for k in hts if k in STAND and hts[k] >= LOW * std), key=lambda k: -hts[k])
    return (f"{key}: the card poses it upright (skeleton pose {e['pose']}), but the guide's cell {src} of {c['model']} crouches: {h} px against "
            f"READY's {std}. The render would be drawn smaller than sheet A's standing figures: name an upright cell for this key in the move's "
            f"`guide_keys` (e.g. {', '.join(k.upper() for k in up[:3])})")


def model_of(card: dict, cls: str, key: str) -> tuple[str, str] | None:
    """(model, its cell) whose recorded grip and figure a non-attack key is fitted to; None for a pose of the card's own."""
    c = card["classes"][cls]
    if C.is_move_key(key) or key in (c.get("pose_overrides") or {}) or "main" in ((c.get("skeleton_keys") or {}).get(key) or {}):
        return None
    bc = card["classes"][card["pair"]]
    own = c["role"] != "promoted" or key in (c.get("own_pose") or [])
    model = (c if own else bc)["model"]
    return (model, "READY" if swapped(c, model, key) else key)      # a swapped key: READY's figure and grip stand in (guide.cellfig)


def fitted(sk: dict, model: str, src: str, group: str | None) -> dict:
    """The stock skeleton on the model's cell: its feet and middle, its height, the grip's fist and angle."""
    m, _ = C.atlas(model); a = np.asarray(C.cell(model, src))[..., 3] > 128
    ys, xs = np.nonzero(a)
    if not xs.size:
        return sk
    lying = sk["j"]["head"][1] > 50
    k = 1.0 if lying else float(np.clip((ys.max() + 1 - ys.min()) / max(1.0, bottom(sk) - top(sk)), 0.8, 1.15))
    out = moved(sk, float(np.median(xs)) - middle(sk) if not lying else 0.0, ys.max() + 1 - bottom(sk), k)
    g = m["grips"].get(src.lower(), {})
    if "drop" in g:
        out["drop_rod"] = list(g["drop"]["at"]); out["rod"] = None
    elif g.get("rod") and group and group not in C.NO_FIST:
        s = out["arm"][0]; out["j"][f"hand_{s}"] = [float(g["at"][0]), float(g["at"][1])]
        out["j"][f"el_{s}"] = ik(out["j"][f"sh_{s}"], out["j"][f"hand_{s}"], BONES["upper_arm"] * k, BONES["forearm"] * k, lambda p: p[1] + 0.5 * p[0])
        out["rod"] = 90.0 if group == "bow" else float(g["angle"])
    out["src"] = f"model:{model}"
    return out


def pose(card: dict, cls: str, key: str, fit: bool = True) -> dict:
    """The skeleton of one key of a class, with what its rods are (`group`, `group2`: hold groups or None)."""
    c = card["classes"][cls]; spec = spec_of(c, key); arm = spec.get("arm") or key_arm(c, key)
    sk = build(spec, arm, key); group = C.key_rod(c, key)
    mo = model_of(card, cls, key)
    if fit and mo:
        try:
            sk = fitted(sk, mo[0], mo[1], group)
        except (OSError, KeyError, ValueError) as e:      # no approved model sheet in this checkout: the stock pose stands
            print(f"  NOTE {key}: not fitted to {mo[0]}'s cell ({type(e).__name__}: {e})")
    sk["group"], sk["group2"] = group, C.key_rod2(c, key)
    if group == "bow" and sk["src"] == "stock" and sk["rod"] is not None:
        sk["rod"] = 90.0                                  # a bow stave stands upright in the bow hand
    if not group:
        sk["rod"] = None
    elif group == "mount":                                # it lies along the weapon forearm, from near the elbow to past the knuckles
        s = sk["arm"][0]; el, hd = sk["j"][f"el_{s}"], sk["j"][f"hand_{s}"]; d = max(1e-6, math.dist(el, hd))
        u = [(hd[0] - el[0]) / d, (hd[1] - el[1]) / d]; L = C.GROUP_FALLBACK["mount"][0]
        sk["float"] = [hd[0] - u[0] * (L / 2 - 4), hd[1] - u[1] * (L / 2 - 4) - 1.5]
        sk["rod"] = None if entry(c, key)[0].get("rod") == "none" else math.degrees(math.atan2(-u[1], -u[0])) % 360
    elif group in C.NO_FIST:                              # no hand holds it: it hovers ahead of the chest unless stated
        j = sk["j"]; sk["float"] = sk.get("float") or [j["sh_f"][0] - 14, j["sh_f"][1] + 8]
        e = entry(c, key)[0]                              # upright unless the card states its angle (rod: none = gone)
        sk["rod"] = (None if e["rod"] in (None, "none") else float(e["rod"])) if "rod" in e else 90.0
    sk["rod2_stated"] = sk["rod2"] is not None
    if sk["group2"] and sk["rod2"] is None:
        sk["rod2"] = sk["rod"] if sk["rod"] is not None else 135.0             # not stated: carried the same way (drawn, not judged)
    if not sk["group2"]:
        sk["rod2"] = None
    return sk


def rod_line(sk: dict, dims: dict, second: bool = False) -> tuple[list[float], list[float]] | None:
    """(butt, tip) of a skeleton's rod in native px, or None."""
    g = sk.get("group2") if second else sk.get("group"); ang = sk["rod2"] if second else sk["rod"]
    if not g or g not in dims:
        return None
    L, frac = dims[g]
    if not second and sk.get("drop_rod") and ang is None:
        at, ang, frac = sk["drop_rod"], 0.0, 0.5
    elif ang is None:
        return None
    elif not second and g in C.NO_FIST:
        at, frac = sk["float"], 0.5
    else:
        at = off_hand(sk) if second else main_hand(sk); frac = 0.5 if g == "bow" else frac
    u = direction(ang)
    return [at[0] - u[0] * frac * L, at[1] - u[1] * frac * L], [at[0] + u[0] * (1 - frac) * L, at[1] + u[1] * (1 - frac) * L]


def validate(card: dict, cls: str) -> tuple[list[str], list[str]]:
    """(errors, notes) of a class's skeletons: the fields, the entries per move, one arm per sequence, the reach."""
    c = card["classes"][cls]; err, note = [], []
    if c.get("main_arm") not in ("near", "far"):
        note.append(f"{cls}: no main_arm (near | far): far is taken, the classic models' weapon arm")
    seqs = sequences(c)
    for s, a in (c.get("arm_by_sequence") or {}).items():
        if s not in seqs or a not in ("near", "far"):
            err.append(f"{cls}.arm_by_sequence.{s}: {a}: a sequence of {', '.join(seqs)} and near | far")
    for m in C.moves(c):
        sk = m.get("skeleton")
        if sk is None:
            note.append(f"{cls}.moves.{m['id']}: no skeleton: the three stock attack moments stand in (state `skeleton: [...]`, one entry per key)")
        elif not isinstance(sk, list) or len(sk) != len(C.move_keys(m)) or not all(isinstance(x, dict) for x in sk):
            err.append(f"{cls}.moves.{m['id']}.skeleton: a list of {len(C.move_keys(m))} entries, one per key")
    ents = {k: entry(c, k)[0] for ks in seqs.values() for k in ks} | {k: entry(c, k)[0] for k in C.A_KEYS}
    for k, e in ents.items():
        bad = set(e) - FIELDS
        if bad or (e.get("pose") and e["pose"] not in POSES):
            err.append(f"{cls} {k} skeleton: {'unknown field ' + ', '.join(sorted(bad)) if bad else 'unknown stock pose ' + str(e.get('pose'))}")
        if e.get("arm") not in (None, "near", "far"):
            err.append(f"{cls} {k} skeleton.arm: near | far")
    for s, ks in seqs.items():
        arms = {k: ents[k].get("arm") or key_arm(c, k) for k in ks}
        if len(set(arms.values())) > 1:
            err.append(f"{cls}: the main-weapon arm changes inside the sequence {s} ({', '.join(f'{k} {a}' for k, a in arms.items())}): "
                       "a weapon never trades hands within a sequence; a whole sequence on the other arm is stated as arm_by_sequence")
        want = seq_arm(c, s)
        if set(arms.values()) == {other(want)}:
            err.append(f"{cls}: the sequence {s} holds the main weapon in the {other(want)} arm on every key but the card gives it the {want} arm: say arm_by_sequence: {{{s}: {other(want)}}}")
    if err:
        return err, note
    for k in ents:
        sk = pose(card, cls, k, fit=False)
        if sk["src"] != "card" or not sk.get("group") or sk["group"] in C.NO_FIST or sk["rod"] is None:
            continue
        d = math.dist(main_hand(sk), shoulder(sk))
        if d > FAR_NOTE * REACH:
            note.append(f"{cls} {k}: the main hand is {d:.0f} px from its {sk['arm']} shoulder, an arm is {REACH}: move the hand or lean the body")
        if math.dist(main_hand(sk), off_hand(sk)) < 5 and sk["group"] not in C.TWO_HANDS:
            note.append(f"{cls} {k}: the two hands are at one place: the verifier cannot tell the arms apart there")
    return err, note
