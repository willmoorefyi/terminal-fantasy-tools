"""shift.py <cls> <rev> <redrawn,keys>: per unchanged key, the (dx, dy) its cell moved vs the approved sheet at <rev>"""
import sys; sys.path.insert(0,'assets-src')
import numpy as np, json, subprocess, io
from PIL import Image
from gen import hero_hw as H
cls, rev, red = sys.argv[1], sys.argv[2], set(sys.argv[3].split(','))
f,i=H.cut(cls)
g=lambda p: subprocess.run(['git','show',f'{rev}:assets-src/gen/approved/{cls}/hw/{p}'],capture_output=True).stdout
old=np.asarray(Image.open(io.BytesIO(g('battle.png'))).convert('RGBA')); m=json.loads(g('battle.json'))
cc=m['layout'][0]; out={}
for n in m['poses']:
    if n in red or n not in f: continue
    j=m['poses'].index(n); o=old[(j//cc)*80:(j//cc+1)*80,(j%cc)*80:(j%cc+1)*80]; nw=f[n]
    best=None
    for dx in range(-12,13):
        for dy in range(-6,7):
            sh=np.roll(np.roll(o,dy,0),dx,1)
            if (sh==nw).all(): best=(dx,dy)
    out[n]=best
print(cls, out)
