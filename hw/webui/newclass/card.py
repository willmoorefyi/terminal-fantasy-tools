"""card.py new <base class> [--force]   write cards/<base>.yaml, the pair's draft action plan, pre-filled
   card.py check <base class>         validate a card; exit 1 on an error (TODO lines are listed, not errors, unless --strict)

A card is agreed with the user before the pair's renders. What the game knows is filled in (the model class, the
sheets' palette); the lines only a person can write start with TODO: the class's families, hold groups and moves
(terminal-fantasy docs/REMIX_ATTACK_PLAN.md 3, 4, 5.1), the outfit, the personality.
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
from cardhead import HEAD  # noqa: E402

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
            if bg not in groups:
                e(f"base_group {bg}: one of the class's rod groups {[g for g in groups if g != 'fist']}, or fist (in `groups`) for a class with no rest rod")
            elif c["role"] == "promoted" and card["classes"][base].get("base_group") != bg:
                e(f"base_group {bg}: the pair shares one (the promoted class is redrawn from {base}'s drawings, which hold {card['classes'][base].get('base_group')})")
        ms = C.moves(c); ids = [m["id"] for m in ms]; seen: dict[str, str] = {}
        if len(set(ids)) != len(ids):
            e(f"moves: an id is used twice ({ids})")
        for late in ("F", "G"):
            if sum(len(C.move_rows(m)) for m in ms if m["id"] in C.sheet_plan(c).get(late, {}).get("moves", [])) > C.SHEET_ROWS:
                e(f"moves: {len(ms)}; sheet {late} would hold more than three rows: sheets C, E, F and G hold three rows each (a move of four to six keys takes two)")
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
            paras = C.move_paras(m); kn = [f"k{i + 1}" for i in range(len(paras))]
            if "keys" in m and any(k in m for k in ("k1", "k2", "k3")):
                me("keys and k1 / k2 / k3: give the paragraphs one way only")
            if not 3 <= len(paras) <= 6:
                me(f"keys: {len(paras)} paragraphs; a move draws 3 to 6 keys")
            for k, t in zip(kn, paras):
                if not isinstance(t, str) or len(t.strip()) < 12:
                    me(f"{k}: the pose paragraph is missing")
            if any(k not in kn for k in m.get("no_rod") or []):
                me(f"no_rod {m['no_rod']}: a list of {', '.join(kn)}")
            if m.get("sheet") not in (None, "E", "F", "G"):
                me(f"sheet {m['sheet']!r}: only E (the move goes on sheet E although sheet C has room), F (on sheet F although sheet E has room) or G (a move added when sheets E and F are accepted), or leave it out")
            gc = m.get("guide_cells")
            if gc is not None and (not isinstance(gc, list) or len(gc) != len(paras) or any(x not in (1, 2, 3) for x in gc)):
                me(f"guide_cells {gc}: one of 1, 2, 3 per key ({len(paras)} keys)")
            gk = m.get("guide_keys")
            if gk is not None:
                try:
                    cells = set(C.atlas(c["model"])[0]["native_heights"])
                except (OSError, KeyError):
                    cells = None
                if m.get("guide_from") not in C.PROFILE_KEYS or not isinstance(gk, list) or len(gk) != len(paras) or any(x is not None and not isinstance(x, str) for x in gk):
                    me(f"guide_keys {gk}: per key ({len(paras)} keys) null or a cell of the model, on a move with a `guide_from` profile")
                elif cells is not None and any(x and x.lower() not in cells for x in gk):
                    me(f"guide_keys {gk}: not a cell of {c['model']}: {', '.join(x for x in gk if x and x.lower() not in cells)}")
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
        if not c.get("long_garment"):                   # a robe or long coat drawn hip-length on the walk (RA-I-304)
            for ln in c.get("outfit") or []:
                if isinstance(ln, str) and re.match(r"[^:]*\b(coat|robe)\b[^:]*:", ln, re.I) and re.search(r"\b(knees?|cal(f|ves)|shins?|ankles?|ground|floor)\b", ln, re.I):
                    info.append(f"{cid}: the outfit's '{ln.split(':')[0]}' reaches below the hip and the card has no `long_garment`: sheet W will ask for a hem above the hip join")
        for k in list(c.get("pose_overrides") or {}) + list(c["signature_weapon"].get("keep_on") or []) + list(c.get("own_pose") or []):
            if k not in keys:
                e(f"{k}: not a drawn key")
        for pp in c.get("props_painted") or []:
            if pp.get("keys") != "all" and any(k not in keys for k in pp.get("keys") or [None]):
                e(f"props_painted {pp}: keys is `all` or a list of drawn keys")
            for nt in pp.get("notes") or []:
                if not isinstance(nt, dict) or not isinstance(nt.get("text"), str) or not nt.get("keys") or any(k not in keys for k in nt["keys"]):
                    e(f"props_painted notes {nt}: {{keys: [drawn keys], text: \"...\"}}")
        if bg in ("bow", "longgun") and "KNEEL" not in (c.get("pose_overrides") or {}):
            e(f"pose_overrides: KNEEL is missing. A {bg} class needs its own wounded KNEEL (README, 'The KNEEL rule'): the stock words lean on an upright rod in front, which reads as taking aim")
        for k in c.get("corrections") or {}:
            if k not in keys:
                e(f"corrections {k}: not a drawn key")
        for k, v in (c.get("sheet_notes") or {}).items():
            if k not in ["all"] + list(plan) or not isinstance(v, list):
                e(f"sheet_notes {k}: all or a sheet of the class ({', '.join(plan)}), with a list of lines")
        for g in c.get("copy_notes") or {}:
            if g not in groups:
                e(f"copy_notes {g}: not a group of the class")
        for k in c.get("live") or {}:
            if k not in plan:
                e(f"live {k}: not a sheet of the class")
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
    import skel                                         # the pose model: one main-weapon arm per sequence (skel.validate)
    for cid in card["classes"]:
        if not err:
            e, n = skel.validate(card, cid); err += e; info += n
            cc = card["classes"][cid]              # an upright key on a crouched guide cell (the render follows the guide's size)
            for m in C.moves(cc):
                for k, src in zip(C.move_keys(m), C.move_seeds(m) or []):
                    low = skel.stands_low(cc, k, src)
                    if low:
                        info.append(f"{cid}: {low}")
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
