"""The staff layer audit (checks.py skeleton-layer | skeleton-layer-selftest): a front / behind verdict per staff frame.

skeleton-layer <class> ... | all [--game <checkout>] [--md] [--out <dir>]
    For every frame of a class on which the game draws a staff: the arm that holds it, whether the fist is drawn clear
    in front of the body, the layer the rule expects, the layer the game draws, and what weapon lint H9 would say of
    the expected layer. It changes nothing: no art, no grip, no layer data. `all`: every class in scope (`scope`).

    The rule (the user's ruling at gate tf-k33c, 2026-12-26): the layer follows the holding arm. The far arm (the arm
    on the far side of the body from the viewer; the classic sheets' "lead" hand) holds the staff: BEHIND the body.
    The near arm ("rear"): IN FRONT. Exception: the far hand drawn clear in front of the body (a thrust, a planted
    staff): in front. H9 still wins: a staff that would vanish behind the figure stays in front.

    Scope, read from the game's data: a class record of assets/data/classes.yaml whose `usableEquipment` lists
    `staff`; a class whose `classFamilies` row of assets/data/weapon-motion.yaml lists `staff`; an `any` row only when
    a move of the class's `attackMoves` row lists `staff`.

    The frames, the layer and the px shown are the game's review code's (assets-src/gen: hero_weapon_visible's walk of
    `weaponHands.animations` and the class's move, hero_hw_poses.HoldAtlas, hero_weapon_visible_px), with the class's
    first staff. A frame is judged once per animation that shows it (READY: idle and walk).

    The holding arm:
      a class with a newclass card   the skeleton of the frame's key (skelaudit.drawn_skeletons, skel.pose) laid over
                                     the cell; the fist is on the side of the hand it is nearer to (skelcheck.judge),
                                     else the card's declared arm. A bridge or an alias (no key of its own) takes the
                                     arm of the key frame of its class whose staff grip is nearest.
      a classic class (no card)      `weaponHands.classes.<class>.<animation>.weaponHand`: lead = far, rear = near.
      both hands                     the frame's recorded grip has a second fist (`twoHand`), or the card's skeleton
                                     puts its other hand on the rod (skelcheck.two_hands): the far and the near arm
                                     hold it, so either layer is by the rule and the frame is AGREE as drawn (in
                                     front a shield on the near arm may be covered, behind a hand: not told here).

    A flip is judged frame by frame. A frame whose expected layer would differ from the frames before and after it in
    its animation or move (READY's rest layer stands before the first and after the last) carries a NOTE: alone on
    its layer it would flicker, so fixes.md leaves it as drawn. A pose of its own (an animation of one frame: DEFEND,
    OFFHAND, ITEM, ...) carries no NOTE: the staff moves with the pose anyway.

    The rows that hold the staff: the pole row (`holdGroups.pole`: staff, spear, polearm, harpoon) of a class whose
    data lists the staff for it; a class with attack moves none of which lists the staff (it can equip one by
    classes.yaml only) holds it on its FALLBACK group's rows, with every other unlisted weapon. Those classes are
    judged and shown, but in their own section and with no fix: a layer change there moves every unlisted weapon.
    A CLASSIC recipe (assets-src/gen/hero_hw.yaml: no `form: newclass`) has no layer hand-set for its pole row: the
    cutter sets it by rule (hero_hw_types.py, D-HW44, the user's rulings of 2026-12-18: every attack frame, DEFEND
    and READY_GAUGE in front, every other frame behind). Its flips are shown in their own section too: moving one
    is a change of that ruling, not a hand-set.

    Clear in front of the body: the fist point lies CLEAR_IN px or more inside the figure's silhouette (the count of
    4-neighbour erosions that still leave it, at most CLEAR_MAX) and HAND_MIN or more hand-coloured px (the sheet's
    `hand_colours`, tolerance skelcheck.HAND_TOL) lie within FIST_R px of it: a drawn hand in the middle of the figure
    is in front of it; a fist at the silhouette's edge or a hidden hand is not.

    Verdicts:
      AGREE            the game draws the expected layer
      FLIP-TO-BEHIND   drawn in front, the rule says behind
      FLIP-TO-FRONT    drawn behind, the rule says in front
      KEEP-H9          the rule says behind, but there the staff would vanish (hero_weapon_visible.hidden): in front stays
      REDRAW           the hand is drawn wrong, no layer is right: no hand at the grip in the open (fewer than HAND_MIN
                       hand px within FIST_R and under AIR of the FIST_R px round it figure), or the staff changes
                       arms inside a walk, the victory pair or a move (the frames on the minority arm)
      RULING           a rest frame (the `idle` animation, and every frame the planted hold stands the staff on):
                       D-HW34, the staff planted in the front hand at rest; the arm rule's answer is shown, no change proposed
      NOT-JUDGED       no hand holds the weapon (a float class) or the arm is not known; the reason is printed

    Output: per class the frames judged and the count of each verdict; one line per frame that is not AGREE.
    --md: also <out>/index.html and LAYER.md (skellayer_page.py): every such frame x4 on magenta three ways (the
    skeleton, today, the expected layer), the count table, a sample of AGREE frames, and fixes.md (one `factory add`
    command per class with a flip). <out>: $TF_WIP_DIR/review/hw/staff-layer unless given.
skeleton-layer-selftest
    hand-made cases of each verdict, the clear-in-front measure on drawn masks, and the scope rule.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

CLEAR_IN, CLEAR_MAX = 7, 10    # px inside the silhouette; the erosion loop's bound. Measured over the 661 staff frames of
                               # 2026-12-27: a fist at the figure's edge reads 3 to 5 (its own half width; 487 frames, 2 in 3
                               # drawn behind), 7 or more is a hand over the body (81 frames, 72 of them drawn in front)
HAND_MIN, FIST_R = 8, 6.0      # hand-coloured px within FIST_R of the fist
AIR = 0.3                      # under this share of figure round the fist, with no hand: the staff is in no hand
VERDICTS = ("AGREE", "FLIP-TO-BEHIND", "FLIP-TO-FRONT", "KEEP-H9", "REDRAW", "RULING", "NOT-JUDGED")
WORD = {"front": "in front", "back": "behind"}
POLE_ROW = "spear, polearm and harpoon follow (the pole row)"


# ---------------------------------------------------------------- the verdict (pure)
def expect(arm: str | None, clear: bool, vanish: bool) -> tuple[str, bool]:
    """(the layer ruling 2 expects, whether H9 kept it in front) for a holding arm."""
    want = "front" if arm == "near" or clear else "back"
    if want == "back" and vanish:
        return "front", True
    return want, False


def verdict(arm: str | None, clear: bool, drawn: str, vanish: bool, ruling: bool = False, redraw: str | None = None,
            why_not: str | None = None) -> tuple[str, str | None]:
    """(verdict, the expected layer or None). `vanish`: the staff on the back layer fails H9; `ruling`: a rest frame;
    `redraw`: why the hand is drawn wrong; `why_not`: why the frame is not judged."""
    if why_not or arm is None:
        return "NOT-JUDGED", None
    if redraw:
        return "REDRAW", None
    if arm == "both" and not ruling:                      # the far and the near arm hold it: either layer is by the rule
        return "AGREE", drawn
    want, kept = expect(arm, clear, vanish)
    if ruling:
        return "RULING", want
    if drawn == want:
        return ("KEEP-H9" if kept else "AGREE"), want
    return ("FLIP-TO-BEHIND" if want == "back" else "FLIP-TO-FRONT"), want


def depth(body: np.ndarray, x: float, y: float) -> int:
    """How many px the point lies inside the mask: the 4-neighbour erosions that still leave it (0 .. CLEAR_MAX)."""
    xi, yi = int(x), int(y); m = body.copy()
    if not (0 <= yi < m.shape[0] and 0 <= xi < m.shape[1]):
        return 0
    for n in range(CLEAR_MAX + 1):
        if not m[yi, xi]:
            return n
        if n == CLEAR_MAX:
            break
        p = np.pad(m, 1); m = p[1:-1, 1:-1] & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
    return CLEAR_MAX


def near_px(mask: np.ndarray, x: float, y: float, r: float) -> np.ndarray:
    yy, xx = np.mgrid[0:mask.shape[0], 0:mask.shape[1]]
    return mask[(xx + 0.5 - x) ** 2 + (yy + 0.5 - y) ** 2 <= r * r]


def fist_read(body: np.ndarray, hands: np.ndarray, x: float, y: float) -> dict:
    """The measures of one fist point on a cell: {depth, hand, cover, clear, air}."""
    d = depth(body, x, y); h = int(near_px(hands & body, x, y, FIST_R).sum()); cov = float(near_px(body, x, y, FIST_R).mean())
    return {"depth": d, "hand": h, "cover": cov, "clear": d >= CLEAR_IN and h >= HAND_MIN, "air": h < HAND_MIN and cov < AIR}


def minority(sides: dict[str, str], declared: str) -> list[str]:
    """The frames of one sequence that hold the staff on the other arm than most of it (a tie: than the declared arm)."""
    got = list(sides.values())
    if len(set(got)) < 2:
        return []
    n, f = got.count("near"), got.count("far")
    main = declared if n == f else ("near" if n > f else "far")
    return [k for k, s in sides.items() if s != main]


# ---------------------------------------------------------------- the game's data
def scope(repo: Path) -> dict[str, str]:
    """{class: where it is listed} for every class that can hold a staff, in the data's order."""
    out: dict[str, str] = {}
    for r in yaml.safe_load((repo / "assets/data/classes.yaml").read_text()):
        if "staff" in (r.get("usableEquipment") or []):
            out[r["id"]] = "classes.yaml"
    m = yaml.safe_load((repo / "assets/data/weapon-motion.yaml").read_text())
    for cls, fams in (m.get("classFamilies") or {}).items():
        if scope_row(fams, (m.get("attackMoves") or {}).get(cls)):
            out[cls] = out[cls] + " + classFamilies" if cls in out else "classFamilies"
    return out


