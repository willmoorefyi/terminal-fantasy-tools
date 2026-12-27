"""The limb audit's reading of one frame (skellimbs.py has the rules in words): the constants, the masks, the pure
rules of an arm and of the legs, and `judge`, which lays a skeleton over one figure and asks for each limb."""
from __future__ import annotations

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import skel as K  # noqa: E402
import skelcheck as V  # noqa: E402

TOL = 2                       # px a bone may lie from the nearest figure px
HAND_R, HAND_MIN = 5.0, 5     # telling hand px within HAND_R of a hand joint
TELL_TOL, TELL_ONE, TELL_ALL = 30.0, 0.07, 0.10   # a hand colour tells a hand when it is rare on the figure
FIST_MIN, FIST_MAX, FIST_BOX, EXPOSED = 9, 70, 12, 0.3
THIN_R, THIN_MIN = 4, 12      # a part the opening by THIN_R px removes, THIN_MIN px or more: a limb clear of the body
ELSE_FAR = 28.0               # a hand or a limb farther than this from the model's hand is not that arm's (a scarf, a cape's corner)
REACH_K = 1.25                # a fist this many arm lengths from the shoulder is still that arm's
COVER, ON_LIMB = 0.7, 0.5
BAND_TAKES = 0.5              # an arm's forearm band takes a free hand blob when it covers this share of it (its own hand's disc: any px);
                              # a touch is not enough: the other arm's hand may be drawn just over this arm's elbow (the druid's CHANT_B fix)
SHOWN = 0.65                  # a class shows its near hand on this share of its keys or more: a key without it is flagged
LEG_ROWS, LEG_WIDE, BOOT, FEET_ONE, LEG_COVER, FOOT_R = 2, 12, 6, 6.0, 0.6, 4.0
HEAD_MIN, TORSO_COVER = 40, 0.7
EXTRA_FAR = 12.0
ALIKE = 0.45                  # a derived frame takes the skeleton of a key this alike (intersection over union)
VERDICTS = ("OK", "MISSING", "HIDDEN", "EXTRA", "NOT-JUDGED")
SIDE = {"n": "near", "f": "far"}
CLASSIC_POSE = {f"{p}_{k}": v for p, ks in (("slash", ("wind", "strike", "follow")), ("heavy", ("raise", "strike", "follow")),
                                           ("thrust", ("draw", "lunge", "recover")), ("punch", ("chamber", "jab", "recover")),
                                           ("flail", ("wind", "whirl", "snap"))) for k, v in zip(ks, K.ATK)}
CLASSIC_POSE.update({f"run_{x}": f"walk_{x}" for x in "abcd"})


# ---------------------------------------------------------------- masks
def opened(m: np.ndarray, r: int) -> np.ndarray:
    """The mask less every part narrower than 2r + 1 px (a square opening)."""
    return C.grow(~C.grow(~m, r), r) & m


def at(m: np.ndarray, p) -> int:
    x, y = int(math.floor(p[0])), int(math.floor(p[1]))
    return int(m[y, x]) if 0 <= y < m.shape[0] and 0 <= x < m.shape[1] else 0


def samples(a, b) -> list[tuple[float, float]]:
    n = max(2, int(math.ceil(math.dist(a, b))) + 1)
    return [(a[0] + (b[0] - a[0]) * i / (n - 1), a[1] + (b[1] - a[1]) * i / (n - 1)) for i in range(n)]


def share(m: np.ndarray, pts, least: int = 1) -> float:
    return sum(1 for p in pts if at(m, p) >= least) / max(1, len(pts))


def disc(shape, p, r: float) -> np.ndarray:
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]]
    return (xx + 0.5 - p[0]) ** 2 + (yy + 0.5 - p[1]) ** 2 <= r * r


