# Sword evaluation harness (nothing here touches a git worktree)

Copied on 2026-12-15 from the scratch folder `$TF_WIP_DIR/hw/sword-v1/tools/` (before that
`~/temp/ff-game/hw/sword-v1/tools/`). `snapshot_diff.py` is the `--engine` of the game repo's
`assets-src/gen/hero_hw_gates.py check` (gate G11). The rounds (`eval/`), the `--pre` snapshots and the
verdicts stay in the work folder, `$TF_WIP_DIR/hw/sword-v1/`.

Run everything with `python3 -I -B` and absolute paths. `W` = the worktree to render from, `T` = this folder
(`hw/sword_eval/` of this repo), `E` = a round under `$TF_WIP_DIR/hw/sword-v1/eval/`. `parity.py --v4` defaults to
the v4 review renderer `$TF_WIP_DIR/hw/hw-weapons-v4/tools/render.py` (through `tfconfig.py`).

```bash
python3 -I -B T/units.py     --worktree W --out E/units.json                 # units, frames, animations, action sentences
python3 -I -B T/parity.py    --worktree W --units E/units.json --out E/parity.json   # compose.py vs the v4 renderer and HoldAtlas
python3 -I -B T/packets.py   --worktree W --units E/units.json --out E --seed 1 [--only unit,unit]
python3 -I -B T/aggregate.py --eval E --verdicts V --out R                   # after the evaluators wrote their JSON into V
python3 -I -B T/aggregate.py --selftest
python3 -I -B T/compose.py   --worktree W --unit red_wizard:long_sword:slash_strike --out /tmp/x.png   # one frame, quick look
```

- `compose.py`: library; one frame as the game composes it (hero alone, hero + sword, placement override).
- `rubric.md`: the fixed instructions for an evaluator. Give it ONE packet folder (a copy), an evaluator name and an
  output path outside the packet.
- A verdict file names its packet as `<unit>/<A|B>` (the `packet` value of that packet's `packet.json`).