def scope_row(fams, moves_row: dict | None) -> bool:
    """A classFamilies row is in scope: it lists staff; `any` only when a move of the class lists staff."""
    if fams == "any":
        return any(mv.get("families") != "any" and "staff" in (mv.get("families") or []) for mv in ((moves_row or {}).get("moves") or {}).values())
    return "staff" in (fams or [])


class Game:
    """The game checkout's review code (assets-src/gen), imported once."""
    def __init__(self, repo: Path):
        self.repo = repo
        if str(repo / "assets-src") not in sys.path:
            sys.path.insert(0, str(repo / "assets-src"))
        from gen import hero_hw_hold as HD, hero_hw_moves_draw as MD, hero_hw_poses as HP  # noqa: E402
        from gen import hero_weapon_moves_visible as MV, hero_weapon_visible as VIS, hero_weapon_visible_px as PX  # noqa: E402
        from gen.hero_hw_rows import class_row, equip_class  # noqa: E402
        self.HD, self.MD, self.HP, self.MV, self.VIS, self.PX, self.class_row, self.equip_class = HD, MD, HP, MV, VIS, PX, class_row, equip_class
        self.at = HP.HoldAtlas()
        self.motion = yaml.safe_load((repo / "assets/data/weapon-motion.yaml").read_text())
        self.hands = self.motion["weaponHands"]
        self.recipe = yaml.safe_load((repo / "assets-src/gen/hero_hw.yaml").read_text()) or {}

    def classic(self, cls: str) -> bool:
        """The class's recipe is a classic one: its pole row's layer is the cutter's rule (D-HW44), not a hand-set."""
        return (self.recipe.get(cls) or {}).get("form") != "newclass"

    def via(self, cls: str) -> dict | None:
        return self.MV.via_of((self.motion.get("attackMoves") or {}).get(cls), "staff")

    def staff(self, cls: str) -> str | None:
        """The class's first staff (its kit's, else the first staff the weapon atlas draws)."""
        own = [w for w, f in self.VIS.kit(cls, self.at.w["weapons"]) if f == "staff"]
        return own[0] if own else next((w for w, f in self.at.families.items() if f == "staff" and w in self.at.w["weapons"]), None)

    def cases(self, cls: str) -> list[dict]:
        """[{frame, anim, style, where}]: the frames a staff shows on, as hero_weapon_visible.check_class walks them."""
        row = (self.motion.get("attackMoves") or {}).get(cls); poses = self.at.entry(cls)["poses"]; out = []
        rest = (row or {}).get("rest") != "hidden"
        mid = self.MV.resolve(row, "staff")[0] if row else None
        attack = None if row and f"mv_{mid}_k1" in poses else self.VIS.attack_of(self.motion, cls, "staff", poses)
        for anim, frames in self.hands["animations"].items() if rest else ():
            if anim not in (self.class_row(self.hands["classes"], cls) or {}) or (anim.startswith("attack_") and anim != attack):
                continue
            out += [{"frame": f, "anim": anim, "style": None, "where": anim} for f in frames if f in poses]
        for f, style in self.MV.cases(row, "staff", poses) if row else ():
            out.append({"frame": f, "anim": None, "style": style, "where": f"move {mid}"})
        return out

    def layers(self, cls: str, case: dict, weapon: str):
        """(body, fist patch, grip, (weapon image, top-left on the padded canvas), planted) as the game draws the frame; None when no staff is drawn."""
        at = self.at; via = self.via(cls)
        g, _patch, a = at.grip(cls, case["frame"], case["anim"])
        if not g or g.get("drop"):
            return None
        was, at.anim, at.via = (at.anim, at.via), case["anim"], via
        try:
            with self.MD.held(at, cls, case["frame"], weapon, case["style"]) as shown:
                if shown is None:
                    return None
                body, fist, g2, w = at._layers(cls, case["frame"], weapon)
                planted = bool(self.HD.hold_for(at.hold, at.families, cls, case["frame"], weapon, a))
        finally:
            at.anim, at.via = was
        return (body, fist, g2, w, planted) if w and g2 else None

    def shown(self, body, g: dict, w, z: str) -> tuple[int, int] | None:
        """(px shown, staff px) on layer `z` (hero_weapon_visible_px.shown, the lint's count)."""
        P = self.HP.PAD
        return self.PX.shown([(w[0], (w[1][0] - P, w[1][1] - P), z, "held")], body, g, self.VIS.FIST_R, self.VIS.DARK)


