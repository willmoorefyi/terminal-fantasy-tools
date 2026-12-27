"""The pose-model checks of checks.py (`skeleton`, `skeleton-atlas`, `skeleton-selftest`): a figure's rod against its
key's skeleton (skel.py). Per figure, each PASS / FAIL with its numbers, in native px of the 80 x 80 cell:

  place      the fist on the rod within PLACE of the skeleton's main hand (a hovering rod: its middle within PLACE of
             the skeleton's hover point by the looser PLACE_HOVER), the figure laid over the skeleton by its feet, its middle and its height
  arm        the fist nearer the skeleton's main hand than its other hand (told only where the two hands are HANDS_APART
             or more apart), and within REACH_K arm lengths of the declared arm's shoulder
  direction  the rod's butt-to-tip direction within TURN degrees of the skeleton's (an upside-down or reversed weapon)
  fist       (a bare copy, or an atlas cell) hand-coloured px within FIST_R of the fist point: the weapon is IN a hand,
             not beside one; not asked of a hovering rod. The hand colours are the card's gloves, else its skin hexes
             (`hand_hexes: [...]` on the class overrides them); a class with none of these (white hands: the
             android before its `hand_hexes`) gets a NOTE and no fist line, never a FAIL. The fist point is the gap
             the fist leaves in the rod; else, on a rod shorter than stated (its butt ends inside the fist), the
             stated grip-to-tip length back from the tip, at most 2 px past the butt in view; else the stated share
             On a rod drawing with no bare copy given the drawing's own px are asked, within FIST_R_DRAW of the fist
             point and 2 px either way along the rod (coarse: a FAIL asks for a look at the hand): a rod left in the air or leaning on the body with no fist on it fails here
  body       (a render) the torso's middle within BODY and the feet within FEET of the skeleton's at the guide's place, the head within HEAD;
             on a key the card poses in words (`pose_overrides`: the guide shows no figure of that pose, and a wounded
             KNEEL sags forward of the stock kneel) the middle within BODY_OWN
  sequence   within the walk, the victory pair and each move's own keys the fist is on the same arm's side in every
             figure (ACCEPTANCE.md D1). A separate pose may hold the weapon in the other hand than READY (N1): a render's
             place and arm lines are then read against the pose model's other hand and say so; nothing fails on it
  two hands  a figure whose rod is in BOTH hands (a heavy rod; a long gun on its firing keys: `two_hands`) has two
             fists on the rod and the check reads one of them: which arm it is on is not asked (the arm line asks the
             reach only and says so), and a sequence of such figures prints a NOTE in place of its line

The skeletons are the pack's sticks_<name>.json, the figures the render was drawn from. A key whose skeleton the CARD
states now (`skeleton_keys`, a move's `skeleton`) and states otherwise than that file is judged against the card's and
a NOTE says so: a wounded KNEEL whose `skeleton_keys` were written after the sheet was drawn is not failed against
the stock upright kneel.

What it cannot tell (RA-I-313; the limb trace by eye stays the judge, a PASS here is never an acceptance): the hands
are points, not limbs. An arm crossed over the body from the other arm at the same place passes (an arm swap inside a
move whose two hands are near each other); a third hand passes (the rod is in a hand: the count of hands is not
read); a rod that lies against a hand-coloured part without a fist round it passes the fist line; and a figure near
a limit can pass on one drawing and fail on the next attempt of the same pose. `card.py check` notes the keys whose two
hands are at one place. skelaudit.py runs the same checks on the
game's built atlas.
"""
from __future__ import annotations

import math
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import skel as K  # noqa: E402

