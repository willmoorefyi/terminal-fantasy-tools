import sys; sys.path.insert(0, "/tmp/nw0")
import numpy as np, compose, render, spec, today
from PIL import Image
pr = sys.argv[1]
g, m = compose.compose(pr)
big = render.flat(g, m, px=8, grid=True)
x0, y0 = spec.A1((60, 66)); x1, y1 = spec.A1((146, 150))
big.crop((x0*8, y0*8, x1*8, y1*8)).save(f"/tmp/nw0/a1_{pr}.png")
tg = np.array([list(r) for r in today.ground()])
img = np.zeros(tg.shape + (3,), np.uint8)
for ch, c in render.COL.items(): img[tg == ch] = c
Image.fromarray(img).resize((192*8, 192*8), Image.NEAREST).crop((60*8, 66*8, 146*8, 150*8)).save("/tmp/nw0/a1_today.png")
