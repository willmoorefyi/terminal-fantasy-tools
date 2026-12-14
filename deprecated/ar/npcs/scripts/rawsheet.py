import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.load_default()
tags = sys.argv[2:]; out = sys.argv[1]
ims = []
for t in tags:
    im = Image.open(f'/tmp/ar-n/out/{t}.png').convert('RGB').resize((288, 576))
    c = Image.new('RGB', (288, 590), (30, 30, 30)); c.paste(im, (0, 14)); ImageDraw.Draw(c).text((2, 1), t, fill='white', font=F)
    ims.append(c)
n = len(ims); cols = min(n, 6); rows = (n + cols - 1) // cols
o = Image.new('RGB', (cols * 290, rows * 592), (0, 0, 0))
for i, c in enumerate(ims): o.paste(c, ((i % cols) * 290, (i // cols) * 592))
o.save(out)
