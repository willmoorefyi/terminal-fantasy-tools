import sys
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.load_default(); out = sys.argv[1]; ims = []
for t in sys.argv[2:]:
    im = Image.open(f'/tmp/dw/out/{t}.png').convert('RGB'); im = im.resize((432, im.height * 432 // im.width))
    c = Image.new('RGB', (432, im.height + 14), (30, 30, 30)); c.paste(im, (0, 14)); ImageDraw.Draw(c).text((2, 1), t, fill='white', font=F); ims.append(c)
W = 4; rows = [ims[i:i + W] for i in range(0, len(ims), W)]
H = sum(max(c.height for c in r) + 2 for r in rows)
o = Image.new('RGB', (W * 434, H)); y = 0
for r in rows:
    for i, c in enumerate(r): o.paste(c, (i * 434, y))
    y += max(c.height for c in r) + 2
o.save(out)
