#!/bin/sh
# filejob.sh <class> <name> [drawing-name]: move the newest ~/Downloads/cgimg_N.png to out/<name>.png (older cgimg_* of this
# job are removed); with a drawing name, run rodcheck against out/<drawing>.png
O=~/personal/terminal-fantasy-wip/packs/chatgpt-$1/out; R=~/personal/terminal-fantasy-wip/review/chatgpt-classes/$1; mkdir -p $R
sleep 2; f=$(ls ~/Downloads/cgimg_*.png 2>/dev/null | sort -t_ -k2 -n | tail -1); [ -f "$f" ] || { echo "no cgimg"; exit 1; }
[ -f $O/$2.png ] && mv $O/$2.png $O/$2_old$(date +%H%M%S).png
mv "$f" $O/$2.png; rm -f ~/Downloads/cgimg_*.png; echo "-> $O/$2.png"
if [ -n "$3" ]; then python3 -I /Users/wlmmoor/personal/terminal-fantasy-tools/hw/webui/classes/rodcheck.py $O/$3.png $O/$2.png $R/$2_diff.png 2>&1 | tail -4
else python3 -I /Users/wlmmoor/personal/terminal-fantasy-tools/hw/webui/classes/figs.py $O/$2.png $R/$2_figs.png 420 | tail -1; fi
