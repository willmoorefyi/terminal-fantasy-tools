#!/bin/zsh
# msr_approve.sh <id> [add|redo]   retire (redraw) + approve + lock + check
T=${0:A:h}; . $T/../config.sh   # this script's folder; TF_GAME_REPO, TF_WIP_DIR
cd $TF_GAME_REPO || exit 1; G=assets-src/gen; id=$1
V=$TF_WIP_DIR/review/msr; mkdir -p $V   # the review pages msr_cut.sh wrote, the retired rows and the lint strips
if [[ $2 != add && $2 != redo ]]; then   # redo: a sprite already approved in MSR (a later fix job), no second retire
  python3 -c "import json,sys;h=json.load(open(sys.argv[1]))['native_heights'];sys.exit(0 if 'kneel' in h else 1)" $V/$id/info.json || { echo "$id: no kneel cut (split boss without part b?)"; exit 1; }
  n=1; while [[ -d $G/approved/_retired/${id}_v$n ]]; do n=$((n+1)); done
  out=$(python3 -I $G/retire.py $id --as ${id}_v$n 2>&1) || { echo "$out" | tail -2; exit 1; }
  echo "$out" | grep "^| \`" >> $V/retired_rows.md
  python3 -I $G/retire.py --move-rig $id >/dev/null || exit 1
fi
python3 -I $G/monster_sheet.py approve $id >/dev/null || exit 1
python3 -I $G/monster_anim.py lock $id >/dev/null; python3 -I $G/monster_anim.py check $id 2>&1 | tail -1 | grep -q ": OK" || python3 -I $T/msr_kneel_fit.py $id; python3 -I $G/monster_anim.py check $id | tail -1 && python3 -I $G/monster_sheet.py check $id | tail -1
# sprite lint (2026-12-10): automatic pass for jerks, hand swaps, stray strips; then the sprite-reviewer agent reads the strip
python3 -I $G/sprite_lint.py --sheet $G/approved/$id --strips $V/lint | grep -E "^(ERROR|WARN)|sprite_lint:"
