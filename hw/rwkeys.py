import sys; sys.path.insert(0,'assets-src')
from gen import hero_hw as H
from PIL import Image, ImageDraw
cls=sys.argv[1]; names=sys.argv[2].split(','); out=sys.argv[3]
frames, info = H.cut(cls); s=6; tiles=[]
for n in names:
    im=Image.fromarray(frames[n]).convert('RGBA'); bg=Image.new('RGBA',im.size,(255,0,255,255)); bg.alpha_composite(im)
    z=bg.resize((im.width*s,im.height*s),Image.NEAREST); d=ImageDraw.Draw(z)
    for i in range(0,im.width,10): d.line([(i*s,0),(i*s,z.height)],fill=(0,255,0,255))
    for j in range(0,im.height,10): d.line([(0,j*s),(z.width,j*s)],fill=(0,255,0,255))
    g=info['grips'].get(n)
    if g and 'at' in g:
        x,y=g['at']; d.ellipse([x*s-4,y*s-4,x*s+4,y*s+4],outline=(0,255,255,255),width=2)
        import math; a=math.radians(g['angle']); d.line([(x*s,y*s),(x*s-math.cos(a)*120,y*s-math.sin(a)*120)],fill=(255,255,0,255),width=2)
        d.text((4,4),f"{n} {g['at']} {g['angle']}",fill=(255,255,255,255))
    tiles.append(z)
W=sum(t.width for t in tiles); sheet=Image.new('RGBA',(W,tiles[0].height))
x=0
for t in tiles: sheet.paste(t,(x,0)); x+=t.width
sheet.save(out)
