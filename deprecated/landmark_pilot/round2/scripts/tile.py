import sys
from PIL import Image
fs=sys.argv[2:]; H=300
ims=[Image.open(f).convert('RGBA') for f in fs]
ims=[i.resize((int(i.width*H/i.height),H)) for i in ims]
o=Image.new('RGBA',(sum(i.width+6 for i in ims),H),(255,0,128,255)); x=0
for i in ims: o.alpha_composite(i,(x,0)); x+=i.width+6
o.save(sys.argv[1])
