#!/bin/zsh
# Poll every pending classic-pass job (args: job names; default every cl-tex-* job) and fetch each render once.
cd ~/temp/ff-game/classic_pass/packs
jobs=(${@:-$(ls jobs | grep '^cl-')})
for round in $(seq 1 ${ROUNDS:-48}); do
  left=0
  for j in $jobs; do
    [[ -d renders/$j ]] && [[ -n "$(ls renders/$j 2>/dev/null)" ]] && continue
    mkdir -p renders/$j
    if python3 -I ~/temp/ff-game/tools/gdrive_jobs.py fetch $j renders/$j >/dev/null 2>&1; then
      echo "$(date +%H:%M) fetched $j"
    else
      rmdir renders/$j 2>/dev/null; left=$((left+1))
    fi
  done
  echo "$(date +%H:%M) round $round: $left pending"
  [[ $left == 0 ]] && exit 0
  sleep 600
done
