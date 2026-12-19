#!/bin/sh
# tjob.sh <class> <sheet> <type> <base>: queue .playwright-mcp/cl/job.js = one per-type rod copy (mktype.py) of the adopted
# drawing out/<sheet>.png, in a new chat. File the result with: filejob.sh <class> <sheet>-rod-<type> <sheet>
C=$(dirname "$0"); O=~/personal/terminal-fantasy-wip/packs/chatgpt-$1/out
[ -f $O/$2.png ] || { echo "no drawing $O/$2.png"; exit 1; }
python3 $C/mktype.py $1 $2 $3 $O/$2.png --base $4 | tail -1 && python3 $C/mkjob.py .playwright-mcp/cl/fix.js | tail -1
