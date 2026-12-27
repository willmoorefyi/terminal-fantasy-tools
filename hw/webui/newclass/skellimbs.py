"""The limb audit (checks.py skeleton-limbs | skeleton-limbs-selftest): is every arm, hand, leg and foot of a hero drawn?

skeleton-limbs <class> ... | all [--game <checkout>] [--md] [--out <dir>]
    For every frame of a class's `<class>@hw` sheet in the game's built battle atlas (the keys of the approved sheet
    assets-src/gen/approved/<class>/hw/battle.json, and the bridges and derived frames the atlas adds), the frame's
    skeleton (skel.py) is laid over the figure by its feet, its middle and its height (skelcheck.Frame, as
    `skeleton-atlas` does) and each limb is asked for. It changes nothing. `all`: every class with an approved
    weapon-pass sheet (assets-src/gen/approved/*/hw/battle.json).

    The skeleton of a frame:
      a key of a class with a newclass card   the skeleton its sheet was drawn from (the pack's sticks file), else the
                                              card's (skelaudit.drawn_skeletons, skel.pose); a key an accepted
                                              one-figure fix redrew (hero_hw.yaml `fixes`): the fix's sticks file
      a key of a classic class (no card)      the stock pose of the key (skeleton_poses.yaml; SLASH / HEAVY / THRUST /
                                              PUNCH / FLAIL keys take the three stock attack moments, RUN the walk's)
      a bridge or a derived frame             the skeleton of the key of its own sheet whose silhouette is most alike
                                              (ALIKE or more of intersection over union), laid over this frame
    The weapon hand is then moved to the fist the atlas records for the frame (`grips.<frame>`, the off hand to its
    `off`), where figure px (and, with telling colours, hand px) lie at that point: that point is measured from the
    drawing, the rest is the model's guess.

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
    rows (OK), or one mass LEG_WIDE px or wider above the boot (the lowest BOOT rows) that holds both shins (a robe,
    a long coat, one leg over the other: OK, the far leg is not told); else one leg: the model's other leg is HIDDEN when its foot is within FEET_ONE px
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

from skellimbs_rules import *  # noqa: E402,F401,F403  (the constants, the masks, the rules, judge)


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


def fix_skeletons(repo: Path, cls: str) -> dict[str, dict]:
    """{KEY: skeleton} of the keys an accepted one-figure fix redrew (the game's hero_hw.yaml `fixes`, the last fix of a
    key wins): the fix's own sticks file in the pack (sticks_<sheet>-fix_<name>.json), the pose that render was drawn
    from, not the replaced sheet's. A fix with no sticks file in the pack changes nothing."""
    rec = (yaml.safe_load((repo / "assets-src/gen/hero_hw.yaml").read_text()) or {}).get(cls) or {}; out = {}
    for r in rec.get("renders") or []:
        for f in r.get("fixes") or []:
            name = Path(f["file"]).stem.partition("-fix_")[2]
            side = C.pack(cls) / f"sticks_{r.get('sheet')}-fix_{name}.json"
            if name and side.exists():
                sks = json.loads(side.read_text())["skeletons"]
                out.update({k: sks[k] for k in f.get("keys") or [] if k in sks})
    return out


def key_skeletons(G: Game, cls: str, keys: list[str]) -> tuple[dict[str, dict], str, list[str]]:
    """({frame: skeleton} for the keys that have one, where they come from, the keys with none)."""
    card = card_of(cls); out, none = {}, []
    if card:
        import skelaudit as A
        c = card["classes"][cls]; drawn, _ = quiet(A.drawn_skeletons, card, cls); planned = set(C.key_sheet(C.sheet_plan(c)))
        drawn.update(fix_skeletons(G.repo, cls))
        for f in keys:
            sk = drawn.get(f.upper()) or (quiet(K.pose, card, cls, f.upper()) if f.upper() in planned else stock(f, K.main_arm(c)))
            (out.__setitem__(f, sk) if sk else none.append(f))
        return out, "the card's skeleton per key (the sheet's sticks file where the pack has one, an accepted fix's for the keys it redrew)", none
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


def selftest() -> bool:
    import skellimbs_selftest
    return skellimbs_selftest.selftest()
