import os, glob, hashlib, html
from PIL import Image, ImageDraw
W=os.path.expanduser('~/personal/terminal-fantasy-wip')
OUT=f'{W}/review/chatgpt-classes/compare'; os.makedirs(OUT,exist_ok=True)
NOTES={
 'thief':{
  'walk_v1':'1st draw: left/right figures copy each other (your catch)',
  'walk_v2':'per-figure leg text; F1 has a 3rd arm (your catch)',
  'walk_v2a':'alt of v2',
  'walk3':'pendulum-arm text; legs same as walk3_a, only recoloured',
  'walk3_b':'A/B alt; legs only recoloured',
  'walk_v3':'old current: legs only recoloured (your catch)',
  'walk':'CURRENT = walk3_a (your pick: legs trade at the hips). Rod redrawn from it, OK',
  'run_v1':'1st draw: legs copied',
  'run_v2':'per-figure text; trace: 3rd arm in F1 and F4','run_v2a':'alt','run_v2b':'alt',
  'run_v3a':'pendulum text','run_v3b':'alt; trace: F4 sword floats with no hand',
  'run_v4':'old current: unnatural near-black front leg (from my colour instruction)',
  'run':'CURRENT = v4 recoloured only: no joint moved (XOR 1.1%), dark leg gone; whole figure slightly brighter. Reviewer: both FLIGHT frames put the same thigh on top - your call',
  's1_v1':'1st draw; trace: stray gold rod in READY back fist',
  's1':'CURRENT (your pick)',
  'slash_v1':'1st draw; trace: F3 sword switched hands, points back',
  'slash_v2':'old current: F3 swaps to the back-shoulder arm (your catch, skeleton confirms)',
  'slash3_a':'new A/B alt; trace: F3 blade points back - rejected',
  'slash':'CURRENT = new draw: skeleton trace keeps the sword in the front-shoulder arm in all 3; F3 ends low and forward. Rod OK',
  's2':'CURRENT (your pick)','thrust':'CURRENT (your pick)','punch':'CURRENT (your pick)'},
 'ninja':{
  'walk_v2':'old current: dark front leg (colour instruction)',
  'walk':'CURRENT = walk_a (your pick). Rod redrawn from it, OK',
  's1':'CURRENT (your pick)','s2':'CURRENT (your pick)',
  'run_v1':'1st draw; your pick for poses, but front leg unnaturally dark',
  'run_v2':'old fix: still the dark leg',
  'run':'CURRENT (rejected by the user: sword through the thigh in FLIGHT B, sword hand moves) = run_v1 recoloured only: joints unmoved (XOR 3.1%), legs natural grey, katana in front-shoulder arm all 4. Reviewer: the two FLIGHT frames lead with the same leg - contradicts your read, your call',
  'run4_a':'fresh chat, weapon-clear prompt; trace: FLIGHT B grip behind the thigh, hand hidden; STRIDE A sword in the other hand; same thigh on top in all 4. FAILED',
  'slash_v1':'1st draw; trace: F3 katana points back',
  'slash':'CURRENT (your pick: front hand throughout)',
  'heavy_v2':'fix 1: crescent head, handle warps',
  'heavy':'CURRENT = heavy_v1 (your pick; the shaft-hand swap every draw shares, accepted). Rod redrawn clean, no stub',
  'thrust_v1':'1st draw; F1 knife forward, near copy of F3',
  'thrust':'CURRENT (your pick). Rod OK',
  'flail_v1':'1st draw; F3 hand did not hold the stick (your catch)',
  'flail':'CURRENT = fix: F3 now grips the stick; F1/F2 unchanged; F2 still shows only the caps (minor). Rod on held stick in all 3',
  'punch':'CURRENT (your pick)'}}
def label(img,txt,cur):
    w=img.width; can=Image.new('RGB',(w+12,img.height+70),(40,40,40) if not cur else (20,140,40))
    can.paste(img,(6,64)); d=ImageDraw.Draw(can)
    words=txt.split(); lines=['']; 
    for wd in words:
        if len(lines[-1])+len(wd)>int(w/7): lines.append('')
        lines[-1]+=wd+' '
    for i,l in enumerate(lines[:4]): d.text((8,4+i*14),l,fill=(255,255,255))
    return can
idx=['<html><body style="background:#222;color:#eee;font-family:sans-serif">']
for cls in ['thief','ninja']:
    od=f'{W}/packs/chatgpt-{cls}/out'
    files=[f for f in glob.glob(f'{od}/*.png') if '-rod' not in f and 'walk_check' not in f]
    sheets={}
    for f in files:
        b=os.path.basename(f)[:-4]; base=b.split('_')[0].rstrip('0123456789')
        sheets.setdefault(base,[]).append(f)
    idx.append(f'<h1>{cls}</h1>')
    for s in ['walk','run','s1','s2','slash','heavy','thrust','flail','punch']:
        if s not in sheets: continue
        vs=sorted(sheets[s],key=os.path.getmtime)
        # current last
        cur=f'{od}/{s}.png'; h0=hashlib.md5(open(cur,'rb').read()).hexdigest()
        vs=[v for v in vs if v!=cur and hashlib.md5(open(v,'rb').read()).hexdigest()!=h0]+[cur]
        rod=f'{od}/{s}-rod.png'
        if os.path.exists(rod): vs.append(rod)
        tiles=[]
        for v in vs:
            b=os.path.basename(v)[:-4]
            im=Image.open(v).convert('RGB'); h=380; im=im.resize((int(im.width*h/im.height),h))
            tiles.append(label(im,f'{b}: '+(NOTES[cls].get(b,'') if not b.endswith('-rod') else 'rod copy of CURRENT'),v==cur))
        W2=sum(t.width for t in tiles)+10*len(tiles); H2=max(t.height for t in tiles)
        sheet=Image.new('RGB',(W2,H2),(255,0,255)); x=0
        for t in tiles: sheet.paste(t,(x,0)); x+=t.width+10
        p=f'{OUT}/{cls}_{s}.png'; sheet.save(p)
        idx.append(f'<h3>{cls} {s} ({len(vs)} version{"s" if len(vs)>1 else ""})</h3><img src="{cls}_{s}.png" style="max-width:100%">')
open(f'{OUT}/index.html','w').write('\n'.join(idx)+'</body></html>')
print(OUT); print(os.listdir(OUT))