PLACE_HOVER = 32.0     # a hovering rod is only asked to be in its area: no hand places it
POSE_KEYS = ("CAST", "CHANT", "CHANT_B", "ITEM", "VICTORY", "VICTORY_B")      # separate poses: the weapon hand may differ from READY's (ACCEPTANCE.md N1)
FIST_R_DRAW = 6.0      # the fist's reach on a rod drawing (no bare copy given)
BODY_OWN = 20.0        # the torso's middle on a key the card poses in words (measured 15 to 17 on the accepted arquebusier and ronin KNEEL, legionnaire DEFEND and OFFHAND)
# place, fist, feet and head were 16, 4, 14 and 28, set before any render was measured; raised on the user's ruling of
# 2026-12-25 (bead tf-pt5r) to about 3 px past the largest value on an accepted figure of the arquebusier, the ronin
# and the legionnaire (place 16.4 to 18, the bare copy's nearest hand px 5 to 6, feet 15, head 29 to 31).
PLACE, TURN, FIST_R, BODY, FEET, HEAD, HANDS_APART, REACH_K, HAND_TOL = 20.0, 60.0, 6.0, 14.0, 17.0, 34.0, 8.0, 1.75, 48.0


def hand_colours(c: dict) -> list[tuple[int, int, int]]:
    """The colours a fist is drawn in: `hand_hexes`, else the outfit's gloves, else its skin hexes."""
    if c.get("hand_hexes"):
        return [C.hex_rgb(h) for h in c["hand_hexes"]]
    skin, glove = [], []
    for ln in c.get("outfit") or []:
        for word, out in (("skin", skin), ("glove", glove), ("gauntlet", glove)):
            for m in re.finditer(word, str(ln), re.I):
                out += re.findall(r"#[0-9A-Fa-f]{6}", re.split(r"[.;)]", str(ln)[m.end():])[0])
    got = glove or skin or [p["hex"] for p in c.get("palette") or [] if "skin" in str(p.get("hue", ""))]
    return [C.hex_rgb(h) for h in dict.fromkeys(got)]


def hand_mask(rgb: np.ndarray, cols: list) -> np.ndarray:
    a = rgb[..., :3].astype(np.float32); m = np.zeros(a.shape[:2], bool)
    for col in cols:
        m |= np.sqrt(((a - np.array(col, np.float32)) ** 2).sum(-1)) <= HAND_TOL
    return m


def angle_of(butt, tip) -> float:
    """The grip angle of a rod from butt to tip: 0 = the tip points left, 90 = up."""
    return math.degrees(math.atan2(-(tip[1] - butt[1]), -(tip[0] - butt[0]))) % 360


def turn(a: float, b: float) -> float:
    return abs((a - b + 180) % 360 - 180)


class Frame:
    """A figure's body px laid over a skeleton: the feet, the torso's middle and the height give the map between
    image px and the skeleton's native px (ks: image px per native px)."""
    def __init__(self, body: np.ndarray, sk: dict, ks: float):
        ys, xs = np.nonzero(body); self.sk, self.ks, self.ok = sk, ks, bool(xs.size)
        if not self.ok:
            return
        self.top, self.bot = float(ys.min()), float(ys.max() + 1); h = self.bot - self.top
        band = (ys >= self.top + 0.35 * h) & (ys <= self.top + 0.65 * h)
        self.cx = float(np.median(xs[band] if band.any() else xs))
        lying = sk["j"]["head"][1] > 50 or sk["j"]["foot_n"][1] < K.bottom(sk) - 6      # down, or in the air: no height fit
        self.k = 1.0 if lying else float(np.clip((h / ks) / max(1.0, K.bottom(sk) - K.top(sk)), 0.8, 1.25))
        if lying:
            self.cx = float(np.median(xs)); self.mid = float(np.median([p[0] for p in sk["j"].values()]))
        else:
            self.mid = K.middle(sk)
        head = ys <= self.top + 0.18 * h
        self.head = (float(xs[head].mean()), float(ys[head].mean()))

    def native(self, p) -> list[float]:
        return [(p[0] - self.cx) / self.ks / self.k + self.mid, (p[1] - self.bot) / self.ks / self.k + K.bottom(self.sk)]

    def image(self, p) -> list[float]:
        return [(p[0] - self.mid) * self.k * self.ks + self.cx, (p[1] - K.bottom(self.sk)) * self.k * self.ks + self.bot]


ON_ROD = 2.0           # the card's other hand this near the rod's line, HANDS_APART or more from the rod fist toward the tip: it holds the rod too