def card_of(cls: str):
    try:
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            return C.load_card(cls)[0]
    except SystemExit:
        return None


# ---------------------------------------------------------------- one class
def audit(G: Game, cls: str) -> dict:
    """-> {cls, weapon, arm_by, rows: [frame record], notes, skip}; a record: frame, anim, where, arm, arm_src, read,
    drawn, want, vis {front, back}, vanish, verdict, why, and the images' layers (body, fist, grip, weapon, sk, fr)."""
    import skel as K
    import skelaudit as A
    import skelcheck as V
    at = G.at
    if f"{cls}@hw" not in at.a["sheets"]:
        return {"cls": cls, "skip": f"no `{cls}@hw` sheet in the battle atlas", "rows": []}
    weapon = G.staff(cls)
    if not weapon:
        return {"cls": cls, "skip": "the weapon atlas draws no staff", "rows": []}
    if cls in at.floats:
        return {"cls": cls, "weapon": weapon, "rows": [], "notes": [], "arm_by": "none", "group": None, "fallback": False, "classic": False,
                "skip": "a `place: float` class: no hand holds its weapon, it hovers in front (NOT-JUDGED)"}
    card = card_of(cls); c = card["classes"][cls] if card else None; notes = []
    approved = json.loads((G.repo / "assets-src/gen/approved" / cls / "hw/battle.json").read_text())
    cols = [tuple(v) for v in approved.get("hand_colours") or []]; keys = set(approved.get("poses") or [])
    if not cols and c:
        cols = V.hand_colours(c)
    drawn_sk, planned = {}, set()
    if card:
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            drawn_sk, notes = A.drawn_skeletons(card, cls)
        planned = set(C.key_sheet(C.sheet_plan(c)))
    hrow = G.class_row(G.hands["classes"], cls) or {}
    rows = []
    for case in G.cases(cls):
        lay = G.layers(cls, case, weapon)
        if lay is None:
            continue
        body, fist, g, w, planted = lay; a = np.asarray(body); alpha = a[..., 3] > 128
        read = fist_read(alpha, V.hand_mask(a, cols) if cols else np.zeros(alpha.shape, bool), g["x"], g["y"])
        r = {"frame": case["frame"], "anim": case["anim"], "where": case["where"], "style": case["style"], "read": read, "drawn": g["z"],
             "planted": planted, "key": case["frame"] in keys, "body": body, "fist": fist, "grip": g, "weapon": w, "sk": None, "fr": None, "arm": None, "arm_src": "", "told": False}
        key = case["frame"].upper()
        if card and key in planned:
            import contextlib
            import io
            with contextlib.redirect_stdout(io.StringIO()):
                sk = drawn_sk.get(key) or K.pose(card, cls, key)
            fr = V.Frame(alpha, sk, 1.0); r["sk"], r["fr"] = sk, fr
            side = None
            if fr.ok and sk.get("group") not in C.NO_FIST:
                side = V.judge(sk, fr, (g["x"], g["y"]), g.get("angle"), False, None)[-1][1]
            r["arm"], r["told"] = side or sk["arm"], bool(side)
            r["arm_src"] = "skeleton: the fist is on this arm's side" if side else "the card's declared arm (the skeleton's two hands are too near to tell)"
        elif not card:
            hand = (hrow.get(case["anim"]) or {}).get("weaponHand") if case["anim"] else None
            r["arm"] = {"lead": "far", "rear": "near"}.get(hand); r["arm_src"] = f"weaponHands {case['anim']}: {hand}" if hand else "no weaponHands row"
        rec = at.entry(cls)["grips"].get(case["frame"]) or {}
        if rec.get("twoHand") or (r["sk"] is not None and V.two_hands(c, key, r["sk"].get("group"), r["sk"])):
            r["arm"], r["told"] = "both", False
            r["arm_src"] = "both hands hold it: " + ("the recorded grip has a second fist" if rec.get("twoHand") else "the skeleton's other hand is on the rod")
        rows.append(r)
    keyed = [r for r in rows if r["sk"] is not None]
    for r in rows:                                        # a bridge or an alias: the arm of the nearest key's grip
        if card and r["sk"] is None and keyed:
            n = min(keyed, key=lambda q: (q["grip"]["x"] - r["grip"]["x"]) ** 2 + (q["grip"]["y"] - r["grip"]["y"]) ** 2)
            d = ((n["grip"]["x"] - r["grip"]["x"]) ** 2 + (n["grip"]["y"] - r["grip"]["y"]) ** 2) ** 0.5
            r["arm"], r["arm_src"], r["sk"], r["fr"] = n["arm"], f"as {n['frame'].upper()}, the key with the nearest staff grip ({d:.0f} px)", None, None
    swap = {}
    if card:                                              # one arm inside the walk, the victory pair and each move
        seqs = {s: ks for s, ks in A.STOCK.items() if s in (K.DATA.get("one_arm") or [])}
        for r in rows:
            if r["frame"].startswith("mv_") and r["sk"] is not None:
                seqs.setdefault(r["where"], []).append(r["frame"].upper())
        for s, ks in seqs.items():
            sides = {r["frame"]: r["arm"] for r in rows if r["frame"].upper() in ks and r["told"]}
            for f in minority(sides, K.seq_arm(c, s.replace("move ", ""))):
                swap[f] = f"the staff changes arms inside {s} ({', '.join(f'{k} {v}' for k, v in sides.items())})"
    for r in rows:
        guard = r["frame"] in G.VIS.STAFF_GUARD
        vis = {z: G.shown(r["body"], r["grip"], r["weapon"], z) for z in ("front", "back")}
        r["vis"] = vis; r["vanish"] = bool(vis["back"]) and G.VIS.hidden(*vis["back"], guard)
        redraw = swap.get(r["frame"]) or (f"no hand at the grip: {r['read']['hand']} hand px within {FIST_R:.0f} px and {r['read']['cover']:.0%} of it figure" if r["read"]["air"] else None)
        ruling = r["planted"] or r["anim"] == "idle"
        r["verdict"], r["want"] = verdict(r["arm"], r["read"]["clear"], r["drawn"], r["vanish"], ruling, redraw, None if r["arm"] else r["arm_src"])
        r["why"] = redraw or (r["arm_src"] if r["arm"] is None else why(r))
    rest = next((r["drawn"] for r in rows if r["frame"] == "ready" and r["anim"] == "idle"), None)
    for r in rows:
        r["alone"] = False
    for where in dict.fromkeys(r["where"] for r in rows):
        seq = [r for r in rows if r["where"] == where]
        if len(seq) < 2:                                  # a pose of its own: the staff moves with the pose
            continue
        for r, f in zip(seq, alone([rest] + [final(r) for r in seq] + [rest])):
            if f and r["verdict"] in ("FLIP-TO-BEHIND", "FLIP-TO-FRONT"):
                r["alone"] = True; r["why"] += f"; NOTE: alone on that layer between its neighbours in {where} (it would flicker)"
    by = ("the card's skeleton per key (the fist's side, else the declared arm); bridges by the nearest key's grip" if card
          else "weaponHands' weaponHand per animation (lead = far, rear = near): the class has no newclass card")
    via = G.via(cls); fb = bool(via and via["only"])
    return {"cls": cls, "weapon": weapon, "rows": rows, "notes": notes, "arm_by": by, "skip": None, "group": via["group"] if fb else "pole", "fallback": fb, "classic": G.classic(cls)}


