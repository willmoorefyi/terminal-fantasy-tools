import sys; sys.path.insert(0,'assets-src')
from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # the tools repo root: python3 -I leaves it off sys.path
import tfconfig  # TF_WIP_DIR; run this tool from the game checkout (the relative paths below)
from gen import hero_hw as H
from PIL import Image, ImageDraw
import numpy as np
frames, info = H.cut('red_wizard')
print(info['errors'])
for n in ('victory','item'):
    f = frames[n]; im = Image.fromarray(f).convert('RGBA')
    bg = Image.new('RGBA', im.size, (255,0,255,255)); bg.alpha_composite(im)
    z = bg.resize((im.width*8, im.height*8), Image.NEAREST); d = ImageDraw.Draw(z)
    for i in range(0, im.width, 10): d.line([(i*8,0),(i*8,z.height)], fill=(0,255,0,255))
    for j in range(0, im.height, 10): d.line([(0,j*8),(z.width,j*8)], fill=(0,255,0,255))
    z.save(tfconfig.wip('hw', 'dbg', mkdir=True) / f'rw_{n}.png'); print(n, im.size)
