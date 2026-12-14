"""AR-W: cut the town renders into 48 px kit cells (scratch; offline, no Bedrock).

    module(render, guide_kw, theme) -> (house image w*48 x h*48, {cell name: 48x48 RGBA})
    sprite(render, cells, **cut/pix) -> native icon (landmark_pix: flood cut, box resample, 15-bit k-means, outline)
    split(render, n) -> the n largest separate figures of a props sheet, as crops
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO = Path("/Users/wlmmoor/personal/ff-game")
sys.path.insert(0, str(REPO / "assets-src"))
sys.path.insert(0, "/tmp/ar-w")

import numpy as np  # noqa: E402
from PIL import Image, ImageFilter  # noqa: E402

from gen import landmark_pix as LP  # noqa: E402
from gen.pixelize import components, flood_bg, kmeans, snap15  # noqa: E402
import guides as G  # noqa: E402

T = 48


def quantize(rgb: np.ndarray, solid: np.ndarray, colors: int, seed: int = 0) -> np.ndarray:
    px = rgb[solid].astype(np.float32)
    rng = np.random.default_rng(seed)
    cent = snap15(kmeans(px[rng.choice(len(px), min(len(px), 20000), replace=False)], colors, seed=seed)).astype(np.float32)
    lab = ((px[:, None] - cent[None]) ** 2).sum(-1).argmin(1)
    out = np.zeros_like(rgb, dtype=np.uint8); out[solid] = cent[lab].astype(np.uint8)
    return out


def module(raw: Image.Image, guide_kw: dict, colors: int = 20, tol: int = 24, sharpen: float = 0.6):
    """The house render cropped at the guide's box and resampled to w x h cells of 48 px (box filter on the
    premultiplied figure), 15-bit k-means colours, binary alpha (no outline: the render draws its own ink)."""
    w, h = guide_kw.get("w", 5), guide_kw.get("h", 5)
    size, (bx0, by0, bx1, by1) = G.box(w, h)
    sx, sy = raw.width / size[0], raw.height / size[1]
    rgb = np.asarray(raw.convert("RGB"))
    fg = ~flood_bg(rgb, tol)
    box = (round(bx0 * sx), round(by0 * sy), round(bx1 * sx), round(by1 * sy))
    crop = np.dstack([rgb, fg * 255]).astype(np.uint8)[box[1]:box[3], box[0]:box[2]]
    pm = crop.astype(np.float32); pm[..., :3] *= pm[..., 3:4] / 255
    small = np.asarray(Image.fromarray(pm.astype(np.uint8), "RGBA").resize((w * T, h * T), Image.BOX)).astype(np.float32)
    a = small[..., 3]; col = np.where(a[..., None] > 0, small[..., :3] * 255 / np.maximum(a[..., None], 1), 0)
    if sharpen:
        col = np.asarray(Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).filter(
            ImageFilter.UnsharpMask(1, int(60 * sharpen), 2))).astype(np.float32)
    solid = a > 127
    q = quantize(col, solid, colors)
    im = Image.fromarray(np.dstack([q, solid * 255]).astype(np.uint8), "RGBA")
    return im


def cells_of(house: Image.Image, theme: str, roof_rows: int = 2, door: int = 2, w: int = 5) -> dict[str, Image.Image]:
    """The kit cells of a 5 x 5 two-storey house (rows: ridge, eave, up2, up, lo), named <part>@<theme> so the
    compiler's styled() picks them for roof=<theme> / wall=<theme> (build_map.styled checks name@style first)."""
    c = lambda col, row: house.crop((col * T, row * T, (col + 1) * T, (row + 1) * T))  # noqa: E731
    out = {}
    m = w // 2
    for row, rn in enumerate(["ridge", "eave"][:roof_rows]):
        out[f"roof_{rn}_l@{theme}"], out[f"roof_{rn}_m@{theme}"], out[f"roof_{rn}_r@{theme}"] = c(0, row), c(m, row), c(w - 1, row)
    up2, up, lo = roof_rows, roof_rows + 1, roof_rows + 2
    out[f"wall_up2_l@{theme}"], out[f"wall_up2_window@{theme}"], out[f"wall_up2_r@{theme}"] = c(0, up2), c(1, up2), c(w - 1, up2)
    out[f"wall_up_l@{theme}"], out[f"wall_up_window@{theme}"], out[f"wall_up_r@{theme}"] = c(0, up), c(1, up), c(w - 1, up)
    out[f"wall_door_top@{theme}"], out[f"wall_door_bottom@{theme}"] = c(door, up), c(door, lo)
    out[f"wall_lo_l@{theme}"], out[f"wall_lo_plain@{theme}"], out[f"wall_lo_r@{theme}"] = c(0, lo), c(1, lo), c(w - 1, lo)
    # plain upper wall: the window cell with its window painted over by the lo-row wall above its plinth
    plain = np.asarray(c(1, up)).copy(); lo_cell = np.asarray(c(1, lo))
    band = lo_cell[4:20]
    for y in range(4, 44, 16):
        n = min(16, 44 - y)
        plain[y:y + n] = band[:n]
    out[f"wall_up_plain@{theme}"] = Image.fromarray(plain)
    out[f"wall_up2_plain@{theme}"] = out[f"wall_up_plain@{theme}"]
    return out


