"""unlock.py <cls> key,key: drop recipe grip rows (locks placed for an older drawing) of keys a fix job redrew"""
import sys, yaml
cls, keys = sys.argv[1], sys.argv[2].split(',')
p='assets-src/gen/hero_hw.yaml'; s=open(p).read()
names=[l.split(':')[0] for l in s.split('\n') if l and not l.startswith(' ') and l.endswith(':')]
i=s.index(f'\n{cls}:\n'); nx=names[names.index(cls)+1] if names.index(cls)+1<len(names) else None
j=s.index(f'\n{nx}:\n') if nx else len(s)
blk=yaml.safe_load(s[i:j])[cls]; g=blk.get('grips') or {}
gone={k:g.pop(k) for k in keys if k in g and not g[k].get('stow') and g[k].get('kind') is None}
print('dropped', gone)
if not gone: sys.exit()
gi=s.index('\n  grips:\n',i); rest=s[gi+1:j]; ls=rest.split('\n'); n=1
while n<len(ls) and (ls[n].startswith('    ') ): n+=1
gj=gi+1+len('\n'.join(ls[:n]))
sub=yaml.safe_dump({'grips':g},sort_keys=True,default_flow_style=False).rstrip('\n').replace('\n','\n  ') if g else ''
s=s[:gi]+('\n  '+sub if g else '')+s[gj:]; open(p,'w').write(s)
