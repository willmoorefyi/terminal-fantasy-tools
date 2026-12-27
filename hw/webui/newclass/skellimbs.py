"""The limb audit (checks.py skeleton-limbs | skeleton-limbs-selftest): is every arm, hand, leg and foot of a hero drawn?

skeleton-limbs <class> ... | all [--game <checkout>] [--md] [--out <dir>]
    For every frame of a class's `<class>@hw` sheet in the game's built battle atlas (the keys of the approved sheet
    assets-src/gen/approved/<class>/hw/battle.json, and the bridges and derived frames the atlas adds), the frame's
    skeleton (skel.py) is laid over the figure by its feet, its middle and its height (skelcheck.Frame, as
    `skeleton-atlas` does) and each limb is asked for. It changes nothing. `all`: every class with an approved
    weapon-pass sheet (assets-src/gen/approved/*/hw/battle.json).

    The skeleton of a frame:
      a key of a class with a newclass card   the skeleton its sheet was drawn from (the pack's sticks file), else the
                                              card's (skelaudit.drawn_skeletons, skel.pose)
      a key of a classic class (no card)      the stock pose of the key (skeleton_poses.yaml; SLASH / HEAVY / THRUST /
                                              PUNCH / FLAIL keys take the three stock attack moments, RUN the walk's)
      a bridge or a derived frame             the skeleton of the key of its own sheet whose silhouette is most alike
                                              (ALIKE or more of intersection over union), laid over this frame
    The weapon hand is then moved to the fist the atlas records for the frame (`grips.<frame>`, the off hand to its
    `off`), where a hand holds the weapon: that point is measured from the drawing, the rest is the model's guess.

    The weapon hand is moved to the fist only where figure px (and, with telling colours, hand px) lie at that point.

    Hand colours: the sheet's `hand_colours` (battle.json) that are rare on the class's figures (`telling`: each on
    TELL_ONE of the figure px at most, within TELL_TOL). A class whose gloves are its armour's colour or whose skin
    shows all over has none: its arms are read from the silhouette only, and its near arm is never MISSING over the body.

    An ARM is read in this order (both arms where the model has them first, then elsewhere; the weapon arm first;
    what one arm is drawn with is not the other's):
      a hand at the joint    HAND_MIN or more telling hand px within HAND_R px of the hand joint (the face left out): OK
      a hand elsewhere       a hand-coloured blob (FIST_MIN to FIST_MAX px, FIST_BOX px a side at most, not the face)
                             within the arm's reach of its shoulder, no lower than just below the hips: the pose differs: OK
      on a limb              figure px along COVER of the forearm and at the hand's end, and ON_LIMB of the forearm
                             on a thin part of the silhouette (narrower than 2 THIN_R + 1 px: a limb clear of the
                             body): an arm drawn where the model has it: OK
      a limb elsewhere       a thin part (THIN_MIN px or more, no lower than just below the hips; above the head's
                             middle only when the model raises this hand: antlers and plumes are thin too) in
                             reach that no other arm took: OK.
                             A hand or a limb elsewhere is within ELSE_FAR px of the model's hand and goes to the
                             arm whose model hand is nearer
      over the body          figure px along the forearm and at the hand, but no limb stands clear there and no
                             hand shows. The FAR arm: HIDDEN (behind the body). The NEAR arm is in front of the
                             body, so a hand should show: where the class shows its near hand on SHOWN of its keys or
                             more, this frame is MISSING; else HIDDEN (a shield, a cape or a sleeve covers it on
                             most keys); a class with no telling colour: HIDDEN
      else                   MISSING: the forearm and the hand (the upper arm too when nothing lies along it)
    A LEG: below the knee line the figure must show two legs: two runs of figure px side by side on LEG_ROWS or more
    rows (OK), or one mass LEG_WIDE px or wider above the boot (the lowest BOOT rows) that holds both shins (a robe, a long coat, one leg over the other:
    OK, the far leg is not told); else one leg: the model's other leg is HIDDEN when its foot is within FEET_ONE px
    of the first (one leg behind the other) or the mass is LEG_WIDE px wide (baggy trousers, a robe), else MISSING.
    The head: HEAD_MIN figure px or more within 1.5 head radii of the head joint; the torso: figure px along the spine.
    EXTRA: a hand-coloured blob that no arm took, with EXPOSED of the ring round it background, EXTRA_FAR px or more
    from both hand joints, above the knees (telling colours only).

    Verdict of a frame: MISSING (a bone is named), else EXTRA, else HIDDEN, else OK; NOT-JUDGED with its reason (an
    empty cell, a figure lying down, a derived frame like no key).

    Limits. The model is a guess of the pose: a MISSING says the model's limb has no figure px under it and no fist
    was found anywhere in reach, an EXTRA that there is a fist-like blob the model does not explain. Both are for a
    look, not a judgement. A limb drawn in the body's colours over the body reads HIDDEN; a cape that hangs to the
    ground beside one leg reads as a second leg; an arm drawn with no hand at its end can pass as a sleeve; a third
    arm whose hand is not fist-like passes. Only the bare figure is read: no weapon, no shield overlay.
    --md: <out>/index.html, LIMBS.md, gaps.md, gaps.json (skellimbs_page.py); <out> is $TF_WIP_DIR/review/hw/limbs
    unless given. `skellimbs_looked.yaml` holds what a person saw on each flagged frame (real / likely false alarm).
skeleton-limbs-selftest
    a real frame passes; the same frame with one arm painted out is MISSING for that arm, with one leg painted out
    MISSING for that leg; a frame whose arm lies over the body is HIDDEN; the pure rules on drawn masks.
"""
from __future__ import annotations