def two_hands(c: dict, key: str, group: str | None, sk: dict | None = None) -> bool:
    """The rod of this key is held in both hands: a heavy rod, a long gun on a firing key (copies.py's rule); or the
    card's own skeleton of a separate pose (`sk`, src card) puts its other hand ON the rod's line, between the rod fist
    and the tip (the arquebusier's READY: the long rod across the body, 'the free hand rests under the rod'). The second
    rule never holds for a key of a sequence that is asked one arm (the walk, the victory pair, a move's keys): the
    hand change inside a sequence (ACCEPTANCE.md D1) is always asked."""
    from words import firing
    if group in C.TWO_HANDS and (group != "longgun" or firing(c, key)):
        return True
    if not sk or sk.get("src") != "card" or sk.get("rod") is None or sk.get("group2") or group in C.NO_FIST or one_arm_key(c, key):
        return False
    m, o = K.main_hand(sk), K.off_hand(sk); u = K.direction(sk["rod"]); v = (o[0] - m[0], o[1] - m[1])
    along, perp = v[0] * u[0] + v[1] * u[1], abs(v[0] * u[1] - v[1] * u[0])
    L, frac = C.rod_dims().get(group, (0.0, 0.0))
    return perp <= ON_ROD and HANDS_APART <= along <= (1 - frac) * L


def one_arm_key(c: dict, key: str) -> bool:
    """The key is in a sequence that is asked one arm: a move's own keys, the walk, the victory pair."""
    stock = K.DATA["sequences"]; asked = K.DATA.get("one_arm") or []
    return any(key in ks and (s not in stock or s in asked) for s, ks in K.sequences(c).items())


def px(v: float, lim: float) -> str:
    """A measured distance as printed beside its limit: whole px, with a decimal where the whole number would read on
    the other side of the limit than the value is (16.4 against 16 printed '16 px ... limit 16' on a FAIL)."""
    return f"{v:.0f}" if (round(v) <= lim) == (v <= lim) and round(v) != lim or v == lim else f"{v:.1f}"


