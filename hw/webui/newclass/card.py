"""card.py new <base class> [--force]   write cards/<base>.yaml, the pair's draft action plan (plan 5), pre-filled
   card.py check <base class>         validate a card; exit 1 on an error (TODO lines are listed, not errors, unless --strict)

A card is agreed with the user before the pair's renders. Everything read from the game is filled in (model class,
drawn profiles, rod types, base rod, sheets, palette); the lines only a person can write start with TODO.
"""
from __future__ import annotations

import colorsys
import sys

import numpy as np
import yaml
from PIL import Image

sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import common as C  # noqa: E402

TODO = "TODO"
PERSON = {"READY": "how this hero stands ready (one line)", "walk": "how this hero walks (one line)",
          "slash": "how this hero swings a blade", "heavy": "how this hero swings a two-handed weapon",
          "thrust": "how this hero stabs", "punch": "how this hero punches", "flail": "how this hero whirls a nunchaku"}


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
    prof = C.hero_profiles(); sheet = C.pair_sheet(base); cellpx = 80
    card = {"pair": base, "pair_sheet": str(sheet.relative_to(C.GEN)), "cell": [cellpx, cellpx],
            "cell_note": f"{TODO}: 80 x 80 fits, or oversize (wings, a lance); say which", "classes": {}}
    for row, cid in enumerate([base, prom[0]]):
        model = cls[cid]["copyOf"]; p = prof[cid]; types = C.rod_types(p["families"]); b = C.recipe_base(model)
        base_rod = "pole" if b == "pole" else "sword"
        attack = {"slash": "sword", "heavy": "heavy" if "heavy" in types else "pole",
                  "thrust": "fencing" if "fencing" in types else "knife", "flail": "nunchaku"}
        plan = C.sheet_plan(p["draw"])
        c = {"role": "base" if row == 0 else "promoted", "row": row, "name": cls[cid]["name"], "model": model,
             "profiles": p["draw"], "families": p["families"], "base_rod": base_rod,
             "rod_types": types,
             "attack_rods": {k: v for k, v in attack.items() if k in p["draw"]},
             "sheets": {s: ([k for k, _, _ in v["cells"]] if s in "AWD" else v["profiles"]) for s, v in plan.items()},
             "rod_hand": "LEFT",
             "age": f"{TODO}: age and build in a few words (a base class is a young adult, a promoted one about thirty)",
             "outfit": [f"{TODO}: one line per outfit part with its hex colours from `palette` (hair, face, top, arms, waist, "
                        "legs, feet), then what the hero never wears or is never coloured"],
             "palette": palette(sheet, row, cellpx),
             "personality": {k: f"{TODO}: {PERSON[k]}" for k in ["READY", "walk"] + p["draw"]},
             "motion_overrides": {},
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

HEAD = """# The action plan of one pair (docs/HERO_NEW_CLASS_ART_PLAN.md 5), agreed with the user before its renders.
# Written by `card.py new`; lines starting with TODO are for a person. Check it with `card.py check <base>`.
#   rod_types         the types that get a rod render (spec 0.2); a promoted class may list fewer, never without sword
#   base_rod          the type of every sheet's first rod drawing (the model's recipe: sword or pole)
#   attack_rods       the type each attack row of sheets C / E is drawn with
#   rod_hand          LEFT or RIGHT (screen side): only where the pose guide cannot say (a pose of the card's own)
#   personality       one line per sheet / key group; they go into the prompt's pose paragraphs
#   motion_overrides  rows to enter in weapon-motion.yaml: {family: profile}
#   props_painted     props that stay painted, not the equipped weapon: [{prop: "...", keys: all | [KEY, ...]}]
#   signature_weapon  keep_on: the keys where the pair sheet's painted weapon stays as a prop ([] = dropped everywhere)
#   pose_overrides    {KEY: "the pose in words"}: replaces the pose guide's figure for that key
#   own_pose          (promoted) keys drawn from the model's pose, not from the base class's accepted drawing
"""


def check(base: str, strict: bool = False) -> int:
    p = C.CARDS / f"{base}.yaml"
    card = yaml.safe_load(p.read_text()); cls = C.classes(); prof = C.hero_profiles(); err, todo = [], []
    if list(card["classes"])[0] != base or len(card["classes"]) != 2:
        err.append("classes: the base first, then its promoted class")
    for cid, c in card["classes"].items():
        e = lambda s: err.append(f"{cid}: {s}")     # noqa: E731
        if cid not in cls:
            e("not in classes.yaml"); continue
        if c["model"] != cls[cid].get("copyOf"):
            e(f"model {c['model']} is not its copyOf {cls[cid].get('copyOf')}")
        if c["role"] == "promoted" and cls[cid].get("upgradeFrom") != base:
            e(f"not promoted from {base}")
        if c["profiles"] != prof[cid]["draw"]:
            e(f"profiles {c['profiles']} differ from hero-profiles {prof[cid]['draw']}")
        can = C.rod_types(prof[cid]["families"])
        want = "pole" if C.recipe_base(c["model"]) == "pole" else "sword"
        if c["base_rod"] != want:
            e(f"base_rod {c['base_rod']}: the model's recipe says {want}")
        bad = [t for t in c["rod_types"] if t not in can]
        if bad:
            e(f"rod_types {bad}: the class cannot equip them (it can: {can})")
        if "sword" not in c["rod_types"]:
            e("rod_types: the slashing blade (sword) is always kept (N1)")
        if c["base_rod"] not in c["rod_types"]:
            e(f"rod_types: the base rod {c['base_rod']} is missing")
        if c["role"] == "base" and c["rod_types"] != can:
            e(f"rod_types: a base class renders every type it can equip: {can}")
        plan = C.sheet_plan(c["profiles"])
        if sorted(c["sheets"]) != sorted(plan):
            e(f"sheets {sorted(c['sheets'])}: the plan gives {sorted(plan)}")
        for pr, t in c["attack_rods"].items():
            if pr not in c["profiles"] or pr == "punch" or t not in C.TYPES:
                e(f"attack_rods {pr}: {t}")
        for pr in c["profiles"]:
            if pr != "punch" and pr not in c["attack_rods"]:
                e(f"attack_rods: no rod type for {pr}")
        for k in ["READY", "walk"] + c["profiles"]:
            if k not in c["personality"]:
                e(f"personality: no line for {k}")
        keys = set(C.key_sheet(plan))
        for k in list(c.get("pose_overrides") or {}) + list(c["signature_weapon"].get("keep_on") or []) + list(c.get("own_pose") or []):
            if k not in keys:
                e(f"{k}: not a drawn key")
        for pp in c.get("props_painted") or []:
            if pp.get("keys") != "all" and any(k not in keys for k in pp.get("keys") or [None]):
                e(f"props_painted {pp}: keys is `all` or a list of drawn keys")
        if c.get("rod_hand") not in ("LEFT", "RIGHT"):
            e("rod_hand: LEFT or RIGHT")
        pal = {x["hex"] for x in c["palette"]}
        for ln in c["outfit"]:
            for hx in __import__("re").findall(r"#[0-9A-Fa-f]{6}", ln):
                if hx.upper() not in pal:
                    e(f"outfit colour {hx} is not in the pair sheet's palette")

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
