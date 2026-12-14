# Plan OWA: the world-map icons from ChatGPT, and a world digest that only hashes the art the world uses

One branch, `owa`, with one world compile at the end (the only step over an hour).

## 1. The digest fix (OWA-D)

**Problem.** `terrain/region.py` `compiler_digest(kit)` hashes the code closure, the runtime and every part and
material of every kit the map lists. The world lists `overworld`, `town` and `temple`, so any town-kit art change
(e.g. TDU's 31 props, none of which the world places) changes the world's `build.compiler`. That forces the full
world determinism check and makes the stored digest stale until the next multi-hour compile.

**Change.**
- `compiler_digest(kit, used)` hashes only the parts and materials in `used`, the map's **reachable art**:
  - every part named by the source's objects, including `name@style` variants and patch art;
  - every material named in `materials:` and the ground legend;
  - the parts the painter picks by name, which no object names (tree clumps, conifer clumps, peak variants, scree,
    beach and shallows fallbacks, and so on). These are declared once in a new
    `terrain/closure.py` `IMPLICIT_PARTS`, the way `LAZY_IMPORTS` declares lazy modules.
- **Enforcement, so this can never under-hash.** During a compile the kit records every part and material it hands
  out. The compile fails if one was read that is not in `used`, saying "add it to IMPLICIT_PARTS", just as a module
  outside the closure fails today. `--check-determinism` and the selftests run with the same recorder.
- The chunk digests stay as they are; they already cover the objects and the ground.
- **Tests.**
  - A town-kit image the world never reads changes no world digest.
  - A part the world does place changes it.
  - A compile that reads an undeclared part fails.
  - The selftest exercises the recorder on a small map.
- **Docs.** AGENTS.md "Compile" bullet: the digest now covers the reachable art.

## 2. The icons (OWA-I)

**Inputs.** The user's seven sheets from `$TF_WIP_DIR/packs/ow_packs/` cover all 30 icons of `landmarks_lm`, `_lm4`
and `_lm5`:
- `ow_tall_a` and `ow_tall_b`
- `ow_square` and `ow_wide`
- `ow_boats`
- `ow_towns_a` and `ow_towns_b`

They are tracked in `gen/user_art/landmarks/`.

**Importer.**
- `gen/town_dress_user.py`'s grid decoder moves into a shared `gen/user_grid.py`, used by both the props and the
  landmarks. It checks the piece count, uniform blocks and the footprint fit.
- New for the landmarks: if a sheet was drawn bigger than the game scale, it is reduced by the smallest integer
  factor that fits (whole blocks merged; recorded and reported).
- `landmark_cut.py` takes the user frames the way `town_dress_cut.py` does: same cell names and footprints, and
  `backend: user` per sheet.
- The Bedrock sheets go to `_retired/landmarks_lm_v1`, `_lm4_v1` and `_lm5_v1`, with rows in
  `docs/RETIRED_SPRITES.md`.
- The review page sets each Bedrock icon beside its ChatGPT version at x3, with in-game crops. Approval is per
  icon; a rejected icon keeps its Bedrock art.

**What the new art must keep (and is checked):**
- **Entrance tiles.** Each icon's opening stays on its fixed door tile, and the door cell stays walkable.
  - Elfheim has three door tiles; the cave mouth is used 13 times with a per-cave offset.
  - Melmond's gate is east; Crescent's and Gaia's are on the left.
- **Collision.** It comes from the art's alpha (`collide: alpha`). The world's `art_coverage` check requires at
  least 25 % art on every blocked cell, and the reachability checks must still hold, so a new silhouette can't seal
  a door or open a wall.
- **Boats.** The `waterline` rows are re-measured on the new hulls:
  - Pravoka's brig (134 of 144);
  - Onrac's submarine (62 of 96);
  - the fishing boats in Onrac and the four harbours (84 of 96).

  These live in the layout scripts `a1/town_pravoka.py`, `water/town_onrac.py` and `world_harbours.py`.
- **Volcano smoke.** The ambient smoke is re-anchored on the new crater (`ox`, `oy`, now art px (26, 12)).
- **Icons in town maps.** These maps recompile:
  - `onrac` (bell tower, submarine, fishing boat);
  - `pravoka` (brig);
  - `lufenia` (dome);
  - `gaia` (tuft);
  - `mirage-3f` (sky ring).
- **Mode 7 atlas.** The world compile rebakes it; this is checked by its determinism gate.

## 3. Gates (one batch)

1. **Code checks.** `npm run build`, `test:fast`, the gen selftest, and `town_dress_cut.py --check` /
   `landmark_cut.py --check`.
2. **Layouts and maps.** All layouts re-run, then all maps compiled.
3. **The one world compile** (about 3 h on this machine), then:
   - `--check-determinism --changed --base mainline overworld`: a full fallback here, because the world's own art
     changed;
   - `mode7_atlas.py --check-determinism`.
4. **Progression and balance.**
   - `npm run travel` and `grind-fit --check`: icon collision can move a route by a step.
   - `quest --strict --mutate --jobs 6`: the world map changes, so expect a cache miss and a live run of about
     23 min.
   - `--from-reset`, then `test:full`.
5. **Merge.** Fast-forward `mainline` and push.

## 4. Order

OWA-D lands first on the branch and needs no compile of its own. The icon import follows as soon as the sheets
arrive. The world compiles once, after both.