def judge(sk: dict, fr: Frame, fist, ang: float | None, second: bool = False, hands: np.ndarray | None = None, dropped: bool = False, fist_r: float = FIST_R, along: list | None = None, either: bool = False, pose_key: bool = False, both: bool = False) -> list[tuple[str, bool, str]]:
    """The checks of one rod: `fist` in image px (the fist point; a hovering rod's middle), `ang` its grip angle.
    `both`: both hands are on this rod, so which arm the found fist is on is not asked.
    -> [(check, ok, text)]; the last entry is ("side", near | far | None, "") for the sequence check."""
    out = []; f = fr.native(fist); g = sk.get("group2") if second else sk.get("group")
    hover = not second and g in C.NO_FIST
    arm = K.other(sk["arm"]) if second else sk["arm"]
    want = sk["float"] if hover else K.off_hand(sk) if second else K.main_hand(sk)
    alt = K.main_hand(sk) if second else K.off_hand(sk)
    if dropped:                                           # a rod on the ground: no hand, no arm
        return [("side", None, "")]
    flip = ""
    if either and not hover and not second and not sk.get("group2") and math.dist(want, alt) >= HANDS_APART and math.dist(f, alt) < math.dist(f, want):
        want, alt, arm = alt, want, K.other(arm)          # the rod is in the other hand than the pose model's: not a defect by itself
        flip = " (the other hand than the pose model's: not a defect between separate poses, ACCEPTANCE.md N1; one arm inside a sequence is asked by the sequence line)"
    d = math.dist(f, want); lim_p = PLACE_HOVER if hover else PLACE
    if either and pose_key and not hover and not second and not flip and d > lim_p and (f[0] - K.middle(sk)) * (want[0] - K.middle(sk)) < 0:
        lim_p = float("inf")                              # a separate pose with the rod on the body's other side: the other hand holds it
        flip = " (the rod is on the other side of the body than the pose model's: the other hand holds it in this separate pose, which is not a defect, ACCEPTANCE.md N1)"
    out.append(("place", d <= lim_p, f"{'the rod is' if hover else 'the fist is'} {px(d, lim_p)} px from the pose model's {'hover point' if hover else arm + ' hand'} at {want[0]:.0f},{want[1]:.0f} (found {f[0]:.0f},{f[1]:.0f}; limit {PLACE_HOVER if hover else PLACE:.0f})" + flip))
    side = None
    if not hover:
        d2 = math.dist(f, alt); apart = math.dist(want, alt); sh = math.dist(f, K.shoulder(sk, arm)); lim = max(REACH_K * K.REACH, math.dist(want, K.shoulder(sk, arm)) + 8)   # (a model hand may be farther)
        if both and not second:
            out.append(("arm", sh <= lim, f"both hands hold this rod (the arm is not asked: the fist read may be either hand's); {sh:.0f} px from the {arm} shoulder (limit {lim:.0f})"))
        elif apart >= HANDS_APART:
            side = arm if d <= d2 else K.other(arm)
            out.append(("arm", (d <= d2 and sh <= lim) or lim_p == float("inf"), f"the fist is {d:.0f} px from the {arm} hand and {d2:.0f} from the {K.other(arm)} hand; {sh:.0f} px from the {arm} shoulder (limit {lim:.0f})"
                        + ("" if d <= d2 else f": it sits where the pose model has the {K.other(arm).upper()} hand")))
        else:
            out.append(("arm", sh <= lim, f"the two hands are {apart:.0f} px apart in the pose model (the arm cannot be told); {sh:.0f} px from the {arm} shoulder (limit {lim:.0f})"))
        if hands is not None:
            r = max(1, int(round(fist_r * fr.ks)))
            n = max(int(hands[max(0, int(round(y)) - r):int(round(y)) + r + 1, max(0, int(round(x)) - r):int(round(x)) + r + 1].sum()) for x, y in (along or [fist]))
            where = "of the fist's place on the rod" if along else "of the fist point"
            out.append(("fist", n > 0, f"{n} hand-coloured px within {fist_r:.0f} px {where}" + ("" if n else ": the rod is not in a hand there")))
    want_a = sk["rod2"] if second else sk["rod"]
    if ang is not None and want_a is not None and (not second or sk.get("rod2_stated", True)):
        t = turn(ang, want_a)
        out.append(("direction", t <= TURN, f"the rod points {ang:.0f} deg, the pose model {want_a:.0f} ({t:.0f} off, limit {TURN:.0f})" + ("" if t <= TURN else ": reversed or upside-down" if t > 120 else "")))
    out.append(("side", side, ""))
    return out


def sequence_check(c: dict, sides: dict[str, str | None], both: set[str] | frozenset = frozenset()) -> list[tuple[str, bool, str]]:
    """(sequence, ok, text) for every sequence with two or more told figures: one arm's side throughout. `both`: the
    keys whose rod is in both hands; a sequence that holds one is not asked (ok is None: a NOTE)."""
    out = []
    stock = K.DATA["sequences"]; asked = K.DATA.get("one_arm") or []
    for s, ks in K.sequences(c).items():
        if s in stock and s not in asked:                 # separate poses: the hand may differ (ACCEPTANCE.md N1)
            continue
        got = {k: sides[k] for k in ks if sides.get(k)}
        two = [k for k in ks if k in both]
        if two:
            out.append((s, None, f"both hands hold the rod in {', '.join(two)}: one arm through the sequence is not asked here (two fists are on the rod; look at the limb trace)"))
        elif len(got) >= 2:
            ok = len(set(got.values())) == 1
            out.append((s, ok, "the rod is on the " + next(iter(got.values())) + " arm's side in " + ", ".join(got) if ok
                        else "the rod changes arms: " + ", ".join(f"{k} {v}" for k, v in got.items())))
    return out


