#!/bin/zsh
# <town> <layout script> <w> <h>: cut the themes, regenerate and compile the town, compare with mainline, render a preview
# Run it from the game checkout being edited (the paths below are relative to it); the preview goes to
# $TF_WIP_DIR/review/town_houses/<town>/.
set -e; . ${0:A:h}/../config.sh; T=$1
O=$TF_WIP_DIR/review/town_houses/$T; mkdir -p $O
python3 -I assets-src/gen/town_theme_cut.py | grep "theme_$T\b\|theme_$T\." 
python3 -I assets-src/tools/layouts/$2 >/dev/null
python3 -I assets-src/tools/build_map.py $T | tail -1
python3 - $T <<'PY'
import yaml,subprocess,sys
t=sys.argv[1]
new=yaml.safe_load(open(f'assets/maps/ai/{t}.yaml'))
old=yaml.safe_load(subprocess.run(['git','show',f'mainline:assets/maps/ai/{t}.yaml'],capture_output=True,text=True).stdout)
print('collision diff', sum(a!=b for a,b in zip(str(new['collision']),str(old['collision']))), '| transitions same', new.get('transitions')==old.get('transitions'), len(new['transitions']), '| other keys changed', [k for k in new if new[k]!=old.get(k)])
PY
python3 -I assets-src/tools/build_map.py --preview $T 0 0 $(($3-1)) $(($4-1)) $O/ingame_${T}_full.png >/dev/null
