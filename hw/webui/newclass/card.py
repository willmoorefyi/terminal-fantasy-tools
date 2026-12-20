"""card.py new <base class> [--force]   write cards/<base>.yaml, the pair's draft action plan, pre-filled
   card.py check <base class>         validate a card; exit 1 on an error (TODO lines are listed, not errors, unless --strict)

A card is agreed with the user before the pair's renders. What the game knows is filled in (the model class, the
sheets' palette); the lines only a person can write start with TODO: the class's families, hold groups and moves
(ff-game docs/REMIX_ATTACK_PLAN.md 3, 4, 5.1), the outfit, the personality.
"""
from __future__ import annotations

import colorsys
import re
import sys

import numpy as np
import yaml
from PIL import Image

sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import common as C  # noqa: E402

TODO = "TODO"
PERSON = {"READY": "how this hero stands ready (one line)", "walk": "how this hero walks (one line)"}


def palette(sheet, row: int, cellpx: int) -> list[dict]:
    """The row's colours, most used first, each with a rough hue name."""
    a = np.asarray(Image.open(sheet).convert("RGBA"))[row * cellpx:(row + 1) * cellpx]
    op = a[..., 3] > 128
    cols, cnt = np.unique(a[op][:, :3], axis=0, return_counts=True)
    out = []
    for c, n in sorted(zip(cols.tolist(), cnt.tolist()), key=lambda t: -t[1]):
        r, g, b = c; h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255); h *= 360
        if v < 0.12:
            hue = "outline"
        elif s < 0.16:
            hue = "white" if v > 0.8 else "grey" if v > 0.3 else "dark grey"
        else:
            hue = next(nm for lim, nm in ((25, "red" if v > 0.7 and s > 0.6 else "red-brown"), (45, "brown" if v < 0.8 else "orange / skin"), (70, "yellow"), (165, "green"),
                                          (200, "cyan"), (260, "blue"), (320, "purple"), (361, "red" if v > 0.7 and s > 0.6 else "red-brown")) if h < lim)
        out.append({"hex": "#%02X%02X%02X" % (r, g, b), "px": int(n), "hue": hue})
    return out


def draft(base: str) -> dict:
    cls = C.classes()
    if base not in cls or not cls[base].get("copyOf") or cls[base].get("upgradeFrom"):
        raise SystemExit(f"{base}: not a new base class (needs `copyOf`, no `upgradeFrom`)")
    prom = [k for k, v in cls.items() if v.get("upgradeFrom") == base]
    if len(prom) != 1:
        raise SystemExit(f"{base}: {len(prom)} promoted classes")
    sheet = C.pair_sheet(base); cellpx = 80
    card = {"pair": base, "pair_sheet": str(sheet.relative_to(C.GEN)), "cell": [cellpx, cellpx],
            "cell_note": f"{TODO}: 80 x 80 fits, or oversize (wings, a lance); say which", "classes": {}}
    for row, cid in enumerate([base, prom[0]]):
        c = {"role": "base" if row == 0 else "promoted", "row": row, "name": cls[cid]["name"], "model": cls[cid]["copyOf"],
             "families": [f"{TODO}: the class's weapon families (REMIX_ATTACK_PLAN.md 4), or the word any"],
             "groups": [f"{TODO}: the hold groups that get a rod copy"],
             "base_group": f"{TODO}: the group of every sheet's first rod drawing",
             "regroup": {},
             "moves": [{"id": f"{TODO}: snake_case", "families": [f"{TODO}"], "path": f"{TODO}: lunge | dash | leap | place",
                        "place": "held", "groups": [f"{TODO}"], "guide_from": f"{TODO}: slash | heavy | thrust | punch | flail, or null",
                        "k1": f"{TODO}: the wind-up, in words", "k2": f"{TODO}: the contact", "k3": f"{TODO}: the follow-through"}],
             "fallback": f"{TODO}: the move for a family no move lists",
             "fallback_group": f"{TODO}: the group whose grips that weapon then uses",
             "rod_hand": "LEFT",
             "age": f"{TODO}: age and build in a few words (a base class is a young adult, a promoted one about thirty)",
             "outfit": [f"{TODO}: one line per outfit part with its hex colours from `palette` (hair, face, top, arms, waist, "
                        "legs, feet), then what the hero never wears or is never coloured"],
             "palette": palette(sheet, row, cellpx),
             "personality": {k: f"{TODO}: {PERSON[k]}" for k in ["READY", "walk"]},
             "props_painted": [],
             "signature_weapon": {"what": f"{TODO}: the weapon painted on the pair sheet", "keep_on": []},
             "pose_overrides": {}}
        if row:
            c["changes"] = f"{TODO}: what the promoted class changes beyond the outfit"
            c["own_pose"] = []
        card["classes"][cid] = c
    return card