def final(r: dict) -> str:
    """The layer a frame would be drawn on after the flips."""
    return r["want"] if r["verdict"] in ("FLIP-TO-BEHIND", "FLIP-TO-FRONT") else r["drawn"]


def alone(layers: list) -> list[bool]:
    """For each inner entry of a padded sequence of layers: it differs from both its neighbours (None: no neighbour, not told)."""
    return [a is not None and c is not None and b != a and b != c for a, b, c in zip(layers, layers[1:], layers[2:])]


def why(r: dict) -> str:
    rd = r["read"]; b = r["vis"]["back"]
    fist = f"the fist {rd['depth']} px inside the figure with {rd['hand']} hand px ({'clear in front' if rd['clear'] else 'not clear in front'}: limits {CLEAR_IN} px, {HAND_MIN} px)"
    back = f"behind, {b[0]} of {b[1]} px would show ({b[0] / b[1]:.0%}{', H9: it would vanish' if r['vanish'] else ''})" if b else "behind: not counted"
    return f"{'both arms' if r['arm'] == 'both' else r['arm'] + ' arm'} ({r['arm_src']}); {fist}; {back}"


def counts(rows: list[dict]) -> dict[str, int]:
    return {v: sum(1 for r in rows if r["verdict"] == v) for v in VERDICTS}


