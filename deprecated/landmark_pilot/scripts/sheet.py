"""Review sheet: per landmark row(s) of candidates."""
import sys, json
sys.path.insert(0, '/Users/wlmmoor/personal/ff-game/assets-src'); sys.path.insert(0, '/tmp/lm-pilot')
from PIL import Image, ImageDraw, ImageFont
from tools import kit
from crops import world_crop
T = 48
SITE = {'volcano': (119, 149, 4, 0), 'windmill': (148, 11, 0, 3), 'cave_mouth': (105, 51, -2, 0), 'buried_hull': (142, 157, 4, 0)}
F = ImageFont.load_default()

def checker(w, h, s=8):
    im = Image.new('RGBA', (w, h), (200, 200, 200, 255)); d = ImageDraw.Draw(im)
    for y in range(0, h, s):
        for x in range(0, w, s):
            if (x // s + y // s) % 2: d.rectangle([x, y, x + s - 1, y + s - 1], fill=(160, 160, 160, 255))
    return im

def site(name, art):
    x, y, dx, dy = SITE[name]; w, h = kit.LANDMARKS[name][:2]
    X0, Y0, X1, Y1 = x - 2, y - 2, x + w + 2, y + h + 1
    a = world_crop(X0, Y0, X1, Y1)
    b = a.copy()
    b.paste(world_crop(x + dx, y + dy, x + dx + w, y + dy + h), ((x - X0) * T, (y - Y0) * T))
    b.alpha_composite(art, ((x - X0) * T, (y - Y0) * T))
    return a, b

def row(name, cands, label):
    """cands: list of (title, raw_path, cut_img or None, pix_img)"""
    tiles = []
    for title, raw, cut, px in cands:
        r = Image.open(raw).convert('RGBA'); 
        r = r.resize((int(r.width * 200 / r.height), 200)); stack = [r]
        if cut is not None:
            c = cut.resize(r.size); bg = checker(*c.size); bg.alpha_composite(c); stack.append(bg)
        st = Image.new('RGBA', (max(i.width for i in stack), sum(i.height + 4 for i in stack)), (28, 28, 34, 255)); yy = 0
        for i in stack: st.alpha_composite(i, (0, yy)); yy += i.height + 4
        col = [st]
        bg1 = checker(*px.size, 4); bg1.alpha_composite(px)
        bg2 = bg1.resize((px.width * 2, px.height * 2), Image.NEAREST)
        col += [bg1, bg2]
        a, b = site(name, px)
        col += [a.resize((a.width * 2, a.height * 2), Image.NEAREST), b.resize((b.width * 2, b.height * 2), Image.NEAREST)]
        tiles.append((title, col))
    return tiles

def build(rows, dst, scale=1.0):
    # rows: list of (heading, tiles); each tile column: images laid out horizontally with a title above
    blocks = []
    for heading, tiles in rows:
        for title, col in tiles:
            Wd = sum(i.width + 8 for i in col); Hd = max(i.height for i in col) + 18
            blk = Image.new('RGBA', (Wd, Hd), (28, 28, 34, 255)); d = ImageDraw.Draw(blk)
            d.text((4, 3), f"{heading}  |  {title}", fill=(255, 255, 255, 255), font=F)
            xx = 0
            for i in col: blk.alpha_composite(i, (xx, 16)); xx += i.width + 8
            blocks.append(blk)
    W = max(b.width for b in blocks); H = sum(b.height + 6 for b in blocks)
    out = Image.new('RGBA', (W, H), (12, 12, 16, 255)); yy = 0
    for b in blocks: out.alpha_composite(b, (0, yy)); yy += b.height + 6
    if scale != 1.0: out = out.resize((int(W * scale), int(H * scale)), Image.LANCZOS)
    out.convert('RGB').save(dst); return out.size