def row_runs(row: np.ndarray) -> list[tuple[int, int]]:
    """The runs of figure px of one row as (first, last + 1); a 1 px hole does not split a run."""
    xs = np.nonzero(row)[0]; out: list[list[int]] = []
    for x in xs:
        if out and x - out[-1][1] <= 1:
            out[-1][1] = int(x) + 1
        else:
            out.append([int(x), int(x) + 1])
    return [(a, b) for a, b in out]


def tell_mask(rgba: np.ndarray, cols: list) -> np.ndarray:
    a = rgba[..., :3].astype(np.float32); m = np.zeros(a.shape[:2], bool)
    for col in cols:
        m |= np.sqrt(((a - np.array(col, np.float32)) ** 2).sum(-1)) <= TELL_TOL
    return m & (rgba[..., 3] > 128)


def telling(cells: list[np.ndarray], cols: list) -> list:
    """The hand colours that tell a hand from the rest of the figure: each on TELL_ONE of the class's figure px at
    most, all of them together on TELL_ALL at most (the commonest dropped first). [] when none does: a class whose
    gloves are its armour's colour, or whose skin shows all over."""
    fig = max(1, sum(int((c[..., 3] > 128).sum()) for c in cells))
    got = sorted(((sum(int(tell_mask(c, [col]).sum()) for c in cells) / fig, col) for col in cols))
    keep = [col for sh, col in got if sh <= TELL_ONE]
    for _ in range(len(keep)):
        if sum(int(tell_mask(c, keep).sum()) for c in cells) / fig <= TELL_ALL:
            break
        keep.pop()
    return keep


def blobs(m: np.ndarray, least: int) -> list[dict]:
    lab, n = C.label8(m); out = []
    for i in range(1, n + 1):
        b = lab == i; px = int(b.sum())
        if px >= least:
            ys, xs = np.nonzero(b)
            out.append({"at": (float(xs.mean()) + 0.5, float(ys.mean()) + 0.5), "px": px, "mask": b, "box": (int(xs.max() - xs.min()) + 1, int(ys.max() - ys.min()) + 1)})
    return out


def fists(alpha: np.ndarray, tm: np.ndarray, j: dict) -> list[dict]:
    """The hand-coloured blobs of a cell that can be a hand: not the face (the largest blob above the shoulders near
    the neck), FIST_MIN to FIST_MAX px, FIST_BOX px a side at most. `open`: EXPOSED of the ring round it is background."""
    got = blobs(tm, 3); sh_y = max(j["sh_n"][1], j["sh_f"][1])
    face = [b for b in got if b["at"][1] < sh_y and abs(b["at"][0] - j["neck"][0]) <= 9]
    face = max(face, key=lambda b: b["px"]) if face else None
    out = []
    for b in got:
        if b is face or not FIST_MIN <= b["px"] <= FIST_MAX or max(b["box"]) > FIST_BOX:
            continue
        ring = C.grow(b["mask"], 2) & ~b["mask"]; b["open"] = float((~alpha)[ring].mean()) >= EXPOSED
        out.append(b)
    return out, face


# ---------------------------------------------------------------- the rules (pure)
def arm_rule(side: str, tell: bool, hand_px: int, cover: float, limb: float, hand_fig: bool, fist: bool, thin: bool) -> tuple[str, str]:
    """(verdict, how) of one arm from its measures. INSIDE is the near arm with no hand to see, for `settle`."""
    if tell and hand_px >= HAND_MIN:
        return "OK", "a hand at the joint"
    if tell and fist:
        return "OK", "a hand elsewhere in reach (the pose differs from the model)"
    on = cover >= COVER and hand_fig
    if on and limb >= ON_LIMB:
        return "OK", "the forearm lies on a limb clear of the body" + (" (no hand colour at its end)" if tell else "")
    if thin:
        return "OK", "a limb clear of the body elsewhere in reach (the pose differs from the model)"
    if on:
        if side == "f":
            return "HIDDEN", "the far forearm and hand lie over the body, where no limb stands clear: behind it"
        return ("INSIDE" if tell else "HIDDEN"), "the near forearm and hand lie over the body and no hand shows there"
    return "MISSING", "no figure px under the forearm and the hand, no hand and no limb clear of the body in reach"


