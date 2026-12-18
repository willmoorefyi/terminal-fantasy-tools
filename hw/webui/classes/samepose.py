"""samepose.py A B OUT: silhouette XOR of two same-size sheets (magenta keyed) and a side-by-side."""
import sys, numpy as np
from PIL import Image
a=np.array(Image.open(sys.argv[1]).convert('RGB')).astype(int); b=np.array(Image.open(sys.argv[2]).convert('RGB')).astype(int)
def mask(x): return ~((x[...,0]>200)&(x[...,1]<90)&(x[...,2]>200))
ma,mb=mask(a),mask(b); x=ma^mb
print(f"silhouette XOR {x.sum()/max(ma.sum(),1)*100:.1f}% of figure px; colour diff inside {np.abs(a-b)[ma&mb].mean():.1f}")
h=a.shape[0]; out=np.concatenate([a,b,np.where(x[...,None],[255,255,0],[40,40,40])],1).astype('uint8')
Image.fromarray(out).resize((out.shape[1]//2,h//2)).save(sys.argv[3])
