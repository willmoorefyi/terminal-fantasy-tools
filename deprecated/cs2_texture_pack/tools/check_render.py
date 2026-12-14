import json, sys, numpy as np
from PIL import Image
pack, img = sys.argv[1], sys.argv[2]
L=json.load(open(f'{pack}/layout.json')); im=np.asarray(Image.open(img).convert('RGB')).astype(int)
sx=im.shape[1]/L['render_size'][0]; sy=im.shape[0]/L['render_size'][1]
k=L['guide_px_per_native_px']
def native(g,size):
    x,y,w,h=g; x*=sx; y*=sy; kx=k*sx; ky=k*sy; out=np.zeros((size[1],size[0],3),int)
    for j in range(size[1]):
        for i in range(size[0]):
            blk=im[int(y+j*ky):max(int(y+(j+1)*ky),int(y+j*ky)+1), int(x+i*kx):max(int(x+(i+1)*kx),int(x+i*kx)+1)].reshape(-1,3)
            vals,cnt=np.unique(blk,axis=0,return_counts=True); out[j,i]=vals[cnt.argmax()]
    return out
def ratio(a,axis):
    d=np.abs(np.diff(a,axis=axis)).sum(-1).mean()
    w=(np.abs(a[:,0]-a[:,-1]) if axis==1 else np.abs(a[0]-a[-1])).sum(-1).mean()
    return 0.0 if w<3 else w/max(d,1e-6)   # an edge difference under 3 (of 765) is invisible
ok=True; tiles=[]
for p in L['pieces']:
    a=native(p['guide'],p['size'])
    mag=int(((a[...,0]>240)&(a[...,1]<20)&(a[...,2]>240)).sum())
    line=f"{p['n']} {p['piece']:9s}"
    if p['role']=='texture':
        res=[]
        if 'x' in p['tiling']: r=ratio(a,1); res.append(('H',r))
        if 'y' in p['tiling']: r=ratio(a,0); res.append(('V',r))
        g=a.mean(-1)
        def lp(v,n=16):
            v=np.concatenate([v[-n:],v,v[:n]]); c=np.convolve(v,np.ones(n)/n,'same'); return c[n:-n]
        band=max(lp(g.mean(0)).std(),lp(g.mean(1)).std())/max(g.std(),1e-6)
        res.append(('band',band))
        bad=[f"{ax} {r:.2f}" for ax,r in res if (r>1.4 if ax!='band' else False)]
        verdict='PASS' if not bad and mag==0 else 'FAIL'
        if verdict=='FAIL': ok=False
        line+=f" {verdict}  " + "  ".join((f"wrap{ax} {r:.2f}x" if ax!='band' else f"banding {r:.2f} (info)") for ax,r in res) + (f"  magenta {mag}" if mag else "")
        t=np.tile(a,(3 if 'y' in p['tiling'] else 1,3,1)).astype('uint8'); tiles.append(Image.fromarray(t))
    else:
        line+=f" decal, {a.shape[1]}x{a.shape[0]}, cut-out px {mag}"
    print(line)
W=max(t.width for t in tiles); H=sum(t.height+8 for t in tiles); sheet=Image.new('RGB',(W,H),(40,40,40)); y=0
for t in tiles: sheet.paste(t,(0,y)); y+=t.height+8
sheet=sheet.resize((sheet.width*2,sheet.height*2),Image.NEAREST); out=img.rsplit('.',1)[0]+'_TILED_CHECK.png'; sheet.save(out)
print('RESULT:', 'PASS' if ok else 'FAIL', '| tiled preview:', out)