class Dumper(yaml.SafeDumper):
    def ignore_aliases(self, data):
        return True


def _seq(d, v):       # a list of plain values on one line; a list of maps or long lines block style
    flow = all(isinstance(x, (int, float)) or (isinstance(x, str) and len(x) < 24) for x in v)
    return d.represent_sequence("tag:yaml.org,2002:seq", v, flow_style=flow)


def _map(d, v):       # a palette row on one line
    return d.represent_mapping("tag:yaml.org,2002:map", v, flow_style=set(v) == {"hex", "px", "hue"})


Dumper.add_representer(list, _seq)
Dumper.add_representer(dict, _map)

HEAD = """# The action plan of one pair (docs/REMIX_ATTACK_PLAN.md 3, 4, 5.1 over docs/HERO_NEW_CLASS_ART_PLAN.md 5), agreed with
# the user before its renders. Written by `card.py new`; lines starting with TODO are for a person. Check it with
# `card.py check <base>`.
#   families          the class's weapon families (a list, or the word any)
#   groups            the hold groups that get a rod (sword knife fencing heavy pole nunchaku longgun bow object float
#                     mount; fist has no rod); every group but base_group is a copy of each sheet's rod drawing
#   base_group        the group of every sheet's first rod drawing (the same for both classes of the pair)
#   regroup           {family: group}: a family held in another group than its default (axe: sword)
#   moves             ordered; one row of three keys MV_<ID>_K1..K3 each on sheet C (the fourth on sheet E):
#     id              snake_case; the game's frames are mv_<id>_k1..k3
#     families        the families that play it (a family is in one move only), or any
#     path            lunge | dash | leap | place        place: held | dual | float | mount
#     groups          the hold groups the move serves; its row is drawn with base_group when that is one of them, else
#                     with the first listed, and copied for the others
#     guide_from      slash | heavy | thrust | punch | flail: the classic profile whose model poses seed the guide's
#                     three figures; null: a pose of the card's own (the guide shows only the place and the size)
#     k1, k2, k3      the wind-up, the contact and the follow-through, in words; they are the prompt's pose paragraphs
#     hands           (optional) one | both: default both when every group of the move is heavy or longgun
#     off_group       (optional, place: dual) the group of the second rod; default the row's own group
#     no_rod          (optional) [k2] or [k3]...: the keys of this move on which the rod is gone (thrown, vanished)
#   fallback          the move for a family no move lists; fallback_group: the group whose grips that weapon then uses
#   second_rod        (optional, a class with a dual move) {shaft: '#RRGGBB', tip: '#RRGGBB', names: [orange, blue],
#                     group: <group>, keys: [KEY, ...]}: the other hand's rod; default orange #FF8000 with a blue
#                     #0000FF tip, the base group, on READY VICTORY READY_GAUGE VICTORY_B DEFEND EVADE and the walk.
#                     Override the colours (and their names, used in the prompts) when `card.py check` finds an
#                     outfit colour within 120 of one of them
#   group_names       (optional) {group: "what its rod stands for"} in this class's prompts (nunchaku: the handle of a WHIP)
#   rod_notes         (optional) lines added to the prompt's THE ROD section
#   rod_hand          LEFT or RIGHT (screen side): only where the pose guide cannot say (a pose of the card's own)
#   hand_rule         (optional) one sentence that names the rod's hand for every figure in the hero's own terms; it
#                     replaces the screen-side hand sentences read from the pose guide
#   personality       READY and walk: one line each; they go into the prompt's pose paragraphs
#   props_painted     props that stay painted, not the equipped weapon: [{prop: "...", keys: all | [KEY, ...]}];
#                     optional per prop: `model_shield: true` (it takes the place of the model's shield, on the same
#                     arm), `walk: "..."` (how its arm is held on the walk sheet, in place of the free arm's swing),
#                     `rod_rule: "..."` (how the rod and its fist stay in view beside it)
#   signature_weapon  keep_on: the keys where the pair sheet's painted weapon stays as a prop ([] = dropped everywhere)
#   pose_overrides    {KEY: "the pose in words"}: replaces the pose guide's figure for that key
#   own_pose          (promoted) keys drawn from the model's pose, not from the base class's accepted drawing
"""


def far(rgb, marks) -> float:
    return min(sum((a - b) ** 2 for a, b in zip(rgb, m)) ** 0.5 for m in marks)


