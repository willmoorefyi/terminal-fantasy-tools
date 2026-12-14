import sys
from PIL import Image, ImageDraw
names = sys.argv[2:]; out = sys.argv[1]
h = 600
ims = []
for n in names:
    im = Image.open(n).convert('RGB'); im = im.resize((int(im.width * h / im.height), h))
    d = ImageDraw.Draw(im); d.rectangle([0, 0, 300, 18], fill='black'); d.text((4, 4), n.split('/')[-1], fill='yellow'); ims.append(im)
W = sum(i.width for i in ims) + 8 * len(ims)
s = Image.new('RGB', (W, h), (60, 60, 60)); x = 0
for i in ims: s.paste(i, (x, 0)); x += i.width + 8
s.save(out)
