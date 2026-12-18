# Weapon family evaluation harness (nothing here touches a git worktree)

Copied on 2026-12-15 from the scratch folder `$TF_WIP_DIR/hw/sword-v1/tools_fam/` (before that
`~/temp/ff-game/hw/sword-v1/tools_fam/`). In the scratch folder the sword harness was `../tools/`; here it is
`../sword_eval/`. The rounds, verdicts and results stay in the work folder, `$TF_WIP_DIR/hw/sword-v1/fam/eval/`.

The sword harness `../sword_eval/` generalised to every weapon family. `../sword_eval/` is untouched and still judges
swords.
Run everything with `python3 -I -B` and absolute paths. `W` = the worktree to render from, `T` = this folder,
`E` = an output folder (for example `$TF_WIP_DIR/hw/sword-v1/fam/eval/<round>`), `V` = where the judges write, `R` = results.

```bash
python3 -I -B T/units.py     --worktree W --out E/units.json [--families hammer,axe,...|haft|great|all] [--full]
python3 -I -B T/parity.py    --worktree W --units E/units.json --out E/parity.json [--teeth]   # must print 0 differing px
python3 -I -B T/packets.py   --worktree W --units E/units.json --out E --seed 1 [--only unit,unit] [--blind B]
python3 -I -B T/aggregate.py --eval E --verdicts V --out R          # after the judges wrote their JSON into V
python3 -I -B T/aggregate.py --selftest
python3 -I -B T/rubric.py    --selftest                              # every family renders; the standards are kept
python3 -I -B T/rubric.py    --family staff --out /tmp/rubric.md     # one family's judge rubric
python3 -I -B T/compose.py   --worktree W --unit black_mage:staff:cast:cast --out /tmp/x.png   # one frame, quick look
```

- `compose.py`: library. One frame as the game composes it, for any family: every layer (body, weapon picture, fist
  patch or over mask, layer order) is taken from the repo's twin `hero_hw_poses.HoldAtlas._layers`, so the idle and
  kneel hold, the staff's mid grip, the hammer carry, the ground rule, blade hold tables and the nunchaku's named
  pictures are drawn as the game draws them. The drop grip and the second whirl picture are composed from the atlas.
- `parity.py`: compose.py against `HoldAtlas.frame`, px for px, per family. `packets.py` runs it on the units it
  builds and refuses to build on any difference (ruling R19).
- `units.py`: the units (minimum set 40, `--full` 52), their frames, animations, action sentences (never where the
  weapon is, which hand, angle or layer) and one sentence per unit saying what the weapon is.
- `packets.py`: two blind packets a unit with hidden controls; `E/rubric_<family>.md`; `--blind B` writes
  `B/<unit>__<A|B>/{rubric.md, packet/}`, the folder `JUDGE_TASK.md` expects.
- `rubric.md`: the TEMPLATE of the family rubric (the frozen sword rubric, revision 4, with its sword lines opened
  up; `[[only ...]]` blocks per family). A judge gets the render of its family, never the template.
- `aggregate.py`: as the sword tool, plus a family column, a per-family table and per-kind control catch rates.
- `JUDGE_TASK.md`: the judge prompt (`$TF_WIP_DIR/hw/sword-v1/eval/JUDGE_TASK.md` with "holding a sword" -> "holding a weapon").

Control kinds: every family `angle`, `offset`, `hidden`; hammer, axe `head_grip`, `reversed`; great sword, rapier
`reversed`; staff `end_grip`, `float`. See the docstring of `packets.py`.
