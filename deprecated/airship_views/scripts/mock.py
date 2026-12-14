"""PA scratch: mock-ups of an airship sprite in the top-down field and in the Mode 7 flight view (FLIGHT preset)."""
from __future__ import annotations
import math
import numpy as np
from PIL import Image, ImageDraw

MAPS = '/Users/wlmmoor/personal/ff-game/assets/maps/ai/overworld'
ATLAS = None
FL = dict(h=6, theta=math.radians(18), f=1200, cx=960, cy=600, kappa=1 / 600, back=11.3)
SHIP_FOOT_Y = 750


def atlas():
    global ATLAS
    if ATLAS is None:
        ATLAS = np.asarray(Image.open(f'{MAPS}/mode7.png').convert('RGB'))
    return ATLAS


def mode7_bg(px, py):
    p = FL; A = atlas(); cp = A.shape[0] / 256
    W, H = 1920, 1080
    sy = np.arange(H) + 0.5; v = (sy - p['cy']) / p['f']
    c, sn = math.cos(p['theta']), math.sin(p['theta'])
    a = c - v * sn; b = sn + v * c
    disc = b * b - 2 * p['h'] * p['kappa'] * a * a
    ok = (b > 0) & (disc >= 0)
    s = np.where(ok, 2 * p['h'] / (b + np.sqrt(np.maximum(disc, 0))), np.nan)
    fwd = a * s
    sx = np.arange(W) + 0.5
    X = px + (sx[None] - p['cx']) * s[:, None] / p['f']
    Y = py + p['back'] - fwd[:, None]
    gx = np.clip((X * cp).astype(int), 0, A.shape[1] - 1); gy = np.clip((Y * cp).astype(int), 0, A.shape[0] - 1)
    img = A[gy, gx].astype(np.float32)
    # haze toward the horizon (fog sprite: alpha 0.6 -> 0 over 120 rows below the horizon)
    hz = np.argmax(ok)
    fog = np.clip(1 - (np.arange(H) - hz) / 120, 0, 1) * 0.6
    img = img * (1 - fog[:, None, None]) + np.array([200, 220, 240.]) * fog[:, None, None]
    sky = np.linspace(0, 1, H)[:, None, None]
    skyc = np.array([48, 112, 216.]) * (1 - sky * 1.6) + np.array([170, 205, 240.]) * sky * 1.6
    skyc = np.clip(skyc, 0, 255) * np.ones((1, W, 1))
    img = np.where(ok[:, None, None], img, skyc)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)), s


def cell_to_screen(px, py, x, y):
    p = FL
    d = py + p['back'] - y; l = x - px
    drop = p['h'] + p['kappa'] * d * d / 2
    c, sn = math.cos(p['theta']), math.sin(p['theta'])
    z = d * c + drop * sn
    return p['cx'] + p['f'] * l / z, p['cy'] + p['f'] * (drop * c - d * sn) / z, p['f'] / z


def mode7_mock(sprite: Image.Image, cell=(146.5, 140.5), anchor_x=0.5, k=2, label=None):
    bg, _ = mode7_bg(*cell)
    sx, sy, sc = cell_to_screen(cell[0], cell[1], cell[0], cell[1])
    d = ImageDraw.Draw(bg, 'RGBA')
    w = sprite.width * k * 0.6 * sc / 96 / 2 * 2
    d.ellipse([sx - 147 * 0.6 * sc / 96, sy - 8 * sc / 96, sx + 147 * 0.6 * sc / 96, sy + 8 * sc / 96], fill=(0, 0, 0, 77))
    sp = sprite.resize((sprite.width * k, sprite.height * k), Image.NEAREST)
    bg.paste(sp, (int(960 - anchor_x * sp.width), SHIP_FOOT_Y - sp.height), sp)
    if label:
        d.rectangle([20, 20, 20 + 11 * len(label), 50], fill=(0, 0, 80, 220)); d.text((28, 28), label, fill='white')
    return bg


def topdown_bg(cx, cy, cells_w=20, cells_h=11):
    """The field at 2x (96 px per cell) around cell (cx, cy), from the compiled below chunks (48 native px per cell)."""
    x0, y0 = cx - cells_w // 2, cy - cells_h // 2
    out = Image.new('RGB', (cells_w * 48, cells_h * 48))
    for cy_ in range(y0 // 16, (y0 + cells_h) // 16 + 1):
        for cx_ in range(x0 // 16, (x0 + cells_w) // 16 + 1):
            try:
                ch = Image.open(f'{MAPS}/below_{cy_}_{cx_}.png').convert('RGB')
            except FileNotFoundError:
                continue
            out.paste(ch, (cx_ * 768 - x0 * 48, cy_ * 768 - y0 * 48))
    return out, (x0, y0)


def topdown_mock(sprites, cell=(140, 160), anchors=None, gap=3):
    bg, (x0, y0) = topdown_bg(*cell)
    d = ImageDraw.Draw(bg, 'RGBA')
    x = 48 * 2
    for i, sp in enumerate(sprites):
        ax = (anchors or [0.5] * len(sprites))[i]
        foot = 48 * 7
        cxp = x + int(ax * sp.width)
        d.ellipse([cxp - sp.width * 0.3, foot + 14, cxp + sp.width * 0.3, foot + 22], fill=(0, 0, 0, 77))
        bg.paste(sp, (x, foot - 10 - sp.height), sp)
        x += sp.width + 48 * gap // 2
    return bg.resize((bg.width * 2, bg.height * 2), Image.NEAREST)
