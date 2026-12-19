"""guide.py <class> <sheet>   compose the pose guide of sheet A | W | C | D | E for a new class, from its card.

Writes into $TF_WIP_DIR/packs/chatgpt-<class>/:
  guide_<sheet>.png     the classic model class's approved hw cells, x4 nearest on flat magenta, in the planned grid,
                        each with the marker rod drawn at the frame's recorded grip (hand point and angle from the
                        atlas json, the rod's length and fist place from the key's rod type)
  layout_<sheet>.json   canvas, keys, boxes per KEY, grips, scale, heights, k_groups (the importer's render-row
                        `layout:` fields) and `newclass`: feet lines, rod lengths, each figure's source and pose facts
  look.png              the class's row of the pair sheet, x8 nearest on magenta

A promoted class takes every key its base class also draws from the base's accepted rod drawing
(packs/chatgpt-<base>/out/<sheet>.png with its layout), else from the base's model cells; the keys the base does not
draw (a thief copy promoted to a ninja copy: the heavy row, the flail row) come from the promoted class's own model.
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
DIRS = ["to the left", "to the upper left", "straight up", "to the upper right", "to the right", "to the lower right", "straight down", "to the lower left"]


def facts(cellim: Image.Image, at, angle) -> dict:
    """Pose facts a prompt can state: the fist's screen side and height on the figure, where the tip points."""
    a = np.asarray(cellim)[..., 3] > 128; ys, xs = np.nonzero(a)
    top, bot, cx = ys.min(), ys.max(), xs.mean()
    f = (at[1] - top) / max(1, bot - top)
    height = ("above the head" if f < 0.04 else "at head height" if f < 0.27 else "at chest height" if f < 0.47
              else "at waist height" if f < 0.66 else "low, at knee height")
    return {"hand": "LEFT" if at[0] < cx else "RIGHT", "fist": height, "points": DIRS[int(((angle % 360) + 22.5) // 45) % 8]}


def from_cell(model: str, key: str, rtype: str | None, dims: dict, note: list) -> tuple[Image.Image, dict]:
    """One slot (SLOT x SLOT, RGBA on clear) from a model's approved cell, the rod drawn from its recorded grip."""
    m, _ = C.atlas(model); cellim = C.cell(model, key); g = m["grips"].get(key.lower(), {})
    body = cellim.resize((cellim.width * S, cellim.height * S), Image.NEAREST)
    slot = Image.new("RGBA", (SLOT, SLOT), (0, 0, 0, 0))
    info = {"source": f"model:{model}", "grip": "none", "rod": None}
    rod = None
    if rtype and ("drop" in g or g.get("rod")):
        L, frac = dims[rtype]
        if "drop" in g:
            at, ang = g["drop"]["at"], g["drop"]["angle"]; frac = 0.5; info["grip"] = "drop"
        else:
            at, ang = g["at"], g["angle"]; info["grip"] = "two_hand" if g.get("two_hand") else "front" if g.get("z") != "back" else "back"
            info.update(facts(cellim, at, ang))
            if g.get("two_hand"):
                info["hand"] = "BOTH"
        u = (-math.cos(math.radians(ang)), -math.sin(math.radians(ang)))        # 0 = left, 90 = up (the tip's way)
        p = lambda t: (OX + (at[0] + u[0] * t) * S, OY + (at[1] + u[1] * t) * S)   # noqa: E731
        rod = Image.new("RGBA", (SLOT, SLOT), (0, 0, 0, 0)); d = ImageDraw.Draw(rod)
        d.line([p(-frac * L), p((1 - frac) * L)], fill=C.GREEN + (255,), width=2 * S)
        d.line([p((1 - frac) * L - 3), p((1 - frac) * L)], fill=C.CYAN + (255,), width=2 * S)
        info["rod"] = rtype; info["rod_px"] = round(L * S, 1); info["angle"] = round(ang, 1)
    elif rtype:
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
    if key.lower() in hts:
        info["height"] = hts[key.lower()]
    return slot, info


def from_drawing(base: str, bsheet: str, key: str) -> tuple[Image.Image, dict] | None:
    """One slot cut from the base class's accepted rod drawing (None when it is not there yet)."""
    pk = C.pack(base); png, lay = pk / "out" / f"{bsheet}.png", pk / f"layout_{bsheet}.json"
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


def build(cls: str, sheet: str) -> dict:
    card, base = C.load_card(cls); c = card["classes"][cls]
    plan = C.sheet_plan(c["profiles"])
    if sheet not in plan:
        raise SystemExit(f"{cls} has no sheet {sheet} (it has {', '.join(plan)})")
    sp = plan[sheet]; cols, rows = sp["grid"]; dims = C.rod_dims()
    y0 = 128 if rows == 1 else 0                         # one row: a 3:2 canvas, the row in the middle
    canvas = [cols * SLOT, rows * SLOT + 2 * y0]
    im = Image.new("RGBA", tuple(canvas), C.MAG + (255,))
    bc = card["classes"][base]; bkeys = C.key_sheet(C.sheet_plan(bc["profiles"])) if c["role"] == "promoted" else {}
    lay = {"class": cls, "sheet": sheet, "canvas": canvas, "keys": [], "boxes": {}, "grips": {}, "scale": float(S),
           "heights": {}, "k_groups": sp["rows"], "cell": card["cell"],
           "newclass": {"base_rod": c["base_rod"], "feet": {}, "slots": {}, "figures": {},
                        "rod_px": {t: round(v[0] * S, 1) for t, v in dims.items()}}}
    note: list[str] = []
    for key, col, row in sp["cells"]:
        rtype = C.key_rod(c, key); got = None
        if key in bkeys and key not in (c.get("own_pose") or []):
            got = from_drawing(base, bkeys[key], key)
            if got is None:
                got = from_cell(bc["model"], key, rtype, dims, note)
                note.append(f"{key}: {base}'s accepted drawing out/{bkeys[key]}.png is not there yet; pose from {bc['model']}'s cell")
        if got is None:
            got = from_cell(c["model"], key, rtype, dims, note)
        slot, info = got
        x, y = col * SLOT, y0 + row * SLOT
        im.alpha_composite(slot, (x, y))
        lay["keys"].append(key); lay["boxes"][key] = [x + 6, y + 6, x + SLOT - 6, y + SLOT - 6]
        lay["grips"][key] = "fist" if key in C.PROFILE_KEYS["punch"] else info["grip"]
        if info.get("height"):
            lay["heights"][key] = info["height"]
        nc = lay["newclass"]; nc["slots"][key] = [x, y]
        if info.get("feet") is not None:
            nc["feet"][key] = y + info.pop("feet")
        nc["figures"][key] = {k: v for k, v in info.items() if k != "height"}
    for row in sp["rows"]:       # an attack row never changes hands: the row's first figure names the hand (the fist's
        f = [lay["newclass"]["figures"][k] for k in row]      # screen side misreads an arm crossed over the body)
        if C.profile_of(row[0]) and f[0].get("hand") in ("LEFT", "RIGHT"):
            for x in f:
                if x.get("hand") in ("LEFT", "RIGHT"):
                    x["hand"] = f[0]["hand"]
    pk = C.pack(cls, mkdir=True)
    im.convert("RGB").save(pk / f"guide_{sheet}.png")
    (pk / f"layout_{sheet}.json").write_text(json.dumps(lay, indent=1) + "\n")
    sh = Image.open(C.GEN / card["pair_sheet"]).convert("RGBA"); ch = card["cell"][1]
    rowim = sh.crop((0, c["row"] * ch, sh.width, (c["row"] + 1) * ch)).resize((sh.width * 8, ch * 8), Image.NEAREST)
    look = Image.new("RGBA", rowim.size, C.MAG + (255,)); look.alpha_composite(rowim); look.convert("RGB").save(pk / "look.png")
    figs = lay["newclass"]["figures"]
    with_rod = [k for k in lay["keys"] if figs[k].get("rod")]
    print(f"{cls} {sheet}: {pk / f'guide_{sheet}.png'} {canvas[0]} x {canvas[1]}, {len(lay['keys'])} figures")
    print(f"  rods drawn from the atlas grips: {', '.join(f'{k} ({figs[k]['rod']})' for k in with_rod) or 'none'}")
    print(f"  without a rod: {', '.join(k for k in lay['keys'] if k not in with_rod) or 'none'}")
    for n in note:
        print("  NOTE", n)
    return lay


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    build(sys.argv[1], sys.argv[2])