def rod_of(s, r: dict, group: str, dims: dict) -> tuple[list[float], float, list[float]]:
    """(the fist point, the grip angle, the rod's middle) of a measured rod line of checks.rod_lines, in image px."""
    lo, hi = float(r["t"].min()), float(r["t"].max()); ct = r["cyan_t"]
    tip, butt = (hi, lo) if (not ct.size or ct.mean() > (lo + hi) / 2) else (lo, hi)
    gaps = r["marks"][2:]; frac = 0.5 if group == "bow" else dims[group][1]
    sgn = 1.0 if tip > butt else -1.0; full = dims[group][0] * s.ks
    if gaps and group not in C.NO_FIST:
        t = min(gaps, key=lambda g: abs(g - butt))        # the fist covers the rod: the gap nearest the butt
    elif group not in C.NO_STUB and abs(tip - butt) < full:
        # a rod shorter than stated: its butt ends inside the fist, so the fist is placed from the TIP (the end in
        # view), the stated grip-to-tip length back along the rod; never more than 2 px past the butt in view. (The
        # point was 2 px past the butt under 90 % of the stated length and `frac` of the rod in view above it: a
        # rod of 91 to 95 % had its fist put 5 px up the blade, 6.2 px from the hand that hid its butt: tf-w24f)
        t = butt + sgn * max(abs(tip - butt) - (1 - frac) * full, -2.0 * s.ks)
    else:
        t = butt + (tip - butt) * frac
    P = lambda v: [float(r["c"][0] + v * r["d"][0]), float(r["c"][1] + v * r["d"][1])]   # noqa: E731
    return P(t), angle_of(P(butt), P(tip)), P((lo + hi) / 2)


def differs(now: dict, was: dict) -> bool:
    far = max(math.dist(K.main_hand(now), K.main_hand(was)), math.dist(K.off_hand(now), K.off_hand(was)))
    return now["arm"] != was["arm"] or far > 1.0 or (now["rod"] is None) != (was["rod"] is None) or (now["rod"] is not None and turn(now["rod"], was["rod"]) > 1.0)


def as_drawn(card: dict, cls: str, keys: list[str], side: str) -> tuple[dict, list[str]] | None:
    """The skeletons a sheet was drawn against: the sticks json written with its guide (`side`), except a key the card
    states now, and otherwise than the file (the card's is then used, with a note). None when there is no such file.
    The file matters where the tool has changed how it poses a key since: CAST, CHANT_B and ITEM of a class whose model
    moves its weapon to the other hand (skel.swapped) were drawn from the model's own cell at first, then with the rod
    placed in words (the stock pose), and are a READY stand-in now; a render is judged against the one it was drawn from."""
    import json
    if not os.path.exists(side):
        return None
    c = card["classes"][cls]; sks = json.loads(open(side).read())["skeletons"]; notes = []
    for k in keys:
        if K.entry(c, k)[1] and k in sks:
            now = K.pose(card, cls, k)
            if differs(now, sks[k]):
                notes.append(f"NOTE {k}: the card states this key's skeleton otherwise than {os.path.basename(side)} (written when the sheet was drawn): the card's is used")
                sks[k] = now
    return sks, notes


def skeletons(layp: str, lay: dict) -> tuple[dict, dict, dict]:
    """(the card, the class dict, the skeletons per key): the sticks json beside the layout, else from the card."""
    card, _ = C.load_card(lay["class"]); c = card["classes"][lay["class"]]
    side = os.path.join(os.path.dirname(layp), os.path.basename(layp).replace("layout_", "sticks_"))
    got = as_drawn(card, lay["class"], lay["keys"], side) if side != layp else None
    if got:
        print("\n".join(got[1]), end="\n" if got[1] else "")
        return card, c, got[0]
    print("no sticks json beside the layout: the skeletons are built from the card as it is now")
    return card, c, {k: K.pose(card, lay["class"], k) for k in lay["keys"]}


