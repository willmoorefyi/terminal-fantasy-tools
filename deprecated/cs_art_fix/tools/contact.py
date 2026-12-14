"""Contact sheets for ~/temp/ff-game/cs_art_fix (scratch tool).

  python3 -I contact.py sheet <job> <render> <natives_dir>    # sprite job: render + native cuts (2x) + pair diffs
  python3 -I contact.py tex <job> <render>                     # texture job: render + a room built from the pieces
                                                               # (global-phase tiling, 2-row faces) + 3x3 tiles
Writes ~/temp/ff-game/cs_art_fix/contact/<job>.png (and <job>_room.png for textures).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = Path.home() / "temp/ff-game/cs_art_fix"
F = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 18)
KEY = np.array((255, 0, 255))


def checker(w, h, a=(70, 70, 80), b=(95, 95, 105), s=8):
    y, x = np.mgrid[0:h, 0:w]
    c = ((x // s + y // s) % 2)[..., None]
    return Image.fromarray(np.where(c, np.array(a, np.uint8), np.array(b, np.uint8)).astype(np.uint8))


def sheet(job: str, render: str, nd: str) -> None:
    L = json.loads((OUT / "packs" / job / "layout.json").read_text())
    r = Image.open(render).convert("RGB")
    r = r.resize((768, int(768 * r.height / r.width)))
    tiles = []
    for b in L["boxes"]:
        p = Path(nd) / f"{b['piece']}.png"
        if p.exists():
            tiles.append((b["piece"], Image.open(p).convert("RGBA")))
        q = Path(nd) / f"diff_{b['piece']}.png"
        if q.exists():
            tiles.append((f"diff {b['piece']} (red = changed)", Image.open(q).convert("RGBA")))
    k = 3
    W = 768 + 40 + max(t.width * k for _, t in tiles) * 2 + 60
    H = max(r.height + 60, sum(t.height * k + 40 for _, t in tiles) + 60)
    out = Image.new("RGB", (W, H), (30, 30, 36))
    d = ImageDraw.Draw(out)
    d.text((10, 10), f"{job}: the render (left), its native cuts at {k}x on grey and on grass (right)", font=F,
           fill=(255, 255, 255))
    out.paste(r, (10, 50))
    y = 50
    x0 = 768 + 40
    for name, t in tiles:
        big = t.resize((t.width * k, t.height * k), Image.NEAREST)
        bg1 = checker(big.width, big.height)
        bg1.paste(big, (0, 0), big)
        bg2 = Image.new("RGB", big.size, (78, 122, 46))
        bg2.paste(big, (0, 0), big)
        out.paste(bg1, (x0, y))
        out.paste(bg2, (x0 + big.width + 20, y))
        d.text((x0, y + big.height + 4), name, font=F, fill=(255, 230, 150))
        y += big.height + 40
    out.save(OUT / "contact" / f"{job}.png")
    print(OUT / "contact" / f"{job}.png")


def native(im: np.ndarray, g, size, alpha=False):
    x, y, w, h = g
    k = w / size[0]
    out = np.zeros((size[1], size[0], 4), np.uint8)
    for j in range(size[1]):
        for i in range(size[0]):
            blk = im[int(y + j * k):max(int(y + (j + 1) * k), int(y + j * k) + 1),
                     int(x + i * k):max(int(x + (i + 1) * k), int(x + i * k) + 1)].reshape(-1, 3)
            bg = np.all(np.abs(blk - KEY) <= 60, axis=1)
            if alpha and bg.mean() >= 0.5:
                continue
            blk = blk[~bg] if (~bg).any() else blk
            v, c = np.unique(blk, axis=0, return_counts=True)
            out[j, i, :3] = v[c.argmax()]
            out[j, i, 3] = 255
    return out


ROOM = ["WWWWWWWWWWWWWW",
        "WFFFFFFWWWWWWW",
        "WFFFFFFFFFFFFW",
        "W---%--FFFFFFW",
        "W------_____-W",
        "W-WWW--_____-W",
        "W-FFF--__%__-W",
        "W-FFF---_____W",
        "W-----%______W",
        "WWWWWWWWWWWWWW"]


def tex(job: str, render: str) -> None:
    L = json.loads((OUT / "packs" / job / "layout.json").read_text())
    im = np.asarray(Image.open(render).convert("RGB")).astype(np.int32)
    s = im.shape[1] / L["render_size"][0]
    P = {}
    for p in L["pieces"]:
        g = [v * s for v in p["guide"]]
        P[p["piece"]] = native(im, g, p["size"], alpha=p["role"] == "overlay")
    T = 48
    H, Wd = len(ROOM), len(ROOM[0])
    room = np.zeros((H * T, Wd * T, 3), np.uint8)
    for y in range(H):
        for x in range(Wd):
            c = ROOM[y][x]
            if c == "F":                                  # anchored bottom-up from the run's foot
                yb = y
                while yb + 1 < H and ROOM[yb + 1][x] == "F":
                    yb += 1
                fy = 96 - (yb - y + 1) * T
                tile = P["face"][fy:fy + T, (x * T) % 192:(x * T) % 192 + T, :3]
            else:
                key = {"W": "ceiling", "_": "ground2"}.get(c, "floor")
                a = P[key]
                tile = a[(y * T) % 192:(y * T) % 192 + T, (x * T) % 192:(x * T) % 192 + T, :3]
            room[y * T:(y + 1) * T, x * T:(x + 1) * T] = tile
    img = Image.fromarray(room).convert("RGBA")
    n = 0
    for y in range(H):
        for x in range(Wd):
            if ROOM[y][x] == "%":
                dec = Image.fromarray(P[["rubble_a", "rubble_b", "rubble_c"][n % 3]])
                img.alpha_composite(dec, (x * T, y * T))
                n += 1
    img = img.convert("RGB").resize((img.width * 2, img.height * 2), Image.NEAREST)
    img.save(OUT / "contact" / f"{job}_room.png")
    r = Image.open(render).convert("RGB").resize((768, 512))
    tiles = []
    for name in ("ceiling", "floor", "ground2"):
        t = Image.fromarray(np.tile(P[name][..., :3], (3, 3, 1)))
        tiles.append((name, t))
    f = Image.fromarray(np.tile(P["face"][..., :3], (1, 3, 1)))
    W = 768 + 40 + 576 + 20
    out = Image.new("RGB", (max(W, img.width + 20), 512 + 80 + img.height + 40 + 3 * 600), (30, 30, 36))
    d = ImageDraw.Draw(out)
    d.text((10, 10), f"{job}: the render; the room built from its pieces (2x, the game's tiling, no code edges); "
           "each texture tiled 3x3", font=F, fill=(255, 255, 255))
    out.paste(r, (10, 40))
    x0 = 768 + 40
    out.paste(f, (x0, 40))
    d.text((x0, 40 + f.height + 4), "face tiled 3x", font=F, fill=(255, 230, 150))
    out.paste(img, (10, 600))
    y = 600 + img.height + 30
    for i, (name, t) in enumerate(tiles):
        out.paste(t, (10 + i * 600, y))
        d.text((10 + i * 600, y + t.height + 4), f"{name} 3x3", font=F, fill=(255, 230, 150))
    out = out.crop((0, 0, out.width, y + 576 + 40))
    out.save(OUT / "contact" / f"{job}.png")
    print(OUT / "contact" / f"{job}.png")


if __name__ == "__main__":
    if sys.argv[1] == "sheet":
        sheet(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        tex(sys.argv[2], sys.argv[3])
