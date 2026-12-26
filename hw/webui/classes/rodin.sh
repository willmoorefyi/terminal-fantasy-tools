#!/bin/sh
# rodin.sh <class> <drawing-name> [kind]: move ~/Downloads/cgimg_1.png to out/<drawing>-rod.png and check it
O=~/personal/terminal-fantasy-wip/packs/chatgpt-$1/out; R=~/personal/terminal-fantasy-wip/review/chatgpt-classes/$1
sleep 2; mv ~/Downloads/cgimg_1.png $O/$2-rod.png || exit 1; rm -f ~/Downloads/cgimg_*.png 2>/dev/null
python3 -I /Users/wlmmoor/personal/terminal-fantasy-tools/hw/webui/classes/rodcheck.py $O/$2.png $O/$2-rod.png $R/$2-rod_diff.png
python3 -I ~/personal/terminal-fantasy-tools/hw/webui/check/rodtest.py "${TF_GAME_REPO:-$HOME/personal/terminal-fantasy}" $R $O/$2-rod.png:${3:-front} 2>&1 | grep -v Warning | tail -5
