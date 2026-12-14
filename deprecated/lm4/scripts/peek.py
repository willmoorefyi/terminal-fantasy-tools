import sys; sys.path.insert(0,'/tmp/lm4')
from crops import crop
m,x0,y0,x1,y1,out=sys.argv[1],*map(int,sys.argv[2:6]),sys.argv[6]
a=crop(m,x0,y0,x1,y1); a.save(out); print(a.size)