import contextlib
import io
import json
import math
import os
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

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
                free = [f for f in free if not (f["mask"] & (near_h | band)).any()]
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


# ---------------------------------------------------------------- the game's data
def classes_of(repo: Path) -> list[str]:
    return sorted(p.parent.parent.name for p in (repo / "assets-src/gen/approved").glob("*/hw/battle.json") if not p.parent.parent.name.startswith("_"))


class Game:
    def __init__(self, repo: Path):
        self.repo = repo
        self.atlas = json.loads((repo / "assets/sprites/battle-characters-ai.json").read_text())
        self.hands = yaml.safe_load((repo / "assets/data/weapon-motion.yaml").read_text())["weaponHands"]
        self.pages: dict[int, Image.Image] = {}

    def cell(self, sh: dict, frame: str) -> Image.Image:
        if sh["page"] not in self.pages:
            self.pages[sh["page"]] = Image.open(self.repo / "assets/sprites" / self.atlas["pages"][sh["page"]]["file"]).convert("RGBA")
        t = int(sh.get("texScale") or 1); cw, ch = sh["cell"][0] * t, sh["cell"][1] * t
        i = sh["poses"].index(frame); x, y = (i % sh["cols"]) * cw, (sh["row"] * t + (i // sh["cols"]) * ch) if t > 1 else (sh["row"] + i // sh["cols"]) * ch
        im = self.pages[sh["page"]].crop((x, y, x + cw, y + ch))
        return im if t == 1 else im.resize((sh["cell"][0], sh["cell"][1]), Image.Resampling.NEAREST)


def quiet(fn, *a):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a)


def card_of(cls: str):
    try:
        return quiet(C.load_card, cls)[0]
    except SystemExit:
        return None


def stock(frame: str, arm: str) -> dict | None:
    name = K.KEY_POSE.get(frame.upper()) or CLASSIC_POSE.get(frame)
    return K.build(dict(K.POSES[name]), arm, frame.upper()) if name else None


def key_skeletons(G: Game, cls: str, keys: list[str]) -> tuple[dict[str, dict], str, list[str]]:
    """({frame: skeleton} for the keys that have one, where they come from, the keys with none)."""
    card = card_of(cls); out, none = {}, []
    if card:
        import skelaudit as A
        c = card["classes"][cls]; drawn, _ = quiet(A.drawn_skeletons, card, cls); planned = set(C.key_sheet(C.sheet_plan(c)))
        for f in keys:
            sk = drawn.get(f.upper()) or (quiet(K.pose, card, cls, f.upper()) if f.upper() in planned else stock(f, K.main_arm(c)))
            (out.__setitem__(f, sk) if sk else none.append(f))
        return out, "the card's skeleton per key (the sheet's sticks file where the pack has one)", none
    row = G.hands["classes"].get(cls) or {}
    anim = {f: a for a, fs in G.hands["animations"].items() for f in fs}
    for f in keys:
        hand = (row.get(anim.get(f)) or {}).get("weaponHand") or "lead"
        sk = stock(f, {"lead": "far", "rear": "near"}.get(hand, "far"))
        (out.__setitem__(f, sk) if sk else none.append(f))
    return out, "no newclass card: the stock pose of each key (skeleton_poses.yaml), the weapon arm from weaponHands (lead = far, rear = near)", none


def iou(a: np.ndarray, b: np.ndarray) -> float:
    return float((a & b).sum()) / max(1, int((a | b).sum()))


def audit(G: Game, cls: str) -> dict:
    """-> {cls, rows: [{frame, key, as, verdict, why, parts, j, head_r, marks, im}], by, skip}."""
    sh = G.atlas["sheets"].get(f"{cls}@hw")
    if not sh:
        return {"cls": cls, "skip": f"no `{cls}@hw` sheet in the battle atlas", "rows": [], "by": ""}
    approved = json.loads((G.repo / "assets-src/gen/approved" / cls / "hw/battle.json").read_text())
    cols = [tuple(v) for v in approved.get("hand_colours") or []]; card = card_of(cls)
    if not cols and card:
        cols = V.hand_colours(card["classes"][cls])
    keys = [f for f in sh["poses"] if f in (approved.get("poses") or [])]
    sks, by, none = key_skeletons(G, cls, keys)
    cells = {f: np.asarray(G.cell(sh, f)) for f in sh["poses"]}; rows = []
    tell = telling([cells[f] for f in keys], cols)
    masks = {f: cells[f][..., 3] > 128 for f in sks}
    for f in sh["poses"]:
        a = cells[f]; r = {"frame": f, "key": f in keys, "as": None, "im": a}
        sk = sks.get(f)
        if sk is None and (a[..., 3] > 128).any() and masks:
            best = max(masks, key=lambda q: iou(masks[q], a[..., 3] > 128)); v = iou(masks[best], a[..., 3] > 128)
            if v >= ALIKE:
                sk = sks[best]; r["as"] = f"{best.upper()} ({v:.0%} alike)"
            else:
                r.update(verdict="NOT-JUDGED", why=f"no skeleton: {'a key the card does not plan and no stock pose names' if f in keys else 'a derived frame'}, and no key of the sheet is {ALIKE:.0%} alike (the nearest, {best.upper()}, {v:.0%})", parts=[], j=None)
        elif sk is None:
            r.update(verdict="NOT-JUDGED", why="an empty cell" if not (a[..., 3] > 128).any() else "no skeleton for any key of the sheet", parts=[], j=None)
        if sk is not None:
            r.update(judge(a, sk, sh["grips"].get(f), tell))
        rows.append(r)
    judged = [r for r in rows if r["key"] and r["parts"]]
    shown = sum(1 for r in judged if not any(n == "near arm" and v in ("INSIDE", "HIDDEN", "MISSING") for n, v, _ in r["parts"]))
    for r in rows:                                        # the near arm over the body with no hand: by the class's own keys
        if any(v == "INSIDE" for _, v, _ in r["parts"]):
            v, why = settle(shown, len(judged))
            r["parts"] = [(n, v, f"{t}; {why}") if q == "INSIDE" else (n, q, t) for n, q, t in r["parts"]]; finish(r)
    hands = (f"hands told by {len(tell)} of the sheet's {len(cols)} hand colours (rare on the figure)" if tell
             else "no hand colour tells a hand from the rest of this figure (its gloves or skin are its outfit's colours): the arms are read from the silhouette only" if cols
             else "no hand colours recorded: the arms are read from the silhouette only")
    return {"cls": cls, "rows": rows, "by": f"{by}; {hands}", "skip": None, "tell": tell, "card": bool(card), "shown": (shown, len(judged))}


def counts(rows: list[dict]) -> dict[str, int]:
    return {v: sum(1 for r in rows if r["verdict"] == v) for v in VERDICTS}


def run(classes: list[str], repo: Path, md: bool, out: Path | None = None) -> bool:
    if Path(C.GAME).resolve() != repo.resolve():          # the cards' model sheets are read from the same checkout
        C.GAME = repo; C.GEN = repo / "assets-src/gen"; C._ATLAS.clear()
    every = classes_of(repo)
    if classes == ["all"]:
        classes = every
    G = Game(repo); res = []
    print(f"scope: {len(every)} classes with an approved weapon-pass sheet (assets-src/gen/approved/*/hw/battle.json)")
    for cls in classes:
        r = audit(G, cls); res.append(r)
        if r["skip"]:
            print(f"== {cls}: NOT COVERED: {r['skip']}"); continue
        n = counts(r["rows"])
        print(f"== {cls}: {len(r['rows'])} frames: " + ", ".join(f"{v} {n[v]}" for v in VERDICTS))
        print(f"   skeleton: {r['by']}")
        for x in r["rows"]:
            if x["verdict"] != "OK":
                print(f"{x['verdict']} {cls} {x['frame']}{' (as ' + x['as'] + ')' if x['as'] else ''}: {x['why']}")
    done = [r for r in res if not r["skip"]]; tot = {v: sum(counts(r["rows"])[v] for r in done) for v in VERDICTS}
    print(f"TOTAL {len(done)} classes, {sum(len(r['rows']) for r in done)} frames: " + ", ".join(f"{v} {tot[v]}" for v in VERDICTS))
    for r in res:
        if r["skip"]:
            print(f"NOT COVERED {r['cls']}: {r['skip']}")
    if md:
        import skellimbs_page as P
        print(P.write(res, repo, out or C.tfconfig.wip("review", "hw", "limbs", mkdir=True)))
    return not any(r["skip"] for r in res)


# ---------------------------------------------------------------- selftest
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
