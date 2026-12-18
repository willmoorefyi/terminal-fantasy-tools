#!/bin/sh
# take2.sh <class> <name>: move ~/Downloads/cgimg_N.png to out/<name>_<a|b..>.png and crop each
O=~/personal/terminal-fantasy-wip/packs/chatgpt-$1/out; R=~/personal/terminal-fantasy-wip/review/chatgpt-classes/$1; mkdir -p $R
for f in ~/Downloads/cgimg_*.png; do [ -f "$f" ] || continue; n=$(basename $f .png | sed 's/cgimg_//'); l=$(echo $n | tr 123456 abcdef)
  mv "$f" $O/$2_$l.png; echo "-> $O/$2_$l.png"; python3 -I /Users/wlmmoor/personal/terminal-fantasy-tools/hw/webui/classes/figs.py $O/$2_$l.png $R/$2_${l}_figs.png 420 | tail -1; done
