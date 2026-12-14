import json, sys
from PIL import Image, ImageDraw
from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # the tools repo root: python3 -I leaves it off sys.path
import tfconfig  # TF_WIP_DIR; run this tool from the game checkout (the relative paths below)
m = json.load(open('assets/sprites/weapons-ai.json')); pg = Image.open('assets/sprites/weapons-ai.png').convert('RGBA')
seen, tiles = set(), []
for wid, w in m['weapons'].items():
    if w['shape'] in seen: continue
    seen.add(w['shape'])
    fr = list(w['named'].items()) if 'named' in w else [(w['shape'], w['frames'][0])]
    for name, f in fr:
        x, y, ww, hh, gx, gy = f
        tiles.append((f"{w['shape']}:{name}" if 'named' in w else name, pg.crop((x, y, x+ww, y+hh)), gx, gy))
s = 6; W = 60*s; H = 40*s
out = Image.new('RGB', (W*4, (H+20)*((len(tiles)+3)//4)), (255, 0, 255)); d = ImageDraw.Draw(out)
for i, (n, im, gx, gy) in enumerate(tiles):
    ox, oy = (i % 4)*W, (i//4)*(H+20)
    big = im.resize((im.width*s, im.height*s), Image.NEAREST)
    out.paste(big, (ox + (W-big.width)//2, oy+20+(H-big.height)//2), big)
    d.text((ox+4, oy+4), f"{n} {im.width}x{im.height}", fill=(0, 0, 0))
out.save(tfconfig.wip('hw', 'weapons', mkdir=True) / 'shapes.png'); print(len(tiles))
