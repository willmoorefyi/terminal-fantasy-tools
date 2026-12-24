#!/bin/sh
# take.sh <class> <name> [kind]: grab the download as out/<name>.png; a *-rod name is checked against its drawing
O=~/personal/terminal-fantasy-wip/packs/chatgpt-$1/out; R=~/personal/terminal-fantasy-wip/review/chatgpt-classes/$1; mkdir -p $R
~/personal/terminal-fantasy/.playwright-mcp/cl/grab.sh $O/$2.png || exit 1
python3 -I /Users/wlmmoor/personal/terminal-fantasy-tools/hw/webui/classes/figs.py $O/$2.png $R/$2_figs.png 420
case $2 in *-rod) python3 -I /Users/wlmmoor/personal/terminal-fantasy-tools/hw/webui/classes/rodcheck.py $O/${2%-rod}.png $O/$2.png $R/$2_diff.png
  python3 -I ~/personal/terminal-fantasy-tools/hw/webui/check/rodtest.py ~/personal/terminal-fantasy/.claude/worktrees/hw $R $O/$2.png:${3:-front} 2>&1 | grep -v Warning;; esac
