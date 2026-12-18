#!/bin/sh
# cmp.sh <guide> <new> <out>: side-by-side at 700 px each
python3 -I -c "
import sys
from PIL import Image
a=Image.open(sys.argv[1]).convert('RGB');b=Image.open(sys.argv[2]).convert('RGB')
w=700;a=a.resize((w,round(a.height*w/a.width)));b=b.resize((w,round(b.height*w/b.width)))
c=Image.new('RGB',(w*2+10,max(a.height,b.height)),(255,0,255));c.paste(a,(0,0));c.paste(b,(w+10,0));c.save(sys.argv[3])" "$1" "$2" "$3"