def name(r: dict) -> str:
    return f"{r['frame']} ({r['where']})"


def run(classes: list[str], repo: Path, md: bool, out: Path | None = None) -> bool:
    if Path(C.GAME).resolve() != repo.resolve():          # the cards' model sheets are read from the same checkout
        C.GAME = repo; C.GEN = repo / "assets-src/gen"; C._ATLAS.clear()
    sc = scope(repo)
    if classes == ["all"]:
        classes = list(sc)
    G = Game(repo); res = []
    print(f"scope ({len(sc)} classes, from classes.yaml `usableEquipment` and weapon-motion.yaml `classFamilies`): {', '.join(sc)}")
    for cls in classes:
        r = audit(G, cls); r["listed"] = sc.get(cls, "not in scope (no staff in its data)"); res.append(r)
        if r["skip"]:
            print(f"== {cls}: NOT COVERED: {r['skip']}"); continue
        n = counts(r["rows"])
        print(f"== {cls} ({r['listed']}; {r['weapon']}): {len(r['rows'])} frames judged: " + ", ".join(f"{v} {n[v]}" for v in VERDICTS))
        print(f"   arm: {r['arm_by']}")
        print("   held on: " + (f"the {r['group']} group's rows, the class's fallback (its moves list no staff): shown, no fix proposed" if r["fallback"]
                                else "the pole row, its layer set by the cutter's rule D-HW44 (a classic recipe): shown, no hand-set fix" if r["classic"] else "the pole row"))
        for x in r["rows"]:
            if x["verdict"] != "AGREE":
                want = f", the rule {WORD[x['want']]}" if x["want"] else ""
                print(f"{x['verdict']} {cls} {name(x)}: drawn {WORD[x['drawn']]}{want}; {x['why']}")
    done = [r for r in res if not r["skip"]]; tot = {v: sum(counts(r["rows"])[v] for r in done) for v in VERDICTS}
    print(f"TOTAL {len(done)} classes covered, {sum(len(r['rows']) for r in done)} frames judged: " + ", ".join(f"{v} {tot[v]}" for v in VERDICTS))
    for r in res:
        if r["skip"]:
            print(f"NOT COVERED {r['cls']}: {r['skip']}")
    if md:
        import skellayer_page as P
        print(P.write(res, repo, out or C.tfconfig.wip("review", "hw", "staff-layer", mkdir=True)))
    return True


