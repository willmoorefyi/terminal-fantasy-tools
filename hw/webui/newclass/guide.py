"""guide.py <class> <sheet> [--as <name>] [--force]   compose the pose guide of sheet A | W | C | D | E | F | G for a new class.

Sheets C, E, F and G hold one row of three keys (MV_<ID>_K1..K3) per move of the card, or two rows (a 3 x 2 block, top row
first) for a move of four to six keys; a move's figures are seeded from the model's cells of its `guide_from` profile
(slash | heavy | thrust | punch | flail; a move of more than three keys names the cell of each key in `guide_cells`;
a key the card poses more upright than its profile cell names another model cell in `guide_keys`, and stands at that
cell's size in the guide and the layout: the profile's crouched frame made the render smaller than sheet A's figures),
or, with `guide_from: null`, from the model's READY cell without a rod (a stand-in for the place and the size only:
the pose is the card's own).

--as <name>: the files are named <name> in place of the sheet's letter (guide_<name>.png, layout_<name>.json), for a
second version of a sheet whose first render is accepted (the barbarian's six-key sheet C is `--as C6`).
An accepted render is never left with another layout: when out/<name>.png exists and the layout would change, the
script stops and says so (--as, or --force to rewrite).

Writes into $TF_WIP_DIR/packs/chatgpt-<class>/:
  guide_<sheet>.png     the classic model class's approved hw cells, x4 nearest on flat magenta, in the planned grid,
                        each with the marker rod drawn at the frame's recorded grip (hand point and angle from the
                        atlas json, the rod's length and fist place from the key's hold group); a second rod
                        (a `place: dual` class) is never drawn in the guide: the prompt places it in words
  layout_<sheet>.json   canvas, keys, boxes per KEY, grips, scale, heights, k_groups (the importer's render-row
                        `layout:` fields) and `newclass`: feet lines, rod lengths, each figure's source and pose facts
  sticks_<sheet>.png    the stick-figure diagram of the same sheet (skeleton.py): one skeleton per figure at the same
                        place and scale, the near arm orange, the far arm blue, the rod in its hand; a diagram the
                        prompt attaches beside the guide (the guide itself is not drawn on: a figure's slot has no
                        room for a same-scale diagram, and marker lines inside the guide are copied into renders);
                        sticks_<sheet>.json holds the skeletons for `checks.py skeleton`
  look.png              the class's row of the pair sheet, x8 nearest on magenta

A class with no rest rod (`base_group: fist`, common.rodless: the jester pair) has no rod on sheets A, W and D: the
guide shows the model's figures bare, the layout plans no rod there (grip `none`), and a move's row keeps its own rod.

A promoted class takes every key its base class also draws from the base's accepted rod drawing
(packs/chatgpt-<base>/out/<sheet>.png with its layout), else from the base's model cells; the keys the base does not
draw (a row whose move the base does not have) come from the promoted class's own model.
"""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

S, SLOT, OX, OY = C.S, C.SLOT, C.OX, C.OY
TURN = 20.0      # degrees between a card's own rod line and the model's from which the guide redraws the rod
DIRS = ["to the left", "to the upper left", "straight up", "to the upper right", "to the right", "to the lower right", "straight down", "to the lower left"]