def check(base: str, strict: bool = False) -> int:
    p = C.CARDS / f"{base}.yaml"
    card = yaml.safe_load(p.read_text()); cls = C.classes(); err, todo, info = [], [], []
    if list(card["classes"])[0] != base or len(card["classes"]) != 2:
        err.append("classes: the base first, then its promoted class")
    if any("profiles" in c or "rod_types" in c for c in card["classes"].values()):
        err.append("an old-format card (profiles, rod_types, attack_rods): write its moves and groups (the header of a card from `card.py new`)")
    for cid, c in card["classes"].items():
        e = lambda s: err.append(f"{cid}: {s}")     # noqa: E731
        if cid not in cls:
            e("not in classes.yaml"); continue
        if c["model"] != cls[cid].get("copyOf"):
            e(f"model {c['model']} is not its copyOf {cls[cid].get('copyOf')}")
        if c["role"] == "promoted" and cls[cid].get("upgradeFrom") != base:
            e(f"not promoted from {base}")
        fams, groups = C.families(c), C.lst(c.get("groups"), C.GROUPS); bg = c.get("base_group")
        for f in fams:
            if f not in C.FAMILIES:
                e(f"families: {f} is not a weapon family")
        for g in groups:
            if g not in C.GROUPS:
                e(f"groups: {g} is not a hold group")
        for f, g in (c.get("regroup") or {}).items():
            if f not in fams or g not in groups:
                e(f"regroup {f}: {g}: a family of the class to a group of the class")
        if not C.todo(bg):
            if bg not in groups or bg == "fist":
                e(f"base_group {bg}: one of the class's rod groups {[g for g in groups if g != 'fist']}")
            elif c["role"] == "promoted" and card["classes"][base].get("base_group") != bg:
                e(f"base_group {bg}: the pair shares one (the promoted class is redrawn from {base}'s drawings, which hold {card['classes'][base].get('base_group')})")
        ms = C.moves(c); ids = [m["id"] for m in ms]; seen: dict[str, str] = {}
        if len(set(ids)) != len(ids):
            e(f"moves: an id is used twice ({ids})")
        if len(ms) > 4:
            e(f"moves: {len(ms)}; sheets C and E hold four")
        for m in ms:
            me = lambda s, m=m: err.append(f"{cid}.moves.{m['id']}: {s}")     # noqa: E731
            mf, mg = C.lst(m.get("families"), fams), C.lst(m.get("groups"), groups)
            for f in mf:
                if f not in fams:
                    me(f"family {f} is not one of the class's")
                elif f in seen:
                    me(f"family {f} is also in the move {seen[f]}: a family plays one move only")
                else:
                    seen[f] = m["id"]
                g = C.group_of(c, f)
                if g in groups and g not in mg and not C.todo(m.get("groups")):
                    me(f"family {f} is held in the group {g}, which the move does not serve (groups {mg})")
            for g in mg:
                if g not in groups:
                    me(f"group {g} is not one of the class's {groups}")
            if not mf and not C.todo(m.get("families")) and not any(C.todo(x) for x in m.get("families") or []):
                me("families: none")
            if not mg and not any(C.todo(x) for x in m.get("groups") or [TODO]):
                me("groups: none")
            if not C.todo(m.get("path")) and m.get("path") not in C.PATHS:
                me(f"path {m.get('path')}: one of {C.PATHS}")
            if not C.todo(m.get("place")) and m.get("place") not in C.PLACES:
                me(f"place {m.get('place')}: one of {C.PLACES}")
            if "guide_from" not in m or (m["guide_from"] is not None and not C.todo(m["guide_from"]) and m["guide_from"] not in C.PROFILE_KEYS):
                me(f"guide_from {m.get('guide_from', '(missing)')}: one of {list(C.PROFILE_KEYS)} or null")
            for k in ("k1", "k2", "k3"):
                if not isinstance(m.get(k), str) or len(m[k].strip()) < 12:
                    me(f"{k}: the pose paragraph is missing")
            if any(k not in ("k1", "k2", "k3") for k in m.get("no_rod") or []):
                me(f"no_rod {m['no_rod']}: a list of k1, k2, k3")
            if m.get("hands") not in (None, "one", "both"):
                me(f"hands {m['hands']}: one or both")
            if m.get("off_group") and (m.get("place") != "dual" or m["off_group"] not in groups):
                me(f"off_group {m['off_group']}: a group of the class, on a `place: dual` move")
        for m in c.get("moves") or []:
            if isinstance(m, dict) and m not in ms and not C.todo(m.get("id")):
                e(f"moves: id {m.get('id')!r} is not snake_case")
        fb, fg = c.get("fallback"), c.get("fallback_group")
        if not C.todo(fb) and fb not in ids:
            e(f"fallback {fb}: one of the class's moves {ids}")
        elif not C.todo(fb):
            fm = next(m for m in ms if m["id"] == fb)
            hover = all(g in C.NO_FIST for g in groups if g != "fist")      # a float or mount class has no melee move (plan 5.1)
            if fm.get("path") == "place" and not hover:
                e(f"fallback {fb}: an in-place move cannot be the fallback (REMIX_ATTACK_PLAN.md 5.1); the plan allows it only where the class has no melee move, so say on the card how copied gear looks")
            if not C.todo(fg) and (fg not in groups or fg not in C.lst(fm.get("groups"), groups)):
                e(f"fallback_group {fg}: a group the fallback move {fb} serves ({C.lst(fm.get('groups'), groups)})")
        rest = [f for f in fams if f not in seen]
        if rest and ms and not any(C.todo(x) for m in ms for x in (m.get("families") if isinstance(m.get("families"), list) else [m.get("families")])):
            info.append(f"{cid}: in no move, so they play the fallback {fb} with the {fg} grips: {', '.join(rest)}")
        for g in groups:
            if g != "fist" and g != bg and ms and not any(g in C.lst(m.get("groups"), groups) for m in ms):
                e(f"groups: no move serves {g}")
        plan = C.sheet_plan(c); keys = set(C.key_sheet(plan))
        for k in ["READY", "walk"]:
            if k not in (c.get("personality") or {}):
                e(f"personality: no line for {k}")
        for k in list(c.get("pose_overrides") or {}) + list(c["signature_weapon"].get("keep_on") or []) + list(c.get("own_pose") or []):
            if k not in keys:
                e(f"{k}: not a drawn key")
        for pp in c.get("props_painted") or []:
            if pp.get("keys") != "all" and any(k not in keys for k in pp.get("keys") or [None]):
                e(f"props_painted {pp}: keys is `all` or a list of drawn keys")
        for g in c.get("group_names") or {}:
            if g not in groups:
                e(f"group_names {g}: not a group of the class")
        if c.get("rod_hand") not in ("LEFT", "RIGHT"):
            e("rod_hand: LEFT or RIGHT")
        pal = {x["hex"] for x in c["palette"]}
        for ln in c["outfit"]:
            for hx in re.findall(r"#[0-9A-Fa-f]{6}", ln):
                if hx.upper() not in pal:
                    e(f"outfit colour {hx} is not in the pair sheet's palette")
        marks = {"the rod's green": C.GREEN, "the rod's cyan": C.CYAN}
        sr = None if C.todo(bg) else C.second(c)
        if sr:
            marks.update({"the second rod's shaft": sr["shaft"], "the second rod's tip": sr["tip"]})
            if min(far(sr[k], [C.GREEN, C.CYAN, C.MAG]) for k in ("shaft", "tip")) < 2 * 90 or far(sr["shaft"], [sr["tip"]]) < 2 * 90:
                e("second_rod: its two colours must be far from each other, from the first rod's green and cyan and from magenta")
            if sr["group"] not in groups or any(k not in keys for k in sr["keys"]):
                e("second_rod: group is one of the class's, keys are drawn keys")
        for x in c["palette"]:
            for nm, m in marks.items():
                d = far(C.hex_rgb(x["hex"]), [m])
                if d < C.MARK_FAR and x["px"] >= 10:
                    e(f"palette colour {x['hex']} ({x['px']} px) is {d:.0f} from {nm} #%02X%02X%02X (at least {C.MARK_FAR:.0f}): " % tuple(m)
                      + ("give the card a `second_rod` with other colours" if "second" in nm else "the rod would be read into the outfit"))

        def walk(v, path):
            if isinstance(v, str) and v.startswith(TODO):
                todo.append(f"{cid}.{path}")
            elif isinstance(v, dict):
                [walk(x, f"{path}.{k}" if path else k) for k, x in v.items()]
            elif isinstance(v, list):
                [walk(x, f"{path}[{i}]") for i, x in enumerate(v)]
        walk(c, "")
    if str(card.get("cell_note", "")).startswith(TODO):
        todo.append("cell_note")
    for t in todo:
        print("TODO ", t)
    for x in info:
        print("NOTE ", x)
    for x in err:
        print("ERROR", x)
    bad = bool(err) or (strict and bool(todo))
    print(f"{p.name}: {'FAIL' if bad else 'PASS'} ({len(err)} errors, {len(todo)} TODO lines)")
    return 1 if bad else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "new":
        out = C.CARDS / f"{a[1]}.yaml"
        if out.exists() and "--force" not in a:
            raise SystemExit(f"{out} exists (an agreed card is not overwritten; --force to redo the draft)")
        C.CARDS.mkdir(exist_ok=True)
        out.write_text(HEAD + yaml.dump(draft(a[1]), Dumper=Dumper, sort_keys=False, width=1000, allow_unicode=True))
        print(out)
    elif len(a) >= 2 and a[0] == "check":
        sys.exit(check(a[1], "--strict" in a))
    else:
        raise SystemExit(__doc__)
