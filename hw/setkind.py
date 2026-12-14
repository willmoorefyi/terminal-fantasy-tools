import sys, yaml
cls, key, val = sys.argv[1], sys.argv[2], sys.argv[3]
p='assets-src/gen/hero_hw.yaml'; s=open(p).read()
names=[l.split(':')[0] for l in s.split('\n') if l and not l.startswith(' ') and l.endswith(':')]
i=s.index(f'\n{cls}:\n'); k=names.index(cls); j=s.index(f'\n{names[k+1]}:\n') if k+1<len(names) else len(s)
if '\n  grips:\n' in s[i:j]:
    gi=s.index('\n  grips:\n',i)+len('\n  grips:\n'); s=s[:gi]+f"    {key}:\n      {val}\n"+s[gi:]
else:
    s=s[:j]+f"\n  grips:\n    {key}:\n      {val}"+s[j:]
open(p,'w').write(s)
