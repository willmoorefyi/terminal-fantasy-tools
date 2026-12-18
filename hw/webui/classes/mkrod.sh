#!/bin/sh
# mkrod.sh <class> <sheet> <image>: fix.js = new chat, the image pasted, the sheet's rod prompt reworded for an attached image
P=~/personal/terminal-fantasy-wip/packs/chatgpt-$1/PROMPT_$2_rod.md
T=$(sed 's/a copy of the image you just drew/a copy of the attached image/' "$P")
python3 /Users/wlmmoor/personal/terminal-fantasy-tools/hw/webui/classes/mkfix.py --new "$T" "$3"