def render(path: str, layp: str, bare: str | None) -> bool:
    import json
    import checks as X
    lay = json.loads(open(layp).read()); raw = C.rgb_of(path); b = X.bare_rgb(bare, raw) if bare else None; X.note_replaced(lay)
    s = X.Sheet(None, lay, raw, b); X.tol_note(s, bool(bare)); card, c, sks = skeletons(layp, lay); dims = C.rod_dims()
    hands = None
    cols = hand_colours(c)
    if not cols:                                          # nothing to look for: not a fault of the render
        print(f"NOTE no hand colour on the card of {lay['class']} (no glove or skin hex in its outfit, no palette row of the hue 'skin'): "
              "the fist line is not asked. Give the class `hand_hexes: ['#RRGGBB', ...]`, the colours its hands are drawn in")
    elif bare:
        hands = hand_mask(b, cols)
        print(f"hand colours {['#%02X%02X%02X' % h for h in cols]}: {int(hands.sum())} px in the bare copy")
    fist_r = FIST_R; drawn = False
    if hands is None and cols:                            # no bare copy: the drawing's own fists (drawn over the rod)
        hands = hand_mask(s.rgb, cols) & s.figmask; fist_r = FIST_R_DRAW; drawn = True
    lines = X.rod_lines(s); lines2 = X.rod_lines(s, True) if s.pair2 else {}
    good = True; sides = {}; both = set(); kx, ky = s.rgb.shape[1] / lay["canvas"][0], s.rgb.shape[0] / lay["canvas"][1]
    for k in lay["keys"]:
        sk = sks[k]; f = s.of(k)
        if len(f) != 1:
            good &= X.say(False, k, f"{len(f)} figures in its box"); continue
        fr = Frame(s.figmask & X.box_mask(s, k), sk, s.ks)
        x0, y0 = lay["newclass"]["slots"][k]                      # the guide's place of the skeleton's cell
        G = lambda p: ((x0 + C.OX + p[0] * lay["scale"]) * kx, (y0 + C.OY + p[1] * lay["scale"]) * ky)   # noqa: E731
        hd = G(sk["j"]["head"]); dh = math.dist(hd, fr.head) / s.ks
        df = abs(G((0, K.bottom(sk)))[1] - fr.bot) / s.ks; dm = abs(G((K.middle(sk), 0))[0] - fr.cx) / s.ks
        own = k in (c.get("pose_overrides") or {}); lm = BODY_OWN if own else BODY
        good &= X.say(df <= FEET and dm <= lm and dh <= HEAD, k, f"body: feet {px(df, FEET)} px (limit {FEET:.0f}), middle {px(dm, lm)} px from the pose model's (limit {lm:.0f}{': the card poses this key in words' if own else ''}); head {px(dh, HEAD)} px (limit {HEAD:.0f}: hair, hoods and raised arms move it)")
        for second, r in ((False, lines.get(k)), (True, lines2.get(k))):
            g = sk.get("group2") if second else sk.get("group"); name = "second rod " if second else ""
            has = sk["rod2"] is not None if second else (sk["rod"] is not None or bool(sk.get("drop_rod")))
            if r is None or not g:
                if has and g and not second:
                    good &= X.say(False, k, "no rod found (the pose model gives this figure one)")
                continue
            fist, ang, mid = rod_of(s, r, g, dims)
            d = r["d"]; w = 2.0 * s.ks                           # a drawing's own fist: the fist point is not exact: a little way along the rod too
            along = [[fist[0] + v * d[0], fist[1] + v * d[1]] for v in (-w, -w / 2, 0.0, w / 2, w)] if drawn else None
            res = judge(sk, fr, mid if g in C.NO_FIST and not second else fist, ang, second, hands, dropped=bool(sk.get("drop_rod")) and sk["rod"] is None and not second, fist_r=fist_r, along=along, either=True, pose_key=k in POSE_KEYS, both=two_hands(c, k, g, sk))
            if not second and two_hands(c, k, g, sk):
                both.add(k)
            for name2, ok, text in res[:-1]:
                good &= X.say(ok, k, f"{name}{name2}: {text}")
            if not second:
                sides[k] = res[-1][1]
    for sq, ok, text in sequence_check(c, sides, both):
        if ok is None:
            print(f"NOTE sequence {sq}: {text}")
        else:
            good &= X.say(ok, f"sequence {sq}", text)
    return good
