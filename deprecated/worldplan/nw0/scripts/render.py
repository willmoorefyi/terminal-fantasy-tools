"""NW-0 scratch: flat-colour renders (4 px per cell, sites, chunk grid), side-by-sides, the preset panel."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from noise import N

COL = {"o": (32, 72, 150), ".": (104, 160, 76), "f": (46, 104, 54), "s": (218, 196, 136), "w": (88, 110, 78),
       "m": (124, 112, 100), "r": (70, 136, 214), "≈": (92, 150, 220), ",": (176, 146, 96), ":": (176, 146, 96),
       "=": (190, 170, 130), "t": (150, 162, 128), "n": (232, 236, 242)}
LABELS = {"cornelia": "Cornelia", "temple": "Temple", "a1_matoya": "Matoya", "a1_pravoka": "Pravoka",
          "north_shore": "bridge", "elf_keep": "W.Keep", "elf_elfheim": "Elfheim", "elf_marsh": "Marsh",
          "ert_dwarf": "Dwarves", "ert_melmond": "Melmond", "ert_earth_cave": "Earth Cave", "ert_giant": "Giant",
          "ert_sarda": "Sarda", "fir_crescent": "Crescent", "fir_volcano": "Gurgu", "fir_ice": "Ice",
          "fir_desert": "Hull", "ord_citadel": "Citadel", "ord_bahamut": "Bahamut", "wat_onrac": "Onrac",
          "wat_waterfall": "Waterfall", "wat_caravan": "Caravan", "wnd_gaia": "Gaia", "wnd_mirage": "Mirage",
          "wnd_lufenia": "Lufenia"}
A1_PINS = {"cornelia", "temple", "a1_matoya", "a1_pravoka", "north_shore"}


def font(sz):
    for f in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        try:
            return ImageFont.truetype(f, sz)
        except OSError:
            continue
    return ImageFont.load_default()


def flat(g, meta, px=4, grid=True, sites=True, shade=True):
    img = np.zeros((N, N, 3), np.uint8)
    for ch, c in COL.items():
        img[g == ch] = c
    if shade:
        sea = g == "o"
        land = ~sea
        near = land.copy()
        for _ in range(3):
            near = near | np.roll(near, 1, 0) | np.roll(near, -1, 0) | np.roll(near, 1, 1) | np.roll(near, -1, 1)
        img[sea & near] = (48, 98, 176)
    big = Image.fromarray(img).resize((N * px, N * px), Image.NEAREST)
    d = ImageDraw.Draw(big, "RGBA")
    if grid:
        for i in range(0, N + 1, 16):
            d.line([(i * px, 0), (i * px, N * px)], fill=(255, 255, 255, 60))
            d.line([(0, i * px), (N * px, i * px)], fill=(255, 255, 255, 60))
    if sites:
        f = font(max(10, 3 * px))
        for p in meta["bridge"]:
            d.rectangle([p[0] * px, p[1] * px, p[0] * px + px - 1, p[1] * px + px - 1], fill=(255, 200, 40, 255))
        for c in meta["canal"]:
            d.rectangle([c[0] * px, c[1] * px, c[0] * px + px - 1, c[1] * px + px - 1], fill=(255, 120, 0, 200))
        for dk in meta["docks"]:
            x, y = dk["x"] * px + px // 2, dk["y"] * px + px // 2
            d.rectangle([x - px, y - px, x + px, y + px], outline=(255, 255, 255, 255), width=2)
        for e, (x, y) in meta["entrances"].items():
            if e not in LABELS:
                x, y = x * px + px // 2, y * px + px // 2
                d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(255, 255, 255, 220))
                continue
            x, y = x * px + px // 2, y * px + px // 2
            col = (250, 210, 30) if e in A1_PINS else (200, 24, 24)
            r = max(3, int(1.3 * px))
            d.ellipse([x - r, y - r, x + r, y + r], fill=col + (255,), outline=(255, 255, 255, 255))
            d.text((x + r + 2, y - r - 2), LABELS[e], fill=(255, 255, 255), font=f, stroke_width=2, stroke_fill=(0, 0, 0))
    return big


def caption(img, lines, sz=22):
    f = font(sz)
    h = (sz + 6) * len(lines) + 10
    out = Image.new("RGB", (img.width, img.height + h), (20, 20, 28))
    out.paste(img, (0, h))
    d = ImageDraw.Draw(out)
    for i, t in enumerate(lines):
        d.text((10, 6 + i * (sz + 6)), t, fill=(240, 240, 240), font=f)
    return out


def fit(img, h):
    return img.resize((int(img.width * h / img.height), h), Image.LANCZOS)


def hstack(imgs, pad=12, bg=(20, 20, 28)):
    w = sum(i.width for i in imgs) + pad * (len(imgs) + 1)
    h = max(i.height for i in imgs) + 2 * pad
    out = Image.new("RGB", (w, h), bg)
    x = pad
    for i in imgs:
        out.paste(i, (x, pad))
        x += i.width + pad
    return out
