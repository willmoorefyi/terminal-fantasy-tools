"""stamp.py <cls> <rev> [redrawn,keys]: stamp every hand-marked lock with `placed` (its key's offset when it was marked)"""
import sys, yaml, subprocess, io, json; sys.path.insert(0,'assets-src')
import numpy as np; from PIL import Image
from gen import hero_hw as H
cls, rev = sys.argv[1], sys.argv[2]; red = set(sys.argv[3].split(',')) if len(sys.argv) > 3 and sys.argv[3] else set()
f, info = H.cut(cls); names = info['poses']; offs = dict(zip(names, [tuple(o) for o in info['offsets']]))
g = lambda p: subprocess.run(['git','show',f'{rev}:assets-src/gen/approved/{cls}/hw/{p}'],capture_output=True).stdout
old = np.asarray(Image.open(io.BytesIO(g('battle.png'))).convert('RGBA')); m = json.loads(g('battle.json')); cc = m['layout'][0]
def shift(n):
    if n in red or n not in m['poses']: return (0, 0)
    j = m['poses'].index(n); o = old[(j//cc)*80:(j//cc+1)*80, (j%cc)*80:(j%cc+1)*80]
    best = min((int((np.roll(np.roll(o, dy, 0), dx, 1) != f[n]).any(-1).sum()), dx, dy) for dx in range(-12, 13) for dy in range(-6, 7))
    return (best[1], best[2]) if best[0] <= 8 else None   # a few px may differ (a filled marker hole)
p = 'assets-src/gen/hero_hw.yaml'; s = open(p).read()
tops = [l.split(':')[0] for l in s.split('\n') if l and not l.startswith(' ') and l.endswith(':')]
i = s.index(f'\n{cls}:\n'); k = tops.index(cls); j = s.index(f'\n{tops[k+1]}:\n') if k + 1 < len(tops) else len(s)
blk = yaml.safe_load(s[i:j])[cls]; gr = blk.get('grips') or {}; bad = []
for n, o in gr.items():
    if 'at' not in o or 'placed' in o: continue
    sh = shift(n)
    if sh is None: bad.append(n); continue
    tx, ty = offs[n]; o['placed'] = [round(tx - sh[0], 2), round(ty - sh[1], 2)]
    if sh != (0, 0): print(f'{cls}/{n}: moved {sh} since marked')
# rewrite the grips block in place
lines = s[i:j].split('\n'); a = lines.index('  grips:'); b = a + 1
while b < len(lines) and lines[b].startswith('    '): b += 1
sub = yaml.safe_dump({'grips': gr}, sort_keys=True, default_flow_style=False).rstrip('\n').split('\n')
lines[a:b] = ['  ' + x for x in sub]
s = s[:i] + '\n'.join(lines) + s[j:]; open(p, 'w').write(s)
print(cls, 'unresolved', bad)
