import sys, json; from PIL import Image, ImageDraw
from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # the tools repo root: python3 -I leaves it off sys.path
import tfconfig  # TF_WIP_DIR; run this tool from the game checkout (the relative paths below)
cls, names = sys.argv[1], sys.argv[2:]
d = f'assets-src/gen/approved/{cls}/hw/'; m = json.load(open(d+'battle.json')); im = Image.open(d+'battle.png').convert('RGBA')
cols = m['layout'][0]; s = 8; tiles = []
for n in names:
    i = m['poses'].index(n); c = im.crop((i%cols*80, i//cols*80, i%cols*80+80, i//cols*80+80))
    t = Image.new('RGBA', (80, 80), (255, 0, 255, 255)); t.alpha_composite(c); t = t.resize((640, 640), Image.NEAREST); dr = ImageDraw.Draw(t)
    for k in range(0, 80, 10): dr.line([k*s, 0, k*s, 640], fill=(0, 0, 0, 90)); dr.line([0, k*s, 640, k*s], fill=(0, 0, 0, 90)); dr.text((k*s+2, 2), str(k), fill=(0,0,0)); dr.text((2, k*s+2), str(k), fill=(0,0,0))
    g = m['grips'].get(n)
    if g and 'at' in g:
        x, y = g['at']; dr.ellipse([x*s-6, y*s-6, x*s+6, y*s+6], outline=(0, 255, 255), width=3); dr.text((x*s+8, y*s), f"{g['angle']}", fill=(255,255,0))
    dr.text((300, 620), n, fill=(0, 0, 0)); tiles.append(t)
out = Image.new('RGB', (640*len(tiles), 640)); [out.paste(t, (i*640, 0)) for i, t in enumerate(tiles)]
out.save(tfconfig.wip('hw', 'dbg', mkdir=True) / 'zoom.png')
