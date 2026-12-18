import sys; sys.path.insert(0,'assets-src')
from pathlib import Path
from gen.hwd import hwd_cut as H
from gen import hero_hw as HW
extra=['walk_c1','walk_p1','walk_c2','walk_p2','run_l1','run_f1','run_l2','run_f2']
HW.ORDER=list(HW.ORDER)+[e for e in extra if e not in HW.ORDER]
L=Path('/Users/wlmmoor/personal/terminal-fantasy-wip/hw/gemini-bm/layouts'); P=Path('/Users/wlmmoor/personal/terminal-fantasy-wip/packs')
jobs=[(P/'gemini-bm-v2/out/s1-rod.jpeg',L/'a1.json'),(P/'gemini-bm-v2/out/s2-rod.jpeg',L/'s2.json'),(P/'gemini-bm-v2/out/s3-rod-2.jpeg',L/'s3.json'),(P/'gemini-bm-walk/out/walk-3-rod.jpeg',L/'walk.json'),(P/'gemini-bm-walk/out/run-2-rod.jpeg',L/'run.json')]
m=H.cut('black_mage','staff',jobs,L.parent/'cut')
print('k',m['k'])
for n,c in m['checks'].items():
  bad={k:v for k,v in c.items() if str(v).startswith('FAIL')}
  print(n,'ok' if not bad else bad)
