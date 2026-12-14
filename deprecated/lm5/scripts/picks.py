import sys; sys.path.insert(0,'/tmp/lm5'); import sheetcut as S
from PIL import Image
O='/tmp/lm5/out/'
def R(t): return Image.open(O+t+'_raw.png')
def mirror3(f, r=0):
    f.paste(f.crop((48, r*96, 96, (r+1)*96)).transpose(Image.FLIP_LEFT_RIGHT), (96, r*96)); return f
CANDS = {
 'fairy': [
   ('A  swing55_1 (winged guide, s 0.55, seed 1); down step_r = mirrored step_l', lambda: mirror3(S.sheet([(R('fairy_structure_swing55_1'),3,i) for i in range(3)]))),
   ('B  swing55_3 (seed 3); up row from swing55_1 (its own up row faces the viewer)', lambda: S.sheet([(R('fairy_structure_swing55_3'),3,0),(R('fairy_structure_swing55_1'),3,1),(R('fairy_structure_swing55_3'),3,2)])),
   ('C  svil60_1 (villager_f guide, s 0.6, no wing hint): small wings; down step_r mirrored', lambda: mirror3(S.sheet([(R('fairy_structure_svil60_1'),3,i) for i in range(3)]))),
 ],
 'mermaid': [
   ('A  stail60_1 (tail guide, s 0.6, seed 1) down + side; back row btail60_2', lambda: S.sheet([(R('mermaid_structure_stail60_1'),3,0),(R('mermaid_structure_btail60_2'),1,0),(R('mermaid_structure_stail60_1'),3,2)])),
   ('B  stail60_3 (seed 3, pink fin) down + side; back row btail60_1', lambda: S.sheet([(R('mermaid_structure_stail60_3'),3,0),(R('mermaid_structure_btail60_1'),1,0),(R('mermaid_structure_stail60_3'),3,2)])),
   ('C  stail60_2 (seed 2) down; side from stail60_1; back btail60_2 (its side row is a pink-haired other)', lambda: S.sheet([(R('mermaid_structure_stail60_2'),3,0),(R('mermaid_structure_btail60_2'),1,0),(R('mermaid_structure_stail60_1'),3,2)])),
 ]}
