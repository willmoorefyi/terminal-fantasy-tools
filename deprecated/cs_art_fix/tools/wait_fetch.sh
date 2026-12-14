#!/bin/bash
# wait for each named job, then fetch it into renders/<job>/
G=~/temp/ff-game/tools/gdrive_jobs.py
for j in "$@"; do
  python3 -I $G wait $j --every 120 --max 14400 && python3 -I $G fetch $j ~/temp/ff-game/cs_art_fix/renders/$j
done
