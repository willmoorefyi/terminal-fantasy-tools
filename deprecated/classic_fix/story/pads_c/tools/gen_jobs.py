"""Scratch generator for ~/temp/ff-game/classic_pass/c/pack (classic pass tranche C; a copy of the Ice Cavern pack's).

  python3 -I ~/temp/ff-game/r4/ice-cavern/pack/tools/gen_jobs.py

Writes jobs/<job>/{prompt.txt, 1_layout_guide.png, 2_mockup.png?, 3_style_reference.png, layout.json, README.md}
for the five prop jobs and the five texture-set jobs, and the root jobs.json index. Nothing is submitted: the
coordinator runs `python3 -I ~/temp/ff-game/tools/gdrive_jobs.py submit <job> <jobs/<job>>` (the design sheets are self-approved, ~/temp/ff-game/cs7/design/).
"""
from __future__ import annotations

import importlib.util
import sys
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))

HOME = Path.home()
OUT = HOME / "temp/ff-game/classic_fix/story/pads_c"
JOBS = OUT / "jobs"
REPO = HOME / "personal/ff-game/.claude/worktrees/cfb-story"
MAG = (255, 0, 255)
W, H = 1536, 1024
NATIVE = 48
FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
FONTB = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


def font(n, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, n)


def tag(d, x, y, text, f, fg=(0, 0, 0), bg=(255, 255, 255)):
    bb = d.textbbox((0, 0), text, font=f)
    d.rectangle([x, y, x + bb[2] - bb[0] + 6, y + bb[3] - bb[1] + 6], fill=bg)
    d.text((x + 3 - bb[0], y + 3 - bb[1]), text, font=f, fill=fg)


# ───────────────────────── the prop jobs ─────────────────────────
# piece: (name, w_cells, h_cells, kind, state, flag, description). state: "off" / "on" / "" (pairs are consecutive:
# an "off" piece is followed by its "on" piece(s)). kind: icon (world/town art), floor, wall (on a wall face, seen from
# the front), standing (stands up: walk-behind upper rows), lying (lies on the floor: blocks every cell), overlay.
STYLE = ("Pixel art game assets, SNES 16-bit JRPG style (like Final Fantasy VI), top-down 3/4 field view. Flat colour "
         "ramps of 3-6 steps, no gradients, no blur, no anti-aliasing, hard 1-px dark outlines, light from the top left. "
         "Draw true hand-made pixel art: deliberate hand-placed pixels, a small limited palette per piece, clean "
         "readable shapes and clusters, like a SNES sprite artist would draw it. It must NOT look like a pixelated "
         "photo, a downscaled 3D render or a filtered painting.")

from c_jobs import NOTES, PROP_JOBS, REFS, TEX  # noqa: E402
for _j in PROP_JOBS:
    _j['notes'] = NOTES.get(_j['job'])


# ───────────────────────── reference images ─────────────────────────
def _refs():
    return REFS


def ref_image(key: str) -> Image.Image:
    path, sel = _refs()[key]
    if path.is_dir():
        ims = [Image.open(path / f).convert("RGB") for f in sel]
        ims = [i.resize((i.width * 4, i.height * 4), Image.NEAREST) for i in ims]
        out = Image.new("RGB", (sum(i.width for i in ims) + 40 * (len(ims) + 1), max(i.height for i in ims) + 80), MAG)
        x = 40
        for i in ims:
            out.paste(i, (x, 40))
            x += i.width + 40
        return out
    im = Image.open(path).convert("RGB")
    if sel:
        return im.crop(sel)
    if "texture_pack" in str(path):                 # a texture render: crop away its magenta margin
        from PIL import ImageChops
        diff = ImageChops.difference(im, Image.new("RGB", im.size, MAG)).convert("L").point(lambda v: 255 if v > 60 else 0)
        box = diff.getbbox()
        return im.crop(box) if box else im
    return im


