#!/bin/zsh
# msr_cut.sh <id> <job> [<job_b>]   record + cut from the newest render of each job (fix job if present)
T=${0:A:h}; . $T/../config.sh   # this script's folder; TF_GAME_REPO, TF_WIP_DIR
cd $TF_GAME_REPO || exit 1; G=assets-src/gen; R=$TF_WIP_DIR/renders/msr; P=$TF_WIP_DIR/packs/msr
id=$1; ja=$2; jb=$3
pick() { local j=$1; local last=$j; for n in 1 2 3 4 5 6; do [[ -d $R/$j-fix$n ]] && last=$j-fix$n; done; echo $last; }
a=$(pick $ja); python3 -I $G/monster_sheet.py record $id $P/$a $R/$a/*.png >/dev/null || exit 1
if [[ -n $jb ]]; then b=$(pick $jb); python3 -I $G/monster_sheet.py record $id $P/$b $R/$b/*.png --part b >/dev/null || exit 1; fi
# --out: the review page goes where msr_approve.sh reads it, whatever the importer's own default is;
# the grep drops the lines that start with a path under the home folder (the page paths, library warnings)
python3 -I $G/monster_sheet.py cut $id --out $TF_WIP_DIR/review/msr/$id 2>&1 | grep -v "^$HOME" | tail -4
