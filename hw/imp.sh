#!/bin/sh
# imp.sh <cls> <job>: fetch, record, cut (errors)
# Run it from the game checkout being edited (assets-src/... below is relative to it).
T=$(cd "$(dirname "$0")" && pwd); . "$T/../config.sh"   # this script's folder; TF_WIP_DIR
P=$TF_WIP_DIR/packs/hw/hw-$1-$2   # the job's pack (fixpack.py, build_hero_jobs.py write it there)
c=$1; j=$2; d=$TF_WIP_DIR/renders/hw/hw-$c-$j; mkdir -p $d
python3 -I $T/../jobs/gdrive_jobs.py fetch hw-$c-$j $d 2>&1 | tail -1
f=$(ls $d/*.png | head -1)
python3 -I assets-src/gen/hero_hw.py record $c $j $f $P/layout.json 2>&1 | tail -1
python3 -c "import json;print(json.load(open('$P/layout.json'))['keys'])"
python3 -I assets-src/gen/hero_hw.py cut $c 2>&1 | grep -A8 '"errors"'
