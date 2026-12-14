"""AR-W: today vs themed street mock-ups, compiled in memory from the real town source (scratch; writes nothing in
the repo). The themed kit = the map's kits plus the AR-W cells (<part>@<theme>, prefab and deco cells)."""
from __future__ import annotations

import copy
import sys
from pathlib import Path

REPO = Path("/Users/wlmmoor/personal/ff-game")
sys.path.insert(0, str(REPO / "assets-src" / "tools"))
sys.path.insert(0, str(REPO / "assets-src"))

import numpy as np  # noqa: E402
import yaml  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import build_map as BM  # noqa: E402

T = 48


def render(src: dict, extra: dict[str, Image.Image] | None = None) -> Image.Image:
    kit = BM.load_map_kit(src)
    for n, im in (extra or {}).items():
        kit.parts[n] = im.convert("RGBA"); kit.approved.add(n)
    c = BM.compile_map(src, kit, check_interiors=False)
    img = Image.fromarray(np.asarray(c.below)).convert("RGBA")
    img.alpha_composite(Image.fromarray(np.asarray(c.above)).convert("RGBA"))
    return img


def source(map_id: str) -> dict:
    return yaml.safe_load((REPO / "assets-src" / "maps" / f"{map_id}.yaml").read_text())


def themed(src: dict, theme: str, houses: str = "all", swap: dict | None = None, add: list | None = None,
           ground: dict | None = None) -> dict:
    """roof / wall = theme on every house (or the houses whose index is in `houses`); `swap`: house index ->
    {prefab, w, h, ...} replacing that house with a prefab of the same footprint; `add`: extra objects."""
    s = copy.deepcopy(src)
    hs = [o for o in s["objects"] if o["type"] == "house"]
    for i, o in enumerate(hs):
        if houses == "all" or i in houses:
            o["roof"] = o["wall"] = theme
    for i, p in (swap or {}).items():
        o = hs[i]
        o.clear(); o.update({"type": "prefab", **p})
    s["objects"] += add or []
    if ground:
        g = s["ground"].split("\n")
        for (x, y), ch in ground.items():
            g[y] = g[y][:x] + ch + g[y][x + 1:]
        s["ground"] = "\n".join(g)
    return s


def side_by_side(a: Image.Image, b: Image.Image, box, out: Path, labels=("today", "themed (AR-W)"), scale=1.0):
    x0, y0, x1, y1 = box
    ca = a.crop((x0 * T, y0 * T, (x1 + 1) * T, (y1 + 1) * T)); cb = b.crop((x0 * T, y0 * T, (x1 + 1) * T, (y1 + 1) * T))
    if scale != 1.0:
        ca = ca.resize((round(ca.width * scale), round(ca.height * scale)), Image.NEAREST)
        cb = cb.resize((round(cb.width * scale), round(cb.height * scale)), Image.NEAREST)
    W, H = ca.width, ca.height
    sheet = Image.new("RGBA", (W, 2 * H + 40), (20, 20, 28, 255))
    sheet.paste(ca, (0, 20)); sheet.paste(cb, (0, H + 40))
    d = ImageDraw.Draw(sheet)
    d.text((6, 4), labels[0], fill=(255, 255, 255, 255)); d.text((6, H + 24), labels[1], fill=(255, 255, 255, 255))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    return out


def houses_of(src: dict):
    return [(i, o["x"], o["y"], o["w"], o["h"], o.get("storeys", 1), o.get("name")) for i, o in
            enumerate(o for o in src["objects"] if o["type"] == "house")]
