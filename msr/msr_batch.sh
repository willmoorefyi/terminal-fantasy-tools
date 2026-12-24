#!/bin/zsh
# msr_batch.sh <log> <job|job:job_b> ...   cut (+part b) and approve each; G-A (monster_user.yaml) sprites approve with add
T=${0:A:h}; . $T/../config.sh   # this script's folder; TF_GAME_REPO, TF_WIP_DIR
W=$TF_GAME_REPO   # the game checkout the sprites are cut and approved in (set TF_GAME_REPO to point it at a worktree)
log=$1; shift
users=($(python3 -I -c "import yaml;print(' '.join(yaml.safe_load(open('$W/assets-src/gen/monster_user.yaml')) or {}))"))
for spec in "$@"; do
  ja=${spec%%:*}; jb=${spec#*:}; [[ $jb == $spec ]] && jb=
  s=${ja#msr-}; s=${s//-/_}
  { echo "== $s"; $T/msr_cut.sh $s $ja $jb 2>&1 | grep -vE "xyz|Warning" | tail -2
    if (( ${users[(Ie)$s]} )); then $T/msr_approve.sh $s add; else $T/msr_approve.sh $s; fi 2>&1 | grep -vE "xyz|Warning" | tail -3
    python3 -I $T/msr_smooth.py $s 2>&1 | tail -1; } >> $log
done
echo DONE >> $log