# ---------------------------------------------------------------- selftest
def selftest() -> bool:
    good = True

    def say(ok: bool, text: str) -> None:
        nonlocal good
        good &= bool(ok); print(f"{'PASS' if ok else 'FAIL'} selftest layer: {text}")
    cases = (                                             # arm, clear, drawn, vanish, ruling, redraw, why_not -> verdict, expected
        ("far", False, "back", False, False, None, None, "AGREE", "back", "the far arm's staff behind"),
        ("near", False, "front", False, False, None, None, "AGREE", "front", "the near arm's staff in front"),
        ("far", True, "front", False, False, None, None, "AGREE", "front", "the far hand clear in front of the body: in front"),
        ("far", False, "front", False, False, None, None, "FLIP-TO-BEHIND", "back", "the far arm's staff drawn in front"),
        ("near", False, "back", False, False, None, None, "FLIP-TO-FRONT", "front", "the near arm's staff drawn behind"),
        ("far", True, "back", False, False, None, None, "FLIP-TO-FRONT", "front", "the far hand clear in front, the staff drawn behind"),
        ("far", False, "front", True, False, None, None, "KEEP-H9", "front", "behind it would vanish: in front stays"),
        ("far", False, "back", True, False, None, None, "FLIP-TO-FRONT", "front", "drawn behind where it vanishes"),
        ("both", False, "front", False, False, None, None, "AGREE", "front", "both hands on the staff, in front: as drawn"),
        ("both", False, "back", False, False, None, None, "AGREE", "back", "both hands on the staff, behind: as drawn"),
        ("far", False, "front", False, False, "no hand at the grip", None, "REDRAW", None, "a hand drawn wrong"),
        ("far", False, "front", False, True, None, None, "RULING", "back", "a rest frame: the ruling, with the arm rule's answer"),
        ("far", False, "front", False, True, "no hand", None, "REDRAW", None, "a rest frame whose hand is drawn wrong is still a redraw"),
        (None, False, "front", False, False, None, "a float class", "NOT-JUDGED", None, "no hand holds the weapon"),
    )
    for arm, clear, drawn, vanish, ruling, redraw, wn, want, exp, text in cases:
        got = verdict(arm, clear, drawn, vanish, ruling, redraw, wn)
        say(got == (want, exp), f"{text} is {got[0]}" + (f" (expected {WORD[got[1]]})" if got[1] else ""))
    say(set(c[7] for c in cases) == set(VERDICTS), "every verdict has a case")
    body = np.zeros((80, 80), bool); body[20:70, 30:50] = True; body[38:44, 14:30] = True       # a torso and an arm held out
    hands = np.zeros((80, 80), bool); hands[36:44, 36:44] = True; hands[38:44, 14:20] = True   # a fist on the chest, a fist at the arm's end
    mid, end, hid, air = (fist_read(body, hands, 40, 40), fist_read(body, hands, 17, 41),
                          fist_read(body, np.zeros((80, 80), bool), 40, 55), fist_read(body, hands, 8, 20))
    say(mid["clear"] and mid["depth"] >= CLEAR_IN, f"a drawn fist in the figure's middle is clear in front ({mid['depth']} px inside, limit {CLEAR_IN}; {mid['hand']} hand px, limit {HAND_MIN})")
    say(not end["clear"] and end["hand"] >= HAND_MIN and not end["air"], f"a fist at the end of an arm held out is not ({end['depth']} px inside)")
    say(not hid["clear"] and not hid["air"], f"a point over the body with no hand drawn is a hidden hand, not clear and not in the air ({hid['hand']} hand px, {hid['cover']:.0%} figure)")
    say(air["air"], f"a point in the open with no hand is in no hand ({air['cover']:.0%} figure, limit {AIR:.0%})")
    say(depth(body, 40, 40) == CLEAR_MAX and depth(body, 5, 5) == 0 and depth(body, 49, 25) == 1 and depth(body, 200, 5) == 0, "the depth is bounded, 0 outside the figure and the cell, 1 on its edge")
    say(minority({"a": "far", "b": "far", "c": "near"}, "far") == ["c"] and minority({"a": "near", "b": "far"}, "far") == ["a"] and not minority({"a": "far", "b": "far"}, "near"),
        "an arm change inside a sequence names the minority frames (a tie: the ones off the declared arm)")
    say(alone([None, "back", "front", "back", "back", None]) == [False, True, False, False] and alone(["front", "back", "front"]) == [True] and alone(["front", "back", "back", "front"]) == [False, False],
        "a frame alone on its layer between its neighbours is noted; a run of two and a sequence's open end are not")
    mv = {"moves": {"bash": {"families": ["staff", "mace"]}, "cross": {"families": "any"}}}
    say(scope_row(["staff", "orb"], None) and not scope_row(["sword"], mv) and scope_row("any", mv) and not scope_row("any", {"moves": {"cross": {"families": "any"}}}) and not scope_row("any", None),
        "scope: a row that lists staff; an `any` row only with a move that lists staff")
    return good
