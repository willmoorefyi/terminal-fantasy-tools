"""Scratch generator for ~/temp/ff-game/cs2_texture_pack (design only; not part of the repo).

Rev 2 (user ruling 2026-12-07): ChatGPT draws only the big pieces of each set (ceiling, face, floor, ground 2,
water, rubble decals); every exact-fit edge piece is generated in code (README "Edges in code").

  python3 -I tools/gen_pack.py      # rewrites packs/*/{1_layout_guide,2_assembled_mockup,3_style_reference}.png,
                                    # prompt.txt, README.md, layout.json and the root layout.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HOME = Path.home()
OUT = HOME / "temp/ff-game/cs2_texture_pack"
REN = HOME / "temp/ff-game/cs2_art_pack/renders"
GUIDES = json.loads((HOME / "temp/ff-game/cs2_art_pack/guides/layout.json").read_text())
CS1 = HOME / "temp/ff-game/cs1_art_pack/renders"
MAG = (255, 0, 255)
S = 1.75                    # guide px per native px (1536 x 1024 guide = 877.7 x 585.1 native); one cell = 84 px
FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
FONTB = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


def font(n, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, n)


def g(v):
    return int(round(v * S))


# ─────────────────────────── the layout (native px) ───────────────────────────
# (num, piece, (x, y, w, h), tiling, role). The face sits directly under the ceiling, touching it, so the two are
# drawn as one wall and the cap joins the ceiling's bottom.
def layout(water: bool) -> list[tuple]:
    p = [(1, "ceiling", (16, 16, 192, 192), "xy", "texture"),
         (2, "face", (16, 208, 192, 96), "x", "texture"),
         (3, "floor", (232, 16, 192, 192), "xy", "texture"),
         (4, "ground2", (448, 16, 192, 192), "xy", "texture")]
    n = 5
    if water:
        p.append((5, "water", (664, 16, 192, 192), "xy", "texture"))
        n = 6
    p += [(n, "rubble_a", (232, 344, 48, 48), "-", "overlay"),
          (n + 1, "rubble_b", (304, 344, 48, 48), "-", "overlay"),
          (n + 2, "rubble_c", (376, 344, 96, 48), "-", "overlay")]
    return p


# ─────────────────────────── 1: layout guide ───────────────────────────
def arrow(d, x0, y0, x1, y1, col=(255, 255, 255), w=3, head=10):
    d.line([(x0, y0), (x1, y1)], fill=col, width=w)
    for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x0, y0)):
        ang = math.atan2(ay - by, ax - bx)
        d.polygon([(ax, ay), (ax - head * math.cos(ang - 0.5), ay - head * math.sin(ang - 0.5)),
                   (ax - head * math.cos(ang + 0.5), ay - head * math.sin(ang + 0.5))], fill=col)


def dashed(d, x0, y0, x1, y1, col, dash=8, w=2):
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(2, int(L // dash))
    for i in range(0, n, 2):
        a, b = i / n, min(1, (i + 1) / n)
        d.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], fill=col, width=w)


def tag(d, x, y, text, f, fg=(0, 0, 0), bg=(255, 255, 255)):
    bb = d.textbbox((0, 0), text, font=f)
    d.rectangle([x, y, x + bb[2] - bb[0] + 6, y + bb[3] - bb[1] + 6], fill=bg)
    d.text((x + 3 - bb[0], y + 3 - bb[1]), text, font=f, fill=fg)


def guide(pieces: list[tuple], title: str) -> Image.Image:
    im = Image.new("RGB", (1536, 1024), MAG)
    d = ImageDraw.Draw(im)
    fn, fl = font(22, True), font(18, True)
    a = (255, 255, 255)
    for num, name, (x, y, w, h), tiling, role in pieces:
        gx, gy, gw, gh = g(x), g(y), g(w), g(h)
        fill = {"ceiling": (110, 110, 122), "face": (160, 160, 172)}.get(name, (188, 188, 198))
        if role == "texture":
            d.rectangle([gx, gy, gx + gw - 1, gy + gh - 1], fill=fill)
        d.rectangle([gx, gy, gx + gw - 1, gy + gh - 1], outline=(255, 255, 255), width=2)
        tag(d, gx + 6, gy + 6, str(num), fn)
        label = {"ground2": "ground 2", "rubble_a": "rubble", "rubble_b": "rubble", "rubble_c": "rubble"}.get(name, name)
        if name == "face":
            fy = gy
            dashed(d, gx, fy + g(8), gx + gw, fy + g(8), (255, 255, 255))     # cap
            dashed(d, gx, fy + g(88), gx + gw, fy + g(88), (255, 255, 255))   # foot
            dashed(d, gx, fy + g(56), gx + gw, fy + g(56), (255, 255, 0))     # the 1-row cut
            tag(d, gx + gw + 8, fy + g(2), "cap", font(15, True), bg=(255, 255, 255))
            tag(d, gx + gw + 8, fy + g(52), "1-row cut", font(15, True), bg=(255, 255, 0))
            tag(d, gx + gw + 8, fy + g(84), "foot", font(15, True), bg=(255, 255, 255))
            arrow(d, gx + 8, gy + gh + 22, gx + gw - 8, gy + gh + 22, a)
            tag(d, gx, gy + gh + 36, f"{num} {label}", fl, fg=(255, 255, 255), bg=(90, 0, 90))
            continue
        if name == "ceiling":
            arrow(d, gx + 8, gy - 12 if gy > 20 else 10, gx + gw - 8, gy - 12 if gy > 20 else 10, a)
            arrow(d, gx - 14, gy + 8, gx - 14, gy + gh - 8, a)
            tag(d, gx + 6, gy + gh - 34, f"{num} {label}", fl, fg=(255, 255, 255), bg=(90, 0, 90))
            continue
        if "x" in tiling:
            arrow(d, gx + 8, 10, gx + gw - 8, 10, a)
        if "y" in tiling:
            arrow(d, gx + gw + 13, gy + 8, gx + gw + 13, gy + gh - 8, a)
        if role == "texture":
            tag(d, gx + 6, gy + gh - 34, f"{num} {label}", fl, fg=(255, 255, 255), bg=(90, 0, 90))
        else:
            tag(d, gx, gy + gh + 8, f"{num} {label}", fl, fg=(255, 255, 255), bg=(90, 0, 90))
    d.text((g(560), g(470)), title, font=font(18, True), fill=(255, 255, 255))
    return im


# ─────────────────────────── 2: assembled mockup (flat plan) ───────────────────────────
MOCK = ["WWWWWWWWWWWW",
        "WFFFFFWWWWWW",
        "WFFFFFFFFFFW",
        "W-%--_FFFFFW",
        "W----_~~~~-W",
        "W-WW-_~~~~-W",
        "W-FF-_~~~~-W",
        "W-FF-_-----W",
        "W----______W",
        "WWWWWWWWWWWW"]
COL = {"ceiling": (66, 66, 92), "face_u": (168, 128, 98), "face_l": (146, 108, 82), "cap": (110, 78, 58),
       "foot": (88, 66, 50), "floor": (208, 204, 178), "ground2": (220, 180, 112), "water": (58, 108, 190),
       "rubble": (120, 120, 120)}


def mockup(water: bool, nums: dict[str, int], title: str) -> Image.Image:
    grid = [r if water else r.replace("~", "-") for r in MOCK]
    C, ox, oy = 80, 32, 112
    k = C / 48.0
    H, Wd = len(grid), len(grid[0])
    im = Image.new("RGB", (1536, 1024), (24, 24, 30))
    d = ImageDraw.Draw(im)
    d.text((32, 24), title, font=font(26, True), fill=(255, 255, 255))
    d.text((32, 62), "A flat plan of a small room built from the set (one square = one game cell). Draw only the "
           "numbered pieces; the game itself adds every edge on the dashed lines.", font=font(15), fill=(220, 220, 220))
    ch = lambda x, y: grid[y][x] if 0 <= x < Wd and 0 <= y < H else "W"          # noqa: E731
    placed = {}
    for y in range(H):
        for x in range(Wd):
            px, py = ox + x * C, oy + y * C
            c = grid[y][x]
            key = {"W": "ceiling", "_": "ground2", "~": "water"}.get(c, "floor")
            if c == "F":
                top, bot = ch(x, y - 1) != "F", ch(x, y + 1) != "F"
                d.rectangle([px, py, px + C - 1, py + C - 1], fill=COL["face_u" if top and not bot else "face_l"])
                if top:
                    d.rectangle([px, py, px + C - 1, py + int(8 * k)], fill=COL["cap"])
                if bot:
                    d.rectangle([px, py + C - int(8 * k), px + C - 1, py + C - 1], fill=COL["foot"])
                placed.setdefault(nums["face"], (px + C // 2, py + C // 2))
                continue
            d.rectangle([px, py, px + C - 1, py + C - 1], fill=COL[key])
            if key in nums:
                placed.setdefault(nums[key], (px + C // 2, py + C // 2))
            if c == "%":
                d.ellipse([px + 14, py + 22, px + C - 12, py + C - 14], fill=COL["rubble"], outline=(0, 0, 0))
                placed.setdefault(nums["rubble_a"], (px + C // 2, py + C // 2))
    # the lines where the game adds an edge (every boundary between two different pieces)
    cls = lambda c: {"%": "-"}.get(c, c)                                     # noqa: E731
    for y in range(H):
        for x in range(Wd):
            px, py = ox + x * C, oy + y * C
            if x + 1 < Wd and cls(grid[y][x]) != cls(grid[y][x + 1]):
                dashed(d, px + C, py, px + C, py + C, (255, 255, 255))
            if y + 1 < H and cls(grid[y][x]) != cls(grid[y + 1][x]) and not (grid[y][x] == "W" and grid[y + 1][x] == "F"):
                dashed(d, px, py + C, px + C, py + C, (255, 255, 255))
    for x in range(Wd + 1):
        d.line([ox + x * C, oy, ox + x * C, oy + H * C], fill=(0, 0, 0), width=1)
    for y in range(H + 1):
        d.line([ox, oy + y * C, ox + Wd * C, oy + y * C], fill=(0, 0, 0), width=1)
    for num, (cx, cy) in placed.items():
        tag(d, cx - 10, cy - 11, str(num), font(17, True))
    lx, ly = 1010, 112
    d.text((lx, ly - 30), "Legend (guide piece numbers)", font=font(17, True), fill=(255, 255, 255))
    rows = [("ceiling", f"{nums['ceiling']} ceiling (wall top, from above)"),
            ("face_u", f"{nums['face']} face, upper row (cap on top)"),
            ("face_l", f"{nums['face']} face, lower row (foot below)"),
            ("floor", f"{nums['floor']} floor"), ("ground2", f"{nums['ground2']} ground 2")]
    if water:
        rows.append(("water", f"{nums['water']} water"))
    rows.append(("rubble", f"{nums['rubble_a']}-{nums['rubble_c']} rubble on the floor"))
    for i, (key, text) in enumerate(rows):
        yy = ly + i * 36
        d.rectangle([lx, yy, lx + 26, yy + 26], fill=COL[key], outline=(0, 0, 0))
        d.text((lx + 36, yy + 3), text, font=font(16), fill=(235, 235, 235))
    notes = ["White dashes: the game draws these edges itself",
             "(wall-top rims, face ends, the ground-2 blend,",
             "the shore, the wall foot in water). Do not draw",
             "edges: keep each piece an even, seamless texture.",
             "",
             "The ceiling's bottom meets the face's cap;",
             "the face's foot meets the floor. The left faces",
             "end one row higher than the right ones: their",
             "courses still line up (the 48 px repeat)."]
    for i, t in enumerate(notes):
        d.text((lx, ly + len(rows) * 36 + 24 + i * 22), t, font=font(15), fill=(255, 230, 150))
    return im


# ─────────────────────────── 3: style reference ───────────────────────────
def crop_render(sheet: str, piece: str) -> Image.Image:
    x, y, w, h = next(b["box"] for b in GUIDES[sheet]["boxes"] if b["piece"] == piece)
    return Image.open(REN / f"{sheet}.png").convert("RGB").crop((x, y, x + w, y + h))


def style_ref(items: list[tuple[str, str]]) -> Image.Image:
    ims = []
    for src, piece in items:
        im = Image.open(CS1 / f"{piece}.png").convert("RGB") if src == "cs1" else crop_render(src, piece)
        if src == "cs1":
            im = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
        ims.append(im)
    out = Image.new("RGB", (1536, 1024), MAG)
    sc = min((1536 - 80 * (len(ims) + 1)) / sum(i.width for i in ims), 700 / max(i.height for i in ims))
    x = 80
    for im in ims:
        w, h = max(1, int(im.width * sc)), max(1, int(im.height * sc))
        out.paste(im.resize((w, h), Image.NEAREST), (x, (1024 - h) // 2))
        x += w + 80
    return out


# ─────────────────────────── the place types ───────────────────────────
TYPES = [
    {"n": "01", "id": "barrow", "title": "the Elfheim Royal Barrow (an elven royal tomb under the graveyard)",
     "maps": "elf-royal-barrow-b1, -b2, -b3", "water": False, "g2_char": "+",
     "palette": "Cold pale moonstone greys and blue-greys, dark moss green, a little silver. The halls are dark, so the "
                "darkest values are deep blue-black",
     "ceiling": "the tops of the barrow's thick walls seen from directly above: dark blue-black packed earth and old "
                "turf over buried moonstone capstones, with a few pale root threads. Clearly darker than the floor, "
                "evenly textured, no single big feature",
     "rim": "the walls' top edge: the moonstone capstones' edge, a 2-px pale highlight on the north and west rims and a "
            "darker edge on the east rim (light from the top left)",
     "face": "dressed pale moonstone blocks in even courses, fine pale roots creeping down through the joints, a fringe "
             "of hanging roots and ivy along the very top (the cap) and a darker worn plinth course at the foot. Match "
             "the masonry of the king's door and the lamp-seam wall in the style reference (same block size, colours "
             "and outline), because those pieces sit on this face",
     "floor": "large, well fitted pale moonstone flagstones with dark-green moss in the joints and a faint leaf pattern "
              "worn into a few flags",
     "g2": "the processional", "g2_desc": "the royal processional: long polished moonstone slabs laid end to end, a "
     "shade brighter than the floor, with one thin inlaid silver-leaf line along each slab",
     "edge2": "a low kerb of small carved leaf stones along the processional's edge, moss in its joint with the floor",
     "rubble": "fallen moonstone blocks and chips with a curl of ivy",
     "refs": [("s2_barrow_pairs", "king_door_closed"), ("s2_barrow_pairs", "lamp_seam_closed"),
              ("s5_elven_props", "elven_sarcophagus")]},
    {"n": "02", "id": "grove", "title": "the Moonwell grove (a birch wood round a ring of moon stones, open sky)",
     "maps": "elf-moonwell", "water": True, "g2_char": "_",
     "palette": "Cool pale greens, white birch bark with black marks, soft grey stone, deep blue-green shade. It is "
                "daylight, so brighter than the caves",
     "ceiling": "the birch wood's canopy seen from directly above: a dense mass of small pale-green leaf crowns with "
                "glimpses of white branches and dark gaps; cooler and paler than a normal forest",
     "rim": "the canopy's outer edge: leaf clumps rounding over, lit on the north and west rims, in shade on the east "
            "rim",
     "face": "the wall of the dense birch wood seen from the front: white birch trunks with black bark marks standing "
             "close, dark shade between them. The canopy's leaves hang down over the top (the cap), so the face "
             "continues the canopy above it with no line; ferns and moss at the foot melt into the grove floor",
     "floor": "short moss and clover with a few fallen birch leaves and small white flowers",
     "g2": "the old path", "g2_desc": "the old path of the grove circle: worn pale grey flagstones of the same stone "
     "as the standing stones, set loosely, moss in the cracks",
     "edge2": "moss and clover creeping over the flagstones' edges, with a few small loose stones",
     "water": "a still, dark blue-green woodland pool, almost black in the middle, with faint pale reflections; no "
              "waves, no foam",
     "bank": "a soft mossy turf lip overhanging the water, a few reeds; a 3 to 5 px dark shadow on the water under the "
             "north and west banks, a thin pale wet line along the south and east banks",
     "face_water": "the wood's foot standing in the pool: roots and ferns dipping into the water, a dark wet line and "
                   "one thin ripple",
     "rubble": "fallen birch branches and a few mossy stones",
     "refs": [("s3_moonwell_pairs", "moonstep_plain"), ("s5_elven_props", "birch_tree"),
              ("s5_elven_props", "fallen_watchstone")]},
    {"n": "03", "id": "well_cave", "title": "the Moonwell cave (a limestone cave with a still black lake, under the "
     "moon well)", "maps": "elf-moonwell-b1", "water": True, "g2_char": "_",
     "palette": "Pale blue-grey limestone, cool cyan highlights, deep blue-black shadows; the lake is very dark",
     "ceiling": "the cave rock seen from directly above: dark blue-black limestone with faint pale mineral glints and "
                "slightly lighter cracks",
     "rim": "the rock's top edge: a rounded limestone lip, pale on the north and west rims, darker on the east rim",
     "face": "pale blue-grey limestone in smooth rounded bulges with flowstone ridges running down it and a faint blue "
             "sheen. DRY stone: no falling or flowing water, no waterfalls, no streams (the only water is the lake on "
             "the floor). The cap is a rough rock lip in shadow under the ceiling; the foot is a darker damp line",
     "floor": "a pale blue-grey limestone floor, smooth and slightly damp, with shallow cracks and a few darker damp "
              "patches; no puddles and nothing that shines like water",
     "g2": "the stepping stones", "g2_desc": "a causeway of flat, pale moonstone slabs set in the cave floor, worn "
     "smooth, with dark joints",
     "edge2": "the slabs' chipped edges with fine grit and dark damp lines where they meet the limestone",
     "water": "the still black-blue underground lake, the same water as inside the moon well: very dark blue, a few "
              "small cyan glints; no waves, no foam, no flow",
     "bank": "a pale limestone lip with a dark wet line just above the water; a 3 to 5 px dark shadow on the water "
             "under the north and west shores; a 1-px cyan glint along the south and east shores",
     "face_water": "the cave wall's foot standing in the lake: a dark wet band on the rock and one thin cyan ripple "
                   "line on the water",
     "rubble": "broken limestone and a stalagmite stump",
     "refs": [("s3_moonwell_pairs", "moonwell_sealed"), ("s5_elven_props", "moon_pool"),
              ("s3_moonwell_pairs", "moonwell_open")]},
    {"n": "04", "id": "thicket", "title": "the Webwood (a dark wood choked with spider webs)", "maps": "elf-webwood",
     "water": False, "g2_char": "_",
     "palette": "Near-black greens and browns, grey-white web, a little pale fungus",
     "ceiling": "the Webwood's canopy seen from directly above: a dense mass of very dark green-black leaves and "
                "twisted branches, sheeted with grey web",
     "rim": "the canopy's edge: dark leaf clumps and web rounding over, lit on the north and west rims, in shade on "
            "the east rim",
     "face": "black, twisted trunks standing close, hung with web. The canopy's dark leaves and sagging web hang over "
             "the top (the cap), so the face continues the canopy above with no line; roots and leaf litter at the foot",
     "floor": "dark brown leaf litter over roots, a few grey web threads lying on it and small pale fungi",
     "g2": "the woodcutters' track", "g2_desc": "the woodcutters' track: trodden bare earth, a shade lighter and warmer "
     "than the litter, with faint cart ruts and a few chips of wood",
     "edge2": "leaf litter, twigs and thin roots spilling over the track's edge",
     "rubble": "fallen branches and a webbed log end",
     "refs": [("s6_webwood_props", "great_oak"), ("s6_webwood_props", "woodcutter_tent"),
              ("s4_webwood_pairs", "great_web_whole")]},
    {"n": "05", "id": "hollow", "title": "the hollow under the great oak (Webwood B1: earth, roots and living wood)",
     "maps": "elf-webwood-b1", "water": False, "g2_char": "_",
     "palette": "Warm dark browns, pale heartwood tan, grey-white silk",
     "ceiling": "the root mass above the hollow seen from directly above: a dense dark tangle of roots and earth",
     "rim": "the root mass's edge: roots curling over, lit on the north and west rims, darker on the east rim",
     "face": "the living wood inside the great oak: curving wood grain and roots in warm browns, cracks and small "
             "knots spread evenly (no single big knot or hole). The cap is a dark overhang of roots; at the foot the "
             "roots go into the floor",
     "floor": "packed dark earth laced with thick roots, a little pale wood dust and a few silk threads",
     "g2": "the silk floor", "g2_desc": "ground carpeted with old grey spider silk and threads (the brood's floor)",
     "edge2": "torn ends of silk and threads straggling over the earth",
     "rubble": "splintered wood, root stubs and a few small bones",
     "refs": [("s6_webwood_props", "root_steps_down"), ("s6_webwood_props", "brood_nest"),
              ("s4_webwood_pairs", "great_web_burned")]},
    {"n": "06", "id": "cavern", "title": "the Gloam Caverns (dark bat caves under the cliff by the Western Keep)",
     "maps": "elf-gloam-b1, -b2, -b3", "water": True, "g2_char": "+",
     "palette": "Dark violet-greys and pale bone-white guano. Very dark",
     "ceiling": "the cave rock seen from directly above: very dark violet-grey rock with faint cracks",
     "rim": "the rock's top edge: a ragged lip, pale violet on the north and west rims, darker on the east rim",
     "face": "dark violet-grey limestone, rough and broken (natural rock, not masonry or blocks), with pale flowstone "
             "streaks and a few pale bat stains spread evenly. The cap is a ragged rock lip in shadow under the "
             "ceiling; the foot is scree and guano against the floor. Match the rock of the rope ladder and the shaft "
             "marker in the style reference",
     "floor": "dark grey-violet cave rock dusted with pale guano and a few loose stones; even detail, with no diagonal "
              "stripes or bands",
     "g2": "the guano trail", "g2_desc": "a worn trail of paler crusted guano and grit",
     "edge2": "the guano crust breaking up into flecks and pebbles over the rock",
     "water": "a still black-violet underground pool with a few pale glints; no waves, no foam",
     "bank": "a ragged violet rock lip with a dark wet line; a 3 to 5 px dark shadow on the water under the north and "
             "west shores; a 1-px pale glint along the south and east shores",
     "face_water": "the cave wall's foot standing in the pool: a dark wet band and one thin pale ripple",
     "rubble": "fallen rock and a small pale guano heap",
     "refs": [("s7_gloam_props", "shaft_great"), ("s7_gloam_props", "rope_ladder"),
              ("s7_gloam_props", "shaft_marker")]},
    {"n": "07", "id": "sea_cave", "title": "a sea cave (A1: the smugglers' cove and the lighthouse grotto)",
     "maps": "a1-cove-b1, a1-cove-b2, a1-lighthouse-grotto", "water": True, "g2_char": "_",
     "palette": "Warm wet browns and slate, teal sea water, white foam, a little kelp green",
     "ceiling": "the sea cave's rock seen from directly above: dark brown-black rock with a few barnacle specks",
     "rim": "the rock's top edge: a rough wet lip, lit on the north and west rims, darker on the east rim",
     "face": "wet brown sea rock in rough strata with barnacles and small limpets, dark kelp and weed at the foot; the "
             "cap is a rough lip in shadow under the ceiling",
     "floor": "a cave floor of rounded pebbles and shingle (the look of the approved cave floor the game uses now)",
     "g2": "the wet sand", "g2_desc": "packed wet sand with small shells and ripple marks",
     "edge2": "pebbles and strands of weed scattered over the sand's edge",
     "water": "sea water inside the cave: deep teal with gentle swell lines; a little foam is fine here",
     "bank": "a pebbled shore with a 2-px broken white foam line; a 3 to 5 px dark shadow on the water under the north "
             "and west shores",
     "face_water": "the rock's foot in the sea: weed, a dark wet band and a broken foam line",
     "rubble": "fallen rock with weed, and a broken crate plank",
     "refs": [("cs1", "cove_cave_mouth"), ("cs1", "smuggler_crates"), ("cs1", "fishing_net_coil")]},
    {"n": "08", "id": "den", "title": "a beast den (A1: the Howling Hollow, a wolf den in a forest hollow)",
     "maps": "a1-howling-hollow, a1-howling-hollow-b1", "water": False, "g2_char": "+",
     "palette": "Dark forest greens, earthy browns, bone white",
     "ceiling": "the forest above the hollow seen from directly above: a dense dark-green canopy of leaf clumps, darker "
                "than the world map's forest",
     "rim": "the canopy's edge: leaf clumps rounding over, lit on the north and west rims, in shade on the east rim",
     "face": "an earth bank seen from the front: dark soil with roots and stones, tree trunks and roots growing out of "
             "it. The canopy's leaves hang over the top (the cap), so the face continues the canopy with no line; "
             "loose earth at the foot",
     "floor": "trodden dirt with small stones and twigs",
     "g2": "the bedding", "g2_desc": "the wolves' bedding: trampled dry grass and straw with a few gnawed bones",
     "edge2": "loose straw and grass wisps scattered over the dirt",
     "rubble": "stones and bones",
     "refs": [("cs1", "den_mouth"), ("cs1", "hanging_bones")]},
]



# The code-edge parameters of each set (README "Edges in code"): `kerb` (ground 2 is paved: a raised lit / shaded
# rim on its blend edge), `foam` (glint on still water, surf on the sea), `soft` (ground 2 is loose: a wider, more
# ragged blend).
EDGE = {"barrow": {"kerb": True, "soft": False}, "grove": {"kerb": True, "soft": False, "foam": "glint"},
        "well_cave": {"kerb": True, "soft": False, "foam": "glint"}, "thicket": {"kerb": False, "soft": True},
        "hollow": {"kerb": False, "soft": True}, "cavern": {"kerb": False, "soft": True, "foam": "glint"},
        "sea_cave": {"kerb": False, "soft": True, "foam": "surf"}, "den": {"kerb": False, "soft": True}}


def prompt(t: dict, pieces: list[tuple]) -> str:
    num = {p[1]: p[0] for p in pieces}
    L = ["Pixel art game texture set, SNES 16-bit JRPG style (like Final Fantasy VI dungeons), top-down 3/4 field "
         "view. 15-bit colour, flat colour ramps of 3 to 6 steps, no gradients, no blur, no anti-aliasing, light from "
         "the top left. True hand-made pixel art: deliberate hand-placed pixels, clean readable clusters and one small "
         "palette shared by every piece, as a SNES background artist would draw it. It must NOT look like a pixelated "
         "photo, a downscaled 3D render or a filtered painting.",
         "",
         f"This is ONE matched texture set for one place: {t['title']}. {t['palette']}. Draw every piece together on "
         "one sheet, in one palette and one lighting, so that in the game they sit side by side as one place.",
         "",
         "Attached images:",
         "1. 1_layout_guide.png: numbered boxes on magenta. Draw piece N inside box N, filling its box exactly, edge to "
         "edge. The white arrows outside a box say how it repeats in the game: a left-right arrow means its left and "
         "right edges must join with no seam; an up-down arrow means its top and bottom edges must join with no seam.",
         "2. 2_assembled_mockup.png: a flat plan of a small room built from these pieces, to show which piece lies "
         "next to which. It is only a diagram: do not copy its flat colours, numbers or lines.",
         "3. 3_style_reference.png: props already drawn for this place. Match their palette, outline weight and pixel "
         "scale.",
         "",
         "Make ONE image, landscape 1536 x 1024, laid out exactly like the guide. Do NOT draw the guide's boxes, "
         "lines, numbers, arrows or labels, and no text or letters anywhere. Everything outside the boxes is flat "
         "magenta (#FF00FF); never use magenta inside a piece.",
         "",
         "Do not draw any edges, borders, rims, shores or transitions: the game adds those itself where two pieces "
         "meet. Each texture is an even, seamless surface with no single standout feature that would show as a "
         "repeat, and no darker or lighter band along its sides.",
         "",
         "The pieces:",
         f"- {num['ceiling']} ceiling: {t['ceiling']}. Seamless both ways.",
         f"- {num['face']} wall face, two cells tall, seen from the front, directly under the ceiling and touching it: "
         f"{t['face']}. Seamless left to right (it does not repeat up and down). Its top 8 px (the cap, above the "
         "upper white dashed line) is a lip or overhang that continues the ceiling's bottom edge with no line. Its "
         "bottom 8 px (the foot, below the lower white dashed line) meets the floor. Between them every horizontal "
         "feature (course joints, ledges, bands) repeats every 48 px, or at 16 or 24 px, so a face one cell shorter, "
         "or one cell lower than its neighbour, still lines up. A face one cell tall is the cap followed by everything "
         "below the yellow dashed line, so the face must also look right with the band between the cap and the yellow "
         "line taken out.",
         f"- {num['floor']} floor: {t['floor']}. Seamless both ways.",
         f"- {num['ground2']} ground 2, {t['g2']}: {t['g2_desc']}. Seamless both ways. It lies beside the floor, so "
         "keep it close to the floor in lighting and contrast."]
    if t["water"]:
        L.append(f"- {num['water']} water: {t['water']}. Seamless both ways.")
    L.append(f"- {num['rubble_a']}, {num['rubble_b']}, {num['rubble_c']} rubble: {t['rubble']}. Three small loose "
             "heaps standing alone on magenta (magenta all round them), laid over the floor in the game. Low and flat, "
             "outlined, no shadow beyond the outline.")
    if t["id"] == "well_cave":
        L += ["", "Important: the wall face is DRY stone. No falling or flowing water, no waterfalls, no streams on it. "
              "The only water in this place is the still lake (piece 5)."]
    L += ["", "All pieces share one palette: the face is made of the same stone or wood as the ceiling, the floor and "
          "ground 2 have the same light" + (", and the water reflects the same colours" if t["water"] else "")
          + ". Keep the light from the top left in every piece."]
    return "\n".join(L) + "\n"


def main():
    (OUT / "packs").mkdir(parents=True, exist_ok=True)
    (OUT / "renders").mkdir(exist_ok=True)
    index = {}
    for t in TYPES:
        pieces = layout(t["water"])
        folder = OUT / "packs" / f"{t['n']}_{t['id']}"
        folder.mkdir(parents=True, exist_ok=True)
        nums = {p[1]: p[0] for p in pieces}
        guide(pieces, f"{t['n']} {t['id']}: layout guide").save(folder / "1_layout_guide.png")
        mockup(t["water"], nums, f"{t['n']} {t['id']}: how the pieces lie").save(folder / "2_assembled_mockup.png")
        style_ref(t["refs"]).save(folder / "3_style_reference.png")
        (folder / "prompt.txt").write_text(prompt(t, pieces))
        (folder / "README.md").write_text(
            f"# {t['n']}_{t['id']}: the {t['id']} texture set ({len(pieces)} pieces)\n\n"
            f"Place type `{t['id']}`; maps: {t['maps']}.\n\n"
            "1. New ChatGPT chat.\n"
            "2. Attach the three PNGs in this folder, in order: `1_layout_guide.png`, `2_assembled_mockup.png`, "
            "`3_style_reference.png`.\n"
            "3. Paste the whole of `prompt.txt`.\n"
            f"4. Save the result as `~/temp/ff-game/cs2_texture_pack/renders/{t['n']}_{t['id']}.png`.\n"
            "5. If one piece is wrong, ask in the same chat to redraw only that piece (\"keep everything else exactly "
            "as it is\"), and save over the same file.\n\n"
            "Check before saving: the ceiling and the face read as one wall; the face, floor and ground 2 read as one "
            "place; no box lines, numbers or text; the rubble heaps stand on magenta.\n")
        recs = [{"n": n_, "piece": name, "material": f"cs2t_{t['id']}_{name}", "native": [x, y, w, h],
                 "guide": [g(x), g(y), g(x + w) - g(x), g(y + h) - g(y)], "size": [w, h], "tiling": tiling,
                 "role": role, **({"cap": [0, 8], "foot": [88, 96], "repeat": 48, "one_row": [[0, 8], [56, 96]]}
                                  if name == "face" else {})}
                for n_, name, (x, y, w, h), tiling, role in pieces]
        doc = {"pack": f"{t['n']}_{t['id']}", "place": t["id"], "maps": t["maps"], "render_size": [1536, 1024],
               "guide_px_per_native_px": S, "cell": 48, "water": t["water"], "ground2_char": t["g2_char"],
               "edges": EDGE[t["id"]], "pieces": recs}
        (folder / "layout.json").write_text(json.dumps(doc, indent=1) + "\n")
        index[doc["pack"]] = doc
        print(t["n"], t["id"], len(pieces))
    (OUT / "layout.json").write_text(json.dumps(index, indent=1) + "\n")


if __name__ == "__main__":
    main()