def facts(cellim: Image.Image, at, angle) -> dict:
    """Pose facts a prompt can state: the fist's screen side and height on the figure, where the tip points."""
    a = np.asarray(cellim)[..., 3] > 128; ys, xs = np.nonzero(a)
    top, bot, cx = ys.min(), ys.max(), xs.mean()
    f = (at[1] - top) / max(1, bot - top)
    height = ("above the head" if f < 0.04 else "at head height" if f < 0.27 else "at chest height" if f < 0.47
              else "at waist height" if f < 0.66 else "low, at knee height")
    return {"hand": "LEFT" if at[0] < cx else "RIGHT", "fist": height, "points": DIRS[int(((angle % 360) + 22.5) // 45) % 8]}


def from_cell(model: str, src: str, key: str, group: str | None, dims: dict, note: list, seeded: bool = True, turn: float | None = None) -> tuple[Image.Image, dict]:
    """One slot (SLOT x SLOT, RGBA on clear) from a model's approved cell `src`, the rod of `group` drawn from its
    recorded grip. `seeded` False: the cell only stands for the figure's place and size (no rod drawn)."""
    m, _ = C.atlas(model); cellim = C.cell(model, src); g = m["grips"].get(src.lower(), {}) if seeded else {}
    body = cellim.resize((cellim.width * S, cellim.height * S), Image.NEAREST)
    slot = Image.new("RGBA", (SLOT, SLOT), (0, 0, 0, 0))
    info = {"source": f"model:{model}", "seed": src if seeded else None, "grip": "none", "rod": None, "guide_rod": False}
    rod = None
    if group in C.NO_FIST and "drop" not in g:          # no hand on this rod: the model's grip cannot place it
        info["rod"] = group; info["rod_px"] = round(dims[group][0] * S, 1)
        if not any(n.startswith("no hand holds") for n in note):
            note.append(f"no hand holds a {group} rod: the guide shows none (but a dropped one); the prompt places it in words")
    elif group and ("drop" in g or g.get("rod")):
        L, frac = dims[group]
        if "drop" in g:
            at, ang = g["drop"]["at"], g["drop"]["angle"]; frac = 0.5; info["grip"] = "drop"
        else:
            at, ang = g["at"], (90.0 if group == "bow" else g["angle"])      # a bow stave stands upright in the bow hand
            if turn is not None and group != "bow" and abs((turn - ang + 180) % 360 - 180) > TURN:
                note.append(f"{key}: the card's own pose lays the rod at {turn:g} degrees, {model}'s {src} at {ang:g}; the guide draws it through that fist on the card's line (two lines gave two rods)")
                ang = float(turn); info["turned"] = True
            frac = 0.5 if group == "bow" else frac
            info["grip"] = "two_hand" if g.get("two_hand") else "front" if g.get("z") != "back" else "back"
            info.update(facts(cellim, at, ang))
            if g.get("two_hand"):
                info["hand"] = "BOTH"
        u = (-math.cos(math.radians(ang)), -math.sin(math.radians(ang)))        # 0 = left, 90 = up (the tip's way)
        p = lambda t: (OX + (at[0] + u[0] * t) * S, OY + (at[1] + u[1] * t) * S)   # noqa: E731
        rod = Image.new("RGBA", (SLOT, SLOT), (0, 0, 0, 0)); d = ImageDraw.Draw(rod)
        d.line([p(-frac * L), p((1 - frac) * L)], fill=C.GREEN + (255,), width=2 * S)
        d.line([p((1 - frac) * L - 3), p((1 - frac) * L)], fill=C.CYAN + (255,), width=2 * S)
        info["rod"] = group; info["guide_rod"] = True; info["rod_px"] = round(L * S, 1); info["angle"] = round(ang, 1)
    elif group and C.is_move_key(key):       # a move's key always holds its rod, seeded or not
        info["rod"] = group; info["rod_px"] = round(dims[group][0] * S, 1)
        note.append(f"{key}: no rod in the guide ({'the pose is the card\'s own' if not seeded else f'no rod grip on {src} in {model}\'s atlas json'}); the prompt places it in words")
    elif group:
        note.append(f"{key}: no rod grip in {model}'s atlas json; drawn without a rod")
    if rod is not None and info["grip"] == "back":
        slot.alpha_composite(rod)
    slot.alpha_composite(body, (OX, OY))
    if rod is not None and info["grip"] != "back":
        slot.alpha_composite(rod)
        for x, y in g.get("fist", []):          # the fingers stay over the rod: the fist's own px back on top
            slot.alpha_composite(body.crop((x * S, y * S, x * S + S, y * S + S)), (OX + x * S, OY + y * S))
    a = np.asarray(cellim)[..., 3] > 128
    info["feet"] = OY + (int(np.nonzero(a.any(1))[0].max()) + 1) * S
    hts = m.get("native_heights", {})
    if src.lower() in hts:
        info["height"] = hts[src.lower()]
    return slot, info


def from_drawing(base: str, bsheet: str, key: str) -> tuple[Image.Image, dict] | None:
    """One slot cut from the base class's accepted rod drawing (None when it is not there yet)."""
    pk = C.pack(base); name = C.live(C.load_card(base)[0]["classes"][base], bsheet)      # the base's live version of the sheet
    png, lay = pk / "out" / f"{name}.png", pk / f"layout_{name}.json"
    if not (png.exists() and lay.exists()):
        return None
    lay = json.loads(lay.read_text()); im = Image.open(png).convert("RGB")
    kx, ky = im.width / lay["canvas"][0], im.height / lay["canvas"][1]
    sx0, sy0 = lay["newclass"]["slots"][key]
    crop = im.crop((round(sx0 * kx), round(sy0 * ky), round((sx0 + SLOT) * kx), round((sy0 + SLOT) * ky))).resize((SLOT, SLOT), Image.NEAREST)
    a = np.asarray(crop).astype(int); rgba = np.dstack([a, np.where(C.fg_mask(a.astype(np.uint8)), 255, 0)]).astype(np.uint8)
    info = dict(lay["newclass"]["figures"][key]); info["source"] = f"drawing:{base}/{bsheet}"
    feet = lay["newclass"]["feet"].get(key)
    info["feet"] = None if feet is None else feet - sy0
    return Image.fromarray(rgba), info


def seed_of(c: dict, key: str) -> tuple[str, bool]:
    """The model cell a key's figure is taken from, and whether it seeds the pose (False: place and size only)."""
    m = C.move_of(c, key)
    if not m:
        return key, True
    seeds = C.move_seeds(m)
    return (seeds[C.key_no(key) - 1], True) if seeds else ("READY", False)


def compose(cls: str, sheet: str) -> tuple[Image.Image, dict, list[str]]:
    """The guide image, the layout and the notes of one sheet; nothing is written."""
    card, base = C.load_card(cls); c = card["classes"][cls]
    plan = C.sheet_plan(c)
    if sheet not in plan:
        raise SystemExit(f"{cls} has no sheet {sheet} (it has {', '.join(plan)}" + ("; sheet C needs a move with an id in the card)" if sheet == "C" else ")"))
    if C.todo(c.get("base_group")) or c.get("base_group") not in C.GROUPS:
        raise SystemExit(f"{cls}: the card's base_group is not filled in (python3 -I card.py check {base})")
    sp = plan[sheet]; cols, rows = sp["grid"]; dims = C.rod_dims()
    y0 = 128 if rows == 1 else 0                         # one row: a 3:2 canvas, the row in the middle
    canvas = [cols * SLOT, rows * SLOT + 2 * y0]
    im = Image.new("RGBA", tuple(canvas), C.MAG + (255,))
    bc = card["classes"][base]; bkeys = C.key_sheet(C.sheet_plan(bc)) if c["role"] == "promoted" else {}
    sr = C.second(c)
    lay = {"class": cls, "sheet": sheet, "canvas": canvas, "keys": [], "boxes": {}, "grips": {}, "scale": float(S),
           "heights": {}, "k_groups": sp["rows"], "cell": card["cell"],
           "newclass": {"base_group": c["base_group"], "feet": {}, "slots": {}, "figures": {},
                        "rod_px": {t: round(v[0] * S, 1) for t, v in dims.items()},
                        "moves": {m["id"]: {"keys": C.move_keys(m), "groups": C.lst(m.get("groups"), C.GROUPS), "row_group": C.row_group(c, m),
                                            "path": m.get("path"), "place": m.get("place"), "guide_from": m.get("guide_from")}
                                  for m in C.moves(c) if m["id"] in sp.get("moves", [])}}}
    if sr:
        lay["newclass"]["second_rod"] = {"shaft": "#%02X%02X%02X" % sr["shaft"], "tip": "#%02X%02X%02X" % sr["tip"], "names": sr["names"]}
    note: list[str] = []
    import skel as K

    def own_line(key):
        """The rod's angle a card states for a key it poses itself (`pose_overrides` + `skeleton_keys`; a move's `skeleton`), or
        None. The guide's rod follows it: a rod on the model's line beside a described one came back as two rods."""
        if C.is_move_key(key):      # a move's key: the card's `skeleton` entry of that key (the death knight's level sweep K1: the model's line ran behind the helm)
            sk = C.move_of(c, key).get("skeleton") or []; i = int(key[-1]) - 1
            r = sk[i].get("rod") if i < len(sk) and isinstance(sk[i], dict) else None
            return float(r) if isinstance(r, (int, float)) else None
        e = (c.get("skeleton_keys") or {}).get(key) or {}
        ok = key in (c.get("pose_overrides") or {}) and not C.is_move_key(key) and isinstance(e.get("rod"), (int, float))
        return float(e["rod"]) if ok else None

    def cellfig(cc, key, group, src, seeded):
        """A model's figure; one whose weapon the model moves to the other hand (skel.swapped) is shown as the
        model's READY figure, a stand-in with the rod in READY's fist (Gemini left a word-placed rod unheld)."""
        if not K.swapped(c, cc["model"], key):
            return from_cell(cc["model"], src, key, group, dims, note, seeded, own_line(key))
        slot, info = from_cell(cc["model"], "READY", key, group, dims, note, True)      # READY's figure stands in, its rod in READY's fist
        info.update({"keep_hand": True, "stand_in": "READY"}); info.setdefault("hand", c.get("rod_hand", "LEFT"))
        note.append(f"{key}: {cc['model']} moves its weapon to the other hand here; the guide shows the READY figure as a stand-in, its rod in READY's fist, and the prompt changes only the other arm")
        return slot, info
    for key, col, row in sp["cells"]:
        group = C.key_rod(c, key); got = None; src, seeded = seed_of(c, key)
        if key in bkeys and key not in (c.get("own_pose") or []) and K.swapped(c, bc["model"], key):
            got = cellfig(bc, key, group, *seed_of(bc, key))      # a word-placed figure is never redrawn from the base's drawing: the stand-in
        elif key in bkeys and key not in (c.get("own_pose") or []):
            got = from_drawing(base, bkeys[key], key)
            if got is None:
                bsrc, bseeded = seed_of(bc, key)
                got = cellfig(bc, key, group, bsrc, bseeded)
                note.append(f"{key}: {base}'s accepted drawing out/{bkeys[key]}.png is not there yet; pose from {bc['model']}'s cell")
        if got is None:
            got = cellfig(c, key, group, src, seeded)
        slot, info = got
        low = K.stands_low(c, key, src) if seeded and info["source"] == f"model:{c['model']}" and info.get("seed") == src else None
        if low:
            note.append(low)
        x, y = col * SLOT, y0 + row * SLOT
        im.alpha_composite(slot, (x, y))
        lay["keys"].append(key); lay["boxes"][key] = [x + 6, y + 6, x + SLOT - 6, y + SLOT - 6]
        gone = C.is_move_key(key) and f"k{key[-1]}" in (C.move_of(c, key).get("no_rod") or [])
        lay["grips"][key] = "none" if gone else "fist" if C.is_move_key(key) and not info.get("rod") else info["grip"]
        if info.get("height"):
            lay["heights"][key] = info["height"]
        nc = lay["newclass"]; nc["slots"][key] = [x, y]
        if info.get("feet") is not None:
            nc["feet"][key] = y + info.pop("feet")
        info["copies"] = C.key_copies(c, key) if info.get("rod") else []
        info["rod2"] = C.key_rod2(c, key) if info.get("rod") else None
        nc["figures"][key] = {k: v for k, v in info.items() if k != "height"}
    for mv in lay["newclass"]["moves"].values():   # a move never changes hands: its first figure names the hand (the
        f = [lay["newclass"]["figures"][k] for k in mv["keys"]]      # fist's screen side misreads an arm crossed over the body)
        if f[0].get("hand") in ("LEFT", "RIGHT"):
            for x in f:
                if x.get("hand") in ("LEFT", "RIGHT"):
                    x["hand"] = f[0]["hand"]
    return im, lay, note


def guard(pk, name: str, lay: dict, force: bool) -> None:
    """An accepted render keeps the layout it was drawn from."""
    old = pk / f"layout_{name}.json"
    if force or not ((pk / "out" / f"{name}.png").exists() and old.exists()):
        return
    if json.loads(old.read_text()) != lay:
        raise SystemExit(f"{pk / 'out' / (name + '.png')} is an accepted render drawn from {old.name}, and the card now plans another layout for it. "
                         f"Nothing is written. Another version of the sheet: --as <name> (e.g. {name}6); to rewrite the accepted sheet's files: --force.")


def build(cls: str, sheet: str, name: str | None = None, force: bool = False) -> dict:
    name = name or sheet
    im, lay, note = compose(cls, sheet); canvas = lay["canvas"]
    card, base = C.load_card(cls); c = card["classes"][cls]; sr = C.second(c)
    if name != sheet:
        lay["name"] = name
    pk = C.pack(cls, mkdir=True)
    guard(pk, name, lay, force)
    im.convert("RGB").save(pk / f"guide_{name}.png")
    (pk / f"layout_{name}.json").write_text(json.dumps(lay, indent=1) + "\n")
    import skeleton                                      # the stick-figure diagram of the same sheet (checks.py skeleton reads its json)
    skeleton.sheet(card, cls, lay, pk / f"sticks_{name}.png", pk / f"sticks_{name}.json")
    sh = Image.open(C.GEN / card["pair_sheet"]).convert("RGBA"); ch = card["cell"][1]
    rowim = sh.crop((0, c["row"] * ch, sh.width, (c["row"] + 1) * ch)).resize((sh.width * 8, ch * 8), Image.NEAREST)
    look = Image.new("RGBA", rowim.size, C.MAG + (255,)); look.alpha_composite(rowim); look.convert("RGB").save(pk / "look.png")
    figs = lay["newclass"]["figures"]
    with_rod = [k for k in lay["keys"] if figs[k].get("rod")]
    print(f"{cls} {sheet}: {pk / f'guide_{name}.png'} {canvas[0]} x {canvas[1]}, {len(lay['keys'])} figures")
    print(f"  rods drawn from the atlas grips: {', '.join(f'{k} ({figs[k]['rod']})' for k in with_rod if figs[k].get('guide_rod', True)) or 'none'}")
    print(f"  a rod asked for in words only: {', '.join(f'{k} ({figs[k]['rod']})' for k in with_rod if not figs[k].get('guide_rod', True)) or 'none'}")
    print(f"  without a rod: {', '.join(k for k in lay['keys'] if k not in with_rod) or 'none'}")
    if sr:
        print(f"  second rod (in words only): {', '.join(f'{k} ({figs[k]['rod2']})' for k in lay['keys'] if figs[k].get('rod2')) or 'none'}")
    for n in note:
        print("  NOTE", n)
    return lay


VALUED = ("--as", "--tag", "--only", "--redo", "--via", "--reason", "--look", "--view", "--request")


def args(argv: list[str]) -> tuple[list[str], dict[str, str], set[str]]:
    """(the positional arguments, the options that take a value, the flags) of a command line."""
    a = list(argv); opt = {}
    for o in VALUED:
        if o in a:
            i = a.index(o); opt[o] = a[i + 1]; del a[i:i + 2]
    return [x for x in a if not x.startswith("--")], opt, {x for x in a if x.startswith("--")}


if __name__ == "__main__":
    pos, opt, flags = args(sys.argv[1:])
    if len(pos) != 2:
        raise SystemExit(__doc__)
    build(pos[0], pos[1], opt.get("--as"), "--force" in flags)
