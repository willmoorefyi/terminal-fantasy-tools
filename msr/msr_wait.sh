#!/bin/zsh
# usage: msr_wait.sh <dest_root> <max_s> job...   fetch each job's output into <dest_root>/<job>/ as it lands
T=${0:A:h}; . $T/../config.sh   # this script's folder; TF_GAME_REPO, TF_WIP_DIR
J=$T/../jobs/gdrive_jobs.py
dest=$1; max=$2; shift 2
t0=$(date +%s); left=("$@")
while (( ${#left} )) && (( $(date +%s) - t0 < max )); do
  still=()
  for j in $left; do
    if python3 -I $J status $j 2>/dev/null | grep -q "done"; then
      mkdir -p $dest/$j; python3 -I $J fetch $j $dest/$j >/dev/null 2>&1
      if ls $dest/$j/*.png >/dev/null 2>&1; then echo "$(date +%H:%M) fetched $j"; else rmdir $dest/$j 2>/dev/null; still+=$j; fi
    else still+=$j; fi
  done
  left=($still); (( ${#left} )) && sleep 600
done
echo "left: $left"
