#!/bin/zsh
# MSR INT gates (run in the msr worktree after the last approval)
T=${0:A:h}; . $T/../config.sh   # this script's folder; TF_GAME_REPO, TF_WIP_DIR
cd $TF_GAME_REPO || exit 1; G=assets-src/gen
L=$TF_WIP_DIR/logs/msr; mkdir -p $L   # the gate logs (were fixed names under /tmp)
step(){ echo "== $1 $(date +%T)"; }
step build_assets; python3 -I assets-src/build_assets.py monsters_ai > $L/msr_build.log 2>&1; echo "exit $?"; tail -1 $L/msr_build.log | cut -c1-400
step anim_check; python3 -I $G/monster_anim.py check --all > $L/msr_check.log 2>&1; echo "exit $?"; grep -v ": OK" $L/msr_check.log | head -20
step kneel_cov; python3 -I $G/kneel_tools.py coverage 2>&1 | tail -3
step sheet_check; for id in $(python3 -c "import yaml;print(' '.join(m['id'] for m in yaml.safe_load(open('$G/monsters.yaml')) if m['id'] not in ('buccaneer','piranha','king_mummy','black_knight')))"); do python3 -I $G/monster_sheet.py check $id 2>&1 | tail -1; done | grep -v "OK" | head -10
step selftest; python3 -I $G/selftest.py > $L/msr_selftest.log 2>&1; echo "exit $?"; grep -E "FAIL|Traceback" $L/msr_selftest.log | head -10; tail -2 $L/msr_selftest.log
echo "DONE $(date +%T)"