def one_storey(house: Image.Image) -> Image.Image:
    """5 x 4: the 5 x 5 house without its up2 row (as the compiler assembles a 1-storey house)."""
    W = house.width
    out = Image.new("RGBA", (W, 4 * T))
    out.paste(house.crop((0, 0, W, 2 * T)), (0, 0))
    out.paste(house.crop((0, 3 * T, W, 5 * T)), (0, 2 * T))
    return out


def sprite(raw: Image.Image, cells: tuple[int, int], cut: dict | None = None, px: dict | None = None):
    rgb, fg = LP.cutout(raw, None, **({"rim": 4} | (cut or {})))
    im, fig = LP.pix(cells, rgb, fg, **({"fill": 0.95, "colors": 16} | (px or {})))
    return im


def split(raw: Image.Image, n: int, tol: int = 28, pad: int = 12, min_frac: float = 0.03) -> list[Image.Image]:
    """The n largest figures of a sheet (left to right), each cropped with white padding."""
    rgb = np.asarray(raw.convert("RGB"))
    fg = ~flood_bg(rgb, tol)
    k = 6
    small = np.asarray(Image.fromarray((fg * 255).astype(np.uint8)).resize((rgb.shape[1] // k, rgb.shape[0] // k), Image.BOX)) > 40
    small = np.asarray(Image.fromarray((small * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
    lab, cnt = components(small)
    sizes = sorted(((lab == i).sum(), i) for i in range(1, cnt + 1))[::-1]
    keep = [i for s, i in sizes[:n] if s >= min_frac * sizes[0][0]]
    boxes = []
    for i in keep:
        ys, xs = np.where(lab == i)
        boxes.append((xs.min() * k, ys.min() * k, (xs.max() + 1) * k, (ys.max() + 1) * k))
    boxes.sort()
    out = []
    for x0, y0, x1, y1 in boxes:
        x0, y0 = max(0, x0 - pad), max(0, y0 - pad)
        x1, y1 = min(rgb.shape[1], x1 + pad), min(rgb.shape[0], y1 + pad)
        crop = Image.new("RGB", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), "white")
        sub = rgb[y0:y1, x0:x1].copy()
        crop.paste(Image.fromarray(sub), (pad, pad))
        out.append(crop)
    return out


def seamless(tex: Image.Image, size: int = 96, colors: int = 16) -> Image.Image:
    """A wrapping size x size material swatch: resample, cross-fade the wrap with a half-offset copy, quantize."""
    a = np.asarray(tex.convert("RGB").resize((size, size), Image.BOX)).astype(np.float32)
    b = np.roll(np.roll(a, size // 2, 0), size // 2, 1)
    yy, xx = np.mgrid[0:size, 0:size]
    wy = np.minimum(yy, size - 1 - yy) / (size / 2); wx = np.minimum(xx, size - 1 - xx) / (size / 2)
    wgt = np.clip(np.minimum(wy, wx) * 2.2, 0, 1)[..., None]
    mix = a * wgt + b * (1 - wgt)
    q = quantize(mix, np.ones((size, size), bool), colors)
    return Image.fromarray(q, "RGB")


def x2(im: Image.Image) -> Image.Image:
    return im.resize((im.width * 2, im.height * 2), Image.NEAREST)
