"""msr_grid.py out.png cmp...: up to 4 cmp images in a 2x2 grid, 1800 wide, with the job name."""
import sys
from PIL import Image, ImageDraw
ims = [Image.open(p).convert("RGB") for p in sys.argv[2:]]
w = 900
ims = [i.resize((w, int(i.height * w / i.width)), Image.Resampling.LANCZOS) for i in ims]
h = max(i.height for i in ims)
out = Image.new("RGB", (2 * w + 10, 2 * h + 10), (255, 255, 255))
for n, (im, p) in enumerate(zip(ims, sys.argv[2:])):
    x, y = (n % 2) * (w + 10), (n // 2) * (h + 10)
    out.paste(im, (x, y)); ImageDraw.Draw(out).text((x + 4, y + h - 14), p.split("/")[-1], fill=(255, 255, 255))
out.save(sys.argv[1])