def settle(shown: int, keys: int) -> tuple[str, str]:
    """The verdict of a near arm that lies over the body with no hand to see, from how the class draws its keys:
    a class that shows the near hand on most keys has left it out here; one that mostly does not covers it."""
    if keys and shown / keys >= SHOWN:
        return "MISSING", f"the near arm is in front of the body and the class shows its hand on {shown} of {keys} keys"
    return "HIDDEN", f"the class shows the near hand on {shown} of {keys} keys only (a shield, a cape or a sleeve covers it)"


def legs_rule(two_rows: int, wide: int, cover_n: float, cover_f: float, foot_n: bool, foot_f: bool, feet_apart: float) -> dict[str, tuple[str, str]]:
    """{n | f: (verdict, how)} of the two legs from the lower figure's measures."""
    if two_rows >= LEG_ROWS:
        return {s: ("OK", f"two legs side by side on {two_rows} rows below the knee") for s in "nf"}
    ok = {"n": cover_n >= LEG_COVER and foot_n, "f": cover_f >= LEG_COVER and foot_f}
    if wide >= LEG_WIDE and ok["n"] and ok["f"]:
        return {s: ("OK", f"one mass {wide} px wide below the knee holds both shins (a robe, or one leg over the other)") for s in "nf"}
    worse = "f" if (cover_f, foot_f) <= (cover_n, foot_n) else "n"
    out = {s: ("OK", f"one leg below the knee ({wide} px wide)") for s in "nf"}
    if feet_apart <= FEET_ONE or wide >= LEG_WIDE:
        out[worse] = ("HIDDEN", f"one mass {wide} px wide below the knee: the {SIDE[worse]} leg is behind the other or under a robe")
    else:
        out[worse] = ("MISSING", f"one leg {wide} px wide below the knee, the model's feet are {feet_apart:.0f} px apart")
    return out


def frame_verdict(parts: list[tuple[str, str, str]]) -> str:
    got = {v for _, v, _ in parts}
    return next((v for v in ("MISSING", "EXTRA", "HIDDEN") if v in got), "OK")


# ---------------------------------------------------------------- one frame
def lay(alpha: np.ndarray, sk: dict) -> dict | None:
    """The skeleton over the figure, in cell px: {j, head_r, k, arm}; None for an empty cell. The figure's height is
    read without its thin parts (antlers, a feather, a raised blade of hair), its feet from the whole figure."""
    if not alpha.any():
        return None
    body = opened(alpha, 1)
    fr = V.Frame(body if body.any() else alpha, sk, 1.0)
    fr.bot = float(np.nonzero(alpha.any(1))[0].max() + 1)
    return {"j": {n: [float(v) for v in fr.image(p)] for n, p in sk["j"].items()}, "head_r": sk["head_r"] * fr.k, "k": fr.k, "arm": sk["arm"]}


