import sys
from PIL import Image
ims = [Image.open(p).convert('RGB') for p in sys.argv[2:]]
H = 400
ims = [i.resize((int(i.width * H / i.height), H)) for i in ims]
out = Image.new('RGB', (sum(i.width + 6 for i in ims), H), (40, 40, 40)); x = 0
for i in ims: out.paste(i, (x, 0)); x += i.width + 6
out.save(sys.argv[1])
