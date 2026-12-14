# The Piranha reference pack (pass CG-10, 2026-11-29)

This is for the user's own render of bestiary slot 51, the Piranha (NES CARIBE), in ChatGPT. It follows the EF-H
user-rendered route (`docs/ENEMY_FEEDBACK_PLAN.md` EF-H), like the EF user packs (`$TF_WIP_DIR/packs/ef/user_packs2/`).

Until the render comes back, the game draws the Piranha as a palette swap of the red piranha: the `variants` entry
`{id: piranha, hue: 150, sat: 0.22, val: 1.1}` in `assets-src/gen/monsters.yaml`.

## How to use it

Paste `poses_reference.png` into ChatGPT with the text of `prompt.txt`, save the result, and hand it back. Then:

1. Copy the sheet to `assets-src/gen/user_art/piranha/sheet_<date>.png` and add a recipe row to
   `assets-src/gen/monster_user.yaml` (file, sha256, poses idle / attack / hurt / kneel, `size: small`).
2. Run `python3 -I assets-src/gen/monster_user.py cut piranha` (it writes its review pages for `piranha` under the EF review folder).
3. Run `python3 -I assets-src/gen/monster_user.py approve piranha`, which writes `approved/piranha/monster_small.*` and
   `kneel.*`.
4. In the same batch:
   - drop the `piranha` variant from `red_piranha`;
   - give `piranha` its own `monsters.yaml` entry (`size: small`, `floating: true`, `body: swimmer`) and a rig;
   - add the EF smoothing entry (`smooth: [despur]` plus a Scale2x texture), as the standing rule asks;
   - set `assetCoverage.test.ts`'s variant list back to `[]`;
   - rebuild `build_assets.py monsters_ai`.

## The files

All of them were built with numpy and Pillow only (`/tmp/classic-gaps/mkpack.py`). No AI call of any kind was made.

- **`poses_reference.png`:** the red piranha's approved idle | attack | hurt | dazed (`kneel.png`), recoloured by the
  variant (`gen/monster.py` `recolor`). The poses share one vertical crop, enlarged x5 with nearest-neighbour
  scaling, with 48 px gaps and a 24 px margin.
- **`current_x2.png`:** the recoloured idle at x2, its in-game display scale.
- **`prompt.txt`:** the prompt. The design follows `docs/ROSTER_PLAN.md` row 051: a small silver-green piranha with a
  needle-tooth underbite, distinct from the plated red kin.
- **Canvas:** 576x88. That is 4 cells of 1.6x the 52 px idle target, rounded up to a multiple of 8, and target + 36
  tall.