def judge(rgba: np.ndarray, sk: dict, grip: dict | None, cols: list) -> dict:
    """One cell against one skeleton -> {verdict, parts: [(bone, verdict, text)], j, head_r, marks, why}. `cols`: the
    class's telling hand colours ([]: hands are read from the silhouette only)."""
    alpha = rgba[..., 3] > 128
    L = lay(alpha, sk)
    if L is None:
        return {"verdict": "NOT-JUDGED", "why": "an empty cell", "parts": [], "j": None}
    if sk["j"]["head"][1] > 50:
        return {"verdict": "NOT-JUDGED", "why": "the figure lies down: its limbs overlap and the model has no height to fit", "parts": [], "j": L["j"], "head_r": L["head_r"], "marks": []}
    j, k = L["j"], L["k"]; near = C.grow(alpha, TOL); tell = bool(cols)
    tm = tell_mask(rgba, cols) if tell else np.zeros(alpha.shape, bool)
    free, face = fists(alpha, tm, j) if tell else ([], None)
    if face is not None:
        tm = tm & ~face["mask"]
    hip_y = max(j["hip_n"][1], j["hip_f"][1])
    slim = C.grow(alpha & ~opened(alpha, THIN_R), 1)      # the thin parts of the silhouette: limbs clear of the body
    thin = [b for b in blobs(alpha & ~opened(alpha, THIN_R), THIN_MIN) if b["at"][1] <= hip_y + 8]
    sh_y = min(j["sh_n"][1], j["sh_f"][1])
    parts, marks = [], []
    reach = (K.BONES["upper_arm"] + K.BONES["forearm"]) * k * REACH_K
    bend = lambda p: p[1] + 0.5 * p[0]   # noqa: E731
    order = [L["arm"][0], K.other(L["arm"])[0]]; g = grip if grip and not grip.get("drop") and sk.get("group") not in C.NO_FIST else None
    for s, q in ((order[0], g), (order[1], (g or {}).get("off"))):       # the recorded fist: measured from the drawing
        if q and (not at(C.grow(alpha, 4), (q["x"], q["y"])) or (at(near, (q["x"], q["y"])) and (not tell or int((tm & disc(alpha.shape, (q["x"], q["y"]), HAND_R)).sum()) >= 3))):
            j[f"hand_{s}"] = [float(q["x"]), float(q["y"])]
            j[f"el_{s}"] = K.ik(j[f"sh_{s}"], j[f"hand_{s}"], K.BONES["upper_arm"] * k, K.BONES["forearm"] * k, bend)
    got: dict[str, tuple] = {}; meas = {}
    for look in (False, True):                            # first each arm where the model has it, then elsewhere
        for s in order:                                   # the weapon arm first
            if s in got and got[s][0] == "OK":
                continue
            S, E, H = j[f"sh_{s}"], j[f"el_{s}"], j[f"hand_{s}"]
            near_h = disc(alpha.shape, H, HAND_R); hand_px = int((tm & near_h).sum()); fore = samples(E, H)
            band = np.zeros(alpha.shape, bool)
            for p in fore:
                band |= disc(alpha.shape, p, 3.0)
            up = H[1] < sh_y - 4                          # the model raises this hand: a thin part above the head may be it (else: antlers, a plume)
            oh = j[f"hand_{K.other(SIDE[s])[0]}"] if got.get(K.other(SIDE[s])[0], ("",))[0] != "OK" else None      # the other arm, still looking
            mine = lambda b: math.dist(b["at"], H) <= ELSE_FAR and (oh is None or math.dist(b["at"], H) <= math.dist(b["at"], oh))   # noqa: E731
            fist = min((f for f in free if look and math.dist(f["at"], S) <= reach and f["at"][1] <= hip_y + 6 and mine(f)), key=lambda f: math.dist(f["at"], H), default=None)
            limb = min((t for t in thin if look and math.dist(t["at"], S) <= reach and (up or t["at"][1] >= j["head"][1])
                        and mine(t)), key=lambda t: math.dist(t["at"], H), default=None)
            meas[s] = (hand_px, share(near, fore), share(slim, fore))
            v, how = arm_rule(s, tell, hand_px, meas[s][1], meas[s][2], bool(at(near, H)), fist is not None, limb is not None)
            if v == "OK" and how.startswith(("a hand elsewhere", "a limb clear")):
                b = fist if how.startswith("a hand") else limb; d = math.dist(b["at"], H)
                j[f"hand_{s}"] = list(b["at"]); j[f"el_{s}"] = K.ik(S, j[f"hand_{s}"], K.BONES["upper_arm"] * k, K.BONES["forearm"] * k, bend)
                how += f": {d:.0f} px from the model's hand"
                near_h = disc(alpha.shape, b["at"], HAND_R + 2); band = b["mask"]
            if v == "OK":                                 # what this arm is drawn with is no other arm's
                free = [f for f in free if not ((f["mask"] & near_h).any() or int((f["mask"] & band).sum()) >= BAND_TAKES * f["px"])]
                thin = [t for t in thin if not (t["mask"] & (near_h | band)).any()]
            got[s] = (v, how)
    for s in order:
        v, how = got[s]
        if v != "OK":
            S, E = j[f"sh_{s}"], j[f"el_{s}"]
            how += f" ({meas[s][0]} hand px within {HAND_R:.0f} px of the hand, figure px along {meas[s][1]:.0%} of the forearm, {meas[s][2]:.0%} of it on a limb clear of the body)"
            marks += [f"forearm_{s}", f"hand_{s}"] + ([f"upper_arm_{s}"] if v == "MISSING" and share(near, samples(S, E)) < 0.5 else [])
        parts.append((f"{SIDE[s]} arm", v, how))
    kn_y = max(j["knee_n"][1], j["knee_f"][1])
    for f in free:                                        # a hand no arm took
        c = f["at"]; far = min(math.dist(c, j["hand_n"]), math.dist(c, j["hand_f"]))
        if f["open"] and far >= EXTRA_FAR and c[1] < kn_y - 4:
            parts.append(("extra hand", "EXTRA", f"a fist-like blob of {f['px']} hand px at ({c[0]:.0f}, {c[1]:.0f}), {far:.0f} px from the nearer hand joint"))
            marks.append(("blob", c))
    bot = int(np.nonzero(alpha.any(1))[0].max()) + 1
    knee = int(round(min(bot - 6, max(bot - 16 * k, (j["knee_n"][1] + j["knee_f"][1]) / 2))))
    two, wide = 0, 0
    for y in range(knee, bot):
        rs = [r for r in row_runs(alpha[y]) if r[1] - r[0] >= 2]
        two += len(rs) >= 2
        if y < bot - BOOT or y == knee:                   # the shin, above the boot (a boot is as wide as two shins)
            wide = max([wide] + [b - a for a, b in rs])
    near3 = C.grow(alpha, 3); cov, foot = {}, {}
    for s in "nf":
        cov[s] = share(near3, samples(j[f"knee_{s}"], j[f"foot_{s}"])); foot[s] = bool((alpha & disc(alpha.shape, j[f"foot_{s}"], FOOT_R)).any())
    legs = legs_rule(two, wide, cov["n"], cov["f"], foot["n"], foot["f"], math.dist(j["foot_n"], j["foot_f"]))
    for s in order:
        v, how = legs[s]; parts.append((f"{SIDE[s]} leg", v, how))
        if v != "OK":
            marks += [f"shin_{s}", f"foot_{s}"] + ([f"thigh_{s}"] if v == "MISSING" and share(near3, samples(j[f"hip_{s}"], j[f"knee_{s}"])) < 0.5 else [])
    hd = int(alpha[disc(alpha.shape, j["head"], L["head_r"] * 1.5)].sum())
    parts.append(("head", "OK" if hd >= HEAD_MIN else "MISSING", f"{hd} figure px within 1.5 head radii of the head joint"))
    hip = [(j["hip_n"][0] + j["hip_f"][0]) / 2, (j["hip_n"][1] + j["hip_f"][1]) / 2]; sp = share(near, samples(j["neck"], hip))
    parts.append(("torso", "OK" if sp >= TORSO_COVER else "MISSING", f"figure px along {sp:.0%} of the spine"))
    marks += [n for n, v, _ in parts if n in ("head", "torso") and v == "MISSING"]
    return finish({"parts": parts, "j": j, "head_r": L["head_r"], "marks": marks})


def finish(r: dict) -> dict:
    r["verdict"] = frame_verdict(r["parts"]); r["why"] = "; ".join(f"{n}: {t}" for n, v, t in r["parts"] if v != "OK")
    return r
