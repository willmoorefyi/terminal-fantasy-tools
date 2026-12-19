#!/bin/sh
# step.sh <class> <name> <drawing|-> <next sender js|->: file the last render, then build job.js for the next sender
C=/Users/wlmmoor/personal/terminal-fantasy-tools/hw/webui
if [ "$3" = "-" ]; then $C/classes/filejob.sh $1 $2 || exit 1; else $C/classes/filejob.sh $1 $2 $3 || exit 1; fi
[ "$2" = "walk" ] && python3 $C/prompts/cg_classes.py $1 >/dev/null
[ "$4" = "-" ] || python3 $C/classes/mkjob.py $4
