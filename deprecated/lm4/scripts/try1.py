import sys; sys.path.insert(0,'/tmp/lm4'); import mk4
S={'town_melmond':(4,3),'town_onrac':(5,3),'brig':(4,3),'fishing_boat':(3,2),'submarine':(4,2),'bell_tower':(2,3)}
for n,sz in S.items():
    c=[mk4.make(n,f'{n}_ultra_a_{s}',sz,cut=dict(rim=4),pix=dict(fill=0.95)) for s in (1,2,3)]
    print(n, mk4.stack([mk4.block(n,c)], f'/tmp/lm4/t1_{n}.png', maxw=2400))