def style_sheet(keys: list[str]) -> Image.Image:
    """The references stacked in one 1536 x 1024 image (each scaled with nearest neighbour to fit its band)."""
    ims = [ref_image(k) for k in keys]
    out = Image.new("RGB", (W, H), (40, 40, 48))
    band = H // len(ims)
    for i, im in enumerate(ims):
        sc = min((W - 40) / im.width, (band - 30) / im.height)
        w, h = max(1, int(im.width * sc)), max(1, int(im.height * sc))
        out.paste(im.resize((w, h), Image.NEAREST), ((W - w) // 2, i * band + (band - h) // 2))
    return out


# ───────────────────────── layout ─────────────────────────
def pack(pieces: list[tuple]) -> tuple[int, list[dict]]:
    """Shelf-pack the boxes (pairs kept on one row, side by side). Returns the guide px per cell and the boxes."""
    groups, cur = [], []
    for i, p in enumerate(pieces):
        if p[4] == "on" and cur:
            cur.append(i)
        else:
            if cur:
                groups.append(cur)
            cur = [i]
    groups.append(cur)
    groups.sort(key=lambda g: (-max(pieces[i][2] for i in g), g[0]))
    for cell in (200, 192, 184, 176, 168, 160, 152, 144):
        gap, x, y, row_h, boxes, ok = 36, 36, 36, 0, {}, True
        for grp in groups:
            gw = sum(pieces[i][1] * cell for i in grp) + gap * (len(grp) - 1)
            gh = max(pieces[i][2] * cell for i in grp)
            if x + gw > W - 36:
                x, y, row_h = 36, y + row_h + gap, 0
            if y + gh > H - 36:
                ok = False
                break
            xx = x
            for i in grp:
                boxes[i] = [xx, y, pieces[i][1] * cell, pieces[i][2] * cell]
                xx += pieces[i][1] * cell + gap
            x += gw + gap
            row_h = max(row_h, gh)
        if ok:
            return cell, [boxes[i] for i in range(len(pieces))]
    raise SystemExit(f"pieces do not fit at 144 px a cell: {[p[0] for p in pieces]}")


def guide(pieces, boxes, cell) -> Image.Image:
    im = Image.new("RGB", (W, H), MAG)
    d = ImageDraw.Draw(im)
    for n, (p, (x, y, w, h)) in enumerate(zip(pieces, boxes), 1):
        kind = p[3]
        fill = {"wall": (170, 150, 170), "icon": (150, 170, 150)}.get(kind)
        if fill:
            d.rectangle([x, y, x + w - 1, y + h - 1], fill=fill)
        for gx in range(x + cell, x + w, cell):
            d.line([(gx, y), (gx, y + h)], fill=(255, 170, 255), width=1)
        for gy in range(y + cell, y + h, cell):
            d.line([(x, gy), (x + w, gy)], fill=(255, 170, 255), width=1)
        d.rectangle([x, y, x + w - 1, y + h - 1], outline=(255, 255, 255), width=2)
        tag(d, x + 4, y + 4, str(n), font(20, True))
        if p[4]:
            tag(d, x + w - 46, y + 4, p[4].upper(), font(15, True), bg=(255, 255, 0) if p[4] == "on" else (200, 200, 200))
        if kind in ("standing", "lying"):         # the foot line: the cell row the prop stands on
            d.line([(x, y + h - 3), (x + w, y + h - 3)], fill=(255, 255, 255), width=3)
    return im


def mockup(kind: str, nums: dict[str, int]) -> Image.Image:
    """A flat diagram of how the pieces sit in the game (one square = one cell). Not to be copied."""
    im = Image.new("RGB", (W, H), (24, 24, 30))
    d = ImageDraw.Draw(im)
    C, ox, oy = 72, 40, 120
    title = {"rails": "How the rail pieces join on a mine floor (a diagram only)",
             "lock": "A lock chamber, drained (left) and flooded (right) (a diagram only)",
             "fonts": "A font, its gutter and the mist bank it clears (a diagram only)",
             "gaze": "A gaze lane: the warden at its end, the glare on the lane, cover beside it (a diagram only)"}[kind]
    d.text((40, 30), title, font=font(26, True), fill=(255, 255, 255))
    d.text((40, 70), "Squares are game cells. Numbers are the guide's piece numbers. Do not copy the flat colours.",
           font=font(16), fill=(220, 220, 220))
    COL = {"W": (60, 60, 80), "F": (130, 110, 100), ".": (190, 180, 160), "~": (50, 100, 150), "_": (150, 140, 110),
           "s": (120, 90, 60), "x": (10, 10, 10), "o": (205, 205, 90), "m": (120, 150, 110), "g": (220, 240, 160),
           "r": (95, 95, 110), "p": (160, 115, 60), "G": (90, 64, 40), "k": (70, 70, 80), "u": (200, 60, 60),
           "c": (90, 130, 70), "S": (40, 70, 50)}

    def grid(rows, x0, y0, labels):
        for y, r in enumerate(rows):
            for x, ch in enumerate(r):
                px, py = x0 + x * C, y0 + y * C
                d.rectangle([px, py, px + C - 1, py + C - 1], fill=COL.get(ch, COL["."]), outline=(0, 0, 0))
        for (x, y), t in labels.items():
            tag(d, x0 + x * C + 6, y0 + y * C + 6, t, font(16, True))

    n = nums
    if kind == "rails":
        rows = ["WWWWWWWWWWWWWW", "FFFFFFFFFFFFFF", "FFFFFFFFFFFFFF", "..............", "..............",
                "..xxxxxxxx....", "..xxxxxxxx....", "..............", ".............."]
        grid(rows, ox, oy, {})
        lab = {(1, 3): f"{n['cart_parked_ew']}", (2, 3): f"{n['rail_ew']}", (3, 3): f"{n['rail_ew']}",
               (4, 3): f"{n['rail_curve_sw']}", (4, 4): f"{n['rail_ns']}", (4, 5): f"{n['trestle_ns']}",
               (4, 6): f"{n['trestle_ns']}", (4, 7): f"{n['rail_curve_ne']}", (5, 7): f"{n['rail_ew']}",
               (6, 7): f"{n['buffer_e']}", (10, 3): f"{n['points_right'] if 'points_right' in n else 'pts'}",
               (12, 1): f"{n['incline_mouth']}"}
        glyph = {n["rail_ew"]: "ew", n["rail_ns"]: "ns", n["trestle_ns"]: "ns", n["rail_curve_sw"]: "sw",
                 n["rail_curve_ne"]: "ne", n["buffer_e"]: "ew", n["cart_parked_ew"]: "ew"}
        for (x, y), t in lab.items():
            px, py = ox + x * C, oy + y * C
            cx, cy, k = px + C // 2, py + C // 2, glyph.get(int(t)) if t.isdigit() else "ew"
            seg = {"ew": [((px, cy), (px + C, cy))], "ns": [((cx, py), (cx, py + C))],
                   "sw": [((px, cy), (cx, cy)), ((cx, cy), (cx, py + C))],
                   "ne": [((cx, py), (cx, cy)), ((cx, cy), (px + C, cy))]}.get(k, [])
            for a, b in seg:
                d.line([a, b], fill=(200, 160, 60), width=6)
            tag(d, px + 4, py + 4, t, font(16, True))
        notes = ["The track is drawn cell by cell from the straight, curve, trestle and buffer pieces.",
                 "x = the chasm (black void): only the trestle crosses it.",
                 "A parked cart stands on the first cell of each line;",
                 "the line ends at a buffer with a spent cart.",
                 "The incline mouth sits in the wall face; its rails",
                 "join a straight north-south track below it.",
                 "Riding carts: back layer under the hero,",
                 "front layer over the hero's legs."]
    elif kind == "lock":
        left = ["WWWWWWWWW", "FFFFGGFFF", "FFFFGGFFF", ".k.u.....", ".rrrrrrr.", ".s_____p.", ".r_____p.", ".rrrrrrr."]
        right = ["WWWWWWWWW", "FFFFGGFFF", "FFFFGGFFF", ".k.u.....", ".rrrrrrr.", ".s~~~~~p.", ".r~~~~~p.", ".rrrrrrr."]
        grid(left, ox, oy, {(1, 3): str(n["capstan_drain"]), (3, 3): str(n["gauge_low"]), (4, 1): str(n["lock_gate_shut"]),
                            (7, 5): str(n["pontoon_grounded"]), (1, 5): "steps", (2, 4): "rail"})
        grid(right, ox + 10 * C, oy, {(1, 3): str(n["capstan_flood"]), (3, 3): str(n["gauge_high"]),
                                      (4, 1): f"{n['lock_gate_open_a']}/{n['lock_gate_open_b']}", (7, 5): str(n["pontoon_afloat"])})
        notes = ["Left: drained. The bed (_) is walked, entered by the steps.",
                 "Right: flooded. The bed is water; the pontoon floats",
                 "and is the bridge across. The rail (r) lines the rim.",
                 "The gate is in the wall face at the chamber's head.",
                 "(The steps and the rail come from another sheet.)"]
    elif kind == "fonts":
        rows = ["WWWWWWWWWWW", "FFFFFFFFFFF", "FFFFFFFFFFF", "..........", ".........."]
        grid(["WWWWWWWWWWWW", "FFFFFFFFFFFF", "FFFFFFFFFFFF", "............", "............", "............"], ox, oy, {})
        for x in range(2, 9):
            px, py = ox + x * C, oy + 4 * C
            d.rectangle([px + 28, py + 20, px + C - 28, py + C - 20], fill=(120, 160, 190))
        for x in range(9, 12):
            for y in (3, 4, 5):
                d.rectangle([ox + x * C, oy + y * C, ox + x * C + C - 1, oy + y * C + C - 1], fill=COL["m"])
        tag(d, ox + 2 * C + 6, oy + 1 * C + 6, f"{n['font_dry']}/{n['font_flowing']}", font(16, True))
        tag(d, ox + 4 * C + 6, oy + 4 * C + 6, f"{n['gutter_ew_dry']}/{n['gutter_ew_wet']}", font(16, True))
        tag(d, ox + 10 * C + 6, oy + 4 * C + 6, str(n["mist_bank"]), font(16, True))
        notes = ["The font hangs on the wall face, facing south.",
                 "Its gutter runs along the floor to the mist bank.",
                 "Turned on: water in the font and the gutter,",
                 "and the mist bank is gone (plain floor)."]
    else:
        rows = ["WWWWWWWWWWWW", "FFFFFFFFFFFF", "FFFFFFFFFFFF", ".c...c...c..", "gggggggggggS", ".~~~~~~~~~~."]
        grid(rows, ox, oy, {(11, 4): f"{n['warden_shut']}/{n['warden_open']}", (1, 3): str(n["reed_hummock"]),
                            (5, 3): str(n["fen_stone"]), (3, 4): str(n["gaze_glare"])})
        notes = ["The warden at the lane's end stares down it.",
                 "Eyes open: the glare (pale green) lies on every lane cell.",
                 "Eyes shut: the lane is plain ground.",
                 "Cover stands beside the lane, out of the glare."]
    top = 120 + 9 * C + 24
    for i, t in enumerate(notes):
        d.text((40 + (i // 4) * 740, top + (i % 4) * 26), t, font=font(17), fill=(255, 230, 150))
    return im


def prop_prompt(job: dict, pieces: list[tuple]) -> str:
    L = [STYLE, "",
         f"This sheet is for one place in my game: {job['title']}. Palette: {job['palette']}.",
         "",
         "Make ONE image, landscape 1536 x 1024, laid out exactly like the attached guide (1_layout_guide.png): piece N "
         "drawn inside box N, filling its box and matching its shape. The faint grid lines inside a box are the game's "
         "cells (each 48 x 48 native pixels): fit the drawing to them. A thick white line along a box's bottom marks the "
         "cell row the prop stands on. Each piece stands alone on a flat, exact magenta (#FF00FF) background with clear "
         "magenta space round it; never use magenta or hot pink inside a piece.",
         "IMPORTANT: paint NOTHING around a piece. No floor, no ground patch, no snow or sand apron, no rug or base "
         "slab, no cast-shadow square or blob, no backdrop tile behind it: the piece's own dark outline meets the flat "
         "magenta directly on every side, so the game can lay it over its own floor. (Only a FLOOR tile and a WALL "
         "piece fill their boxes, and only as their descriptions say.)",
         "Boxes marked OFF and ON are state pairs side by side: draw each ON piece as the very same drawing as the OFF "
         "piece before it, identical in shape, size, position and colours, changing only what its description says.",
         "Do NOT draw the guide's boxes, numbers, OFF/ON tags, grid lines or any text. No letters anywhere.",
         "",
         "Kinds: a WALL piece is seen from the front on a wall face (it fills its box to the edges at the top and sides "
         "only where the description says). A FLOOR piece is seen from above, lying flat. A STANDING prop stands up from "
         "its bottom row. An ICON is world-map or town art at that map's own scale.",
         ""] + ([job["notes"], ""] if job.get("notes") else []) + ["Pieces:"]
    for i, p in enumerate(pieces, 1):
        name, w, h, kind, state, _flag, desc = p
        L.append(f"{i}. {name.replace('_', ' ')} ({kind}, {w} x {h} cells{', ' + state.upper() if state else ''}): {desc}")
    att = ["1_layout_guide.png: the numbered boxes (do not draw the boxes or numbers)."]
    if job.get("mockup"):
        att.append("2_mockup.png: a flat diagram of how some pieces sit together in the game. Only a diagram: do not "
                   "copy its colours, squares or numbers.")
    att.append("3_style_reference.png: approved art from this game. Match its palette style, outline weight and pixel "
               "scale.")
    L += ["", "Attached images:"] + [f"- {a}" for a in att]
    return "\n".join(L) + "\n"


# ───────────────────────── the texture-set jobs ─────────────────────────
def load_gen_pack():
    spec = importlib.util.spec_from_file_location("gen_pack", HOME / "temp/ff-game/cs2_texture_pack/tools/gen_pack.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def tex_prompt(gp, t: dict, pieces: list[tuple]) -> str:
    base = gp.prompt({**t, "rim": "", "edge2": "", "bank": "", "face_water": ""}, pieces)
    base = base.replace("3. 3_style_reference.png: props already drawn for this place. Match their palette, outline "
                        "weight and pixel scale.",
                        "3. 3_style_reference.png: an approved texture set of another place in this game (top) and the "
                        "concept art of this region (bottom). Match the set's pixel scale, outline weight and how its "
                        "pieces fit; take this place's colours and materials from the text and the concept art.")
    if "extra" in t:
        num = {p[1]: p[0] for p in pieces}
        base = base.replace("\nAll pieces share one palette",
                            f"\n- {num[t['extra'][0]]} {t['extra'][0]}: {t['extra'][1]}.\n\nAll pieces share one palette")
    return base


def tex_layout(gp, t: dict) -> list[tuple]:
    p = gp.layout(t["water"])
    if "extra" in t:
        p.append((len(p) + 1, t["extra"][0], (520, 344, 192, 96), "xy", "texture"))
    return p


# ───────────────────────── main ─────────────────────────
def main():
    JOBS.mkdir(parents=True, exist_ok=True)
    index = {}
    for job in PROP_JOBS:
        folder = JOBS / job["job"]
        folder.mkdir(parents=True, exist_ok=True)
        cell, boxes = pack(job["pieces"])
        order = sorted(range(len(boxes)), key=lambda i: (boxes[i][1], boxes[i][0]))
        pieces, boxes = [job["pieces"][i] for i in order], [boxes[i] for i in order]
        guide(pieces, boxes, cell).save(folder / "1_layout_guide.png")
        nums = {p[0]: i for i, p in enumerate(pieces, 1)}
        if job.get("mockup"):
            mockup(job["mockup"], nums).save(folder / "2_mockup.png")
        style_sheet(job["refs"]).save(folder / "3_style_reference.png")
        (folder / "prompt.txt").write_text(prop_prompt(job, pieces))
        doc = {"job": job["job"], "site": job["site"], "title": job["title"], "render_size": [W, H],
               "guide_px_per_cell": cell, "guide_px_per_native_px": round(cell / NATIVE, 4), "cell": NATIVE,
               "background": "#FF00FF", "cut": "every 8-connected blob to the box it overlaps most; majority 15-bit "
               "colour per native px at the box's scale; binary alpha; each ON frame realigned to its OFF (CS-L51)",
               "pieces": [{"n": i, "piece": p[0], "cells": [p[1], p[2]], "native": [p[1] * NATIVE, p[2] * NATIVE],
                           "box": b, "kind": p[3], "state": p[4] or None, "flag": p[5] or None,
                           **({"pair_of": pieces[i - 2][0]} if p[4] == "on" and i > 1 else {})}
                          for i, (p, b) in enumerate(zip(pieces, boxes), 1)]}
        # an ON piece pairs with the nearest OFF before it
        for rec in doc["pieces"]:
            if rec["state"] == "on":
                k = rec["n"] - 2
                while k >= 0 and doc["pieces"][k]["state"] != "off":
                    k -= 1
                rec["pair_of"] = doc["pieces"][k]["piece"]
        (folder / "layout.json").write_text(json.dumps(doc, indent=1) + "\n")
        files = ["1_layout_guide.png"] + (["2_mockup.png"] if job.get("mockup") else []) + ["3_style_reference.png"]
        (folder / "README.md").write_text(
            f"# {job['job']}: {job['title']} ({len(pieces)} pieces)\n\nSite {job['site']}. Drive job folder: `prompt.txt` "
            f"plus {', '.join(files)}. `layout.json` stays local (the cutter's table). Not submitted yet.\n\n"
            f"Submit (after the design sheets are approved): `python3 -I ~/temp/ff-game/tools/gdrive_jobs.py submit "
            f"{job['job']} ~/temp/ff-game/classic_pass/c/pack/jobs/{job['job']}`\n")
        index[job["job"]] = {"kind": "props", "pieces": len(pieces), "pairs": sum(1 for p in pieces if p[4] == "off")}
        print(job["job"], len(pieces), "cell", cell)
    gp = load_gen_pack() if TEX else None
    for t in TEX:
        folder = JOBS / t["job"]
        folder.mkdir(parents=True, exist_ok=True)
        pieces = tex_layout(gp, t)
        nums = {p[1]: p[0] for p in pieces}
        gp.guide(pieces, f"{t['job']}: layout guide").save(folder / "1_layout_guide.png")
        gp.mockup(t["water"], nums, f"{t['id']}: how the pieces lie").save(folder / "2_assembled_mockup.png")
        top, bot = ref_image(t["refs"][0]), ref_image(t["refs"][1])
        ref = Image.new("RGB", (W, H), MAG)
        for i, im in enumerate((top, bot)):
            sc = min((W - 40) / im.width, 480 / im.height)
            w, h = int(im.width * sc), int(im.height * sc)
            ref.paste(im.resize((w, h), Image.NEAREST), ((W - w) // 2, 20 + i * 512))
        ref.save(folder / "3_style_reference.png")
        (folder / "prompt.txt").write_text(tex_prompt(gp, t, pieces))
        recs = [{"n": n_, "piece": name, "material": f"icet_{t['id']}_{name}", "native": [x, y, w, h],
                 "guide": [gp.g(x), gp.g(y), gp.g(x + w) - gp.g(x), gp.g(y + h) - gp.g(y)], "size": [w, h],
                 "tiling": tiling, "role": role,
                 **({"cap": [0, 8], "foot": [88, 96], "repeat": 48, "one_row": [[0, 8], [56, 96]]} if name == "face" else {})}
                for n_, name, (x, y, w, h), tiling, role in pieces]
        doc = {"job": t["job"], "place": t["id"], "maps": t["maps"], "render_size": [W, H],
               "guide_px_per_native_px": gp.S, "cell": NATIVE, "water": t["water"], "ground2_char": t["g2_char"],
               "edges": t["edges"], "pieces": recs}
        (folder / "layout.json").write_text(json.dumps(doc, indent=1) + "\n")
        (folder / "README.md").write_text(
            f"# {t['job']}: the `{t['id']}` matched texture set ({len(pieces)} pieces)\n\nMaps: {t['maps']}. Drive job "
            "folder: `prompt.txt`, `1_layout_guide.png`, `2_assembled_mockup.png`, `3_style_reference.png`; "
            "`layout.json` stays local. Edges are made in code (L19). After the render: the seam check "
            "`python3 -I ~/temp/ff-game/cs2_texture_pack/tools/check_render.py` against this layout.json.\n\n"
            f"Submit (after approval): `python3 -I ~/temp/ff-game/tools/gdrive_jobs.py submit {t['job']} "
            f"~/temp/ff-game/classic_pass/c/pack/jobs/{t['job']}`\n")
        index[t["job"]] = {"kind": "textures", "pieces": len(pieces), "pairs": 0}
        print(t["job"], len(pieces))
    (OUT / "jobs.json").write_text(json.dumps(index, indent=1) + "\n")


if __name__ == "__main__":
    main()
