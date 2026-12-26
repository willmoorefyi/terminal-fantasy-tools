# Explorer briefing: pass HW weapon system, for a sword-only pipeline (read-only inventory, 2026-12-13)

Worktree `W` = `/Users/wlmmoor/personal/terminal-fantasy/.claude/worktrees/hw-p2-wrap` (branch `hw-p2-wrap`, HEAD `08776499`, clean before and
after). Repo paths below are relative to `W`. The only file written is this one. "Computed" = a read-only `python3 -I -B` one-liner
over the committed files. Angles: 0 = screen-left, 90 = up, 180 = right, 270 = down; heroes face screen-left.

## 1. Frames

- **Count.** 600 frames in all, but NOT 12 x 50 (computed from `assets/sprites/battle-characters-ai.json` `sheets["<cls>@hw"].poses`):
  47 frames / 26 drawn keys: thief, black_mage, black_wizard (slash, thrust, punch); monk, master (slash, flail, punch); white_mage,
  white_wizard (slash, heavy, punch). 53 / 29: warrior, knight, red_mage, red_wizard (slash, heavy, thrust, punch). 59 / 32: ninja.
- **Order** (one rule for all). Drawn keys in `assets-src/gen/hero_hw.py:40-44` `ORDER`, skipping profiles the class lacks: `ready cast
  hurt down victory kneel ready_gauge victory_b defend walk_a walk_b offhand chant_b item evade run_a run_b` (17 common), `slash_wind
  slash_strike slash_follow`, `heavy_raise heavy_strike heavy_follow`, `thrust_draw thrust_lunge thrust_recover`, `flail_wind
  flail_whirl flail_snap`, `punch_chamber punch_jab punch_recover`. Then derived frames (`assets-src/gen/hero_drawn.py:35-59`): `idle_b
  cast_gather cast_rise cast_release kneel_in1 kneel_in2 kneel_b`, `<p>_b1 <p>_b2 <p>_b3` per drawn profile, `attack atk_wind1
  atk_wind2 atk_mid atk_follow`.
- **Derived frames are code, not drawn** (`hero_drawn.py:1-17`): `<p>_b1` = ready -> k1 at u 0.35, `_b2` = k2 -> k3, `_b3` = k3 ->
  ready; `idle_b`, `kneel_b` = 1 px breathing drop; `cast_gather` = ready -> cast; `cast_rise`, `cast_release` = cast -> ready;
  `kneel_in1` = ready -> kneel; `kneel_in2` = kneel -> ready. Aliases: `attack` = `slash_strike`, `atk_wind1` = `slash_b1`,
  `atk_wind2` = `slash_wind`, `atk_mid` = `slash_b2`, `atk_follow` = `slash_follow`. A bridge's grip rides the same warp; its angle is
  key A's turned u of the way to B's.
- **Animations** (`assets/data/weapon-motion.yaml:435-455`; frame counts at 60 fps from `assets-src/gen/hero_hw_review.py:106-119` and
  `weapon-motion.yaml:26-33`):
  - idle: `ready` 30, `idle_b` 30. walk: `walk_a, ready, walk_b, ready` (8 each). run: `run_a, run_b` (6 each).
  - attack_slash (preview loop, `src/scenes/battle/weapon/profileChoreography.ts:37-49`): `ready` 12, `slash_b1` 4, `slash_wind` 8,
    `slash_strike` 6 (contact), `slash_b2` 4, `slash_follow` 10, `slash_b3` 4. attack_heavy: `heavy_b1, heavy_raise` 12, `heavy_strike`
    6, `heavy_b2, heavy_follow` 12, `heavy_b3`. attack_thrust: `thrust_b1, thrust_draw` 8, `thrust_lunge` 6, `thrust_b2,
    thrust_recover` 8, `thrust_b3`. attack_core: the five aliases.
  - cast: `ready, cast_gather, cast_rise, cast, cast_release`. kneel: `ready, kneel_in1, kneel_in2, kneel, kneel_b, kneel_in2,
    kneel_in1`. victory: `victory, victory_b`. One-frame: `hurt down ready_gauge defend offhand chant_b item evade`.
  - `walk_* run_* ready_gauge victory_b defend offhand chant_b item evade` are ATB keys "not read by today's engine"
    (`src/scenes/battle/weapon/heroFrames.ts:8-10`).
- **Size and anchor.** Cell 80 x 80 native px, soles on row 76 (`hero_hw.py:38`, atlas `footRow: 76`); ground line = row 77
  (`groundRule.ts:19-21`). The game draws 2 texture px per native px (`gripPlacement.ts:3-4`). No fixed foot x: READY is centred and
  every key's foot anchor is put on READY's, sliding at most 16 px (`hero_hw.py:403-427`). red_wizard READY is 70 px tall.
- **Files.** Runtime atlas `assets/sprites/battle-characters-ai.json`; hw sheets on page 5 `battle-characters-ai-5.png` (1920 x 4000,
  ten classes) and page 6 `-6.png` (white_mage, white_wizard); 24 columns a band row, body band at `row`, fist band at `fistRow`
  (`assets-src/gen/hero_hw_atlas.py:19,68-110`). Source sheets `assets-src/gen/approved/<cls>/hw/battle.png` + `battle.json` (8
  columns, drawn keys only; `grips.<key>` = `at, angle, z, hand, fit{forearm, offset, align}, fist[px]`). Renders
  `assets-src/gen/user_art/<cls>/hw/hw-<cls>-<job>.png`, listed with sha256, layout and `tool` in `assets-src/gen/hero_hw.yaml`
  `<cls>.renders`. Atlas build (do not run): `python3 -I assets-src/build_assets.py battle_ai` / `weapons_ai`.
- **Who drew what** (computed from `renders[].tool`). Every drawn key is from "ChatGPT (user Drive pipeline)" jobs (a1, a2, b1, b2,
  fixN), EXCEPT 19 jobs tagged "hand redraw (hero_hw_redraw.py, repair batch D)", made by an agent tool: black_wizard 7 jobs,
  white_mage 7, monk 4, red_mage 1 (28 key slots; the handoff says 27). Warrior, knight, thief, ninja, master, red_wizard,
  white_wizard, black_mage are ChatGPT only. black_mage / black_wizard `walk_a` are the newest ChatGPT renders (`fix4-walk`). The
  pre-HW sheets `assets-src/gen/approved/<cls>/battle.png` are Gemini (6 poses); they feed the non-hw pages and READY's scale.

## 2. Sword family

- **Families and profiles** (`weapon-motion.yaml:6-22`): `sword: slash`, `katana: slash`, `great_sword: heavy`, `rapier: thrust` (and
  `knife: thrust`). There is no `sabre` family: sabre, falchion and scimitar are `family: sword`, art shape `curved_sword`. D-HW40:
  blades are gripped at the hilt, the blade pointing away from the hand (`docs/HERO_WEAPON_PLAN.md:1108-1110`).
- **Items** (`assets/data/items.yaml`, computed): sword 18 (short_sword :75, iron, mythril, flame, ice_brand, coral, sabre :578,
  long_sword :595, scimitar, falchion, sun_blade, defender, vorpal, excalibur :1236, were, rune, dragon, bane); katana 2 (masamune
  :290, katana :1484); great_sword 1 (giant_sword :1452); rapier 1 (:58).
- **Masamune is usable by all 12 classes** (`items.yaml:298-310`). It is the only blade monk, master, white_mage, white_wizard,
  black_mage and black_wizard can equip.
- **Per class** (computed: item count, art shapes, attack row):
  - warrior: sword 14 (curved_sword, long_sword, short_sword, sun_blade) slash; masamune slash; giant_sword heavy; rapier thrust.
  - knight: sword 18 (adds defender, excalibur), same rest. red_mage: as warrior. red_wizard: sword 17 (adds defender), same rest.
  - ninja: sword 16 slash; katana + masamune slash; giant_sword heavy; rapier thrust.
  - thief: sword 6 (coral, sabre, scimitar, falchion, rune, dragon) slash; masamune slash; rapier thrust.
  - monk, master, white_mage, white_wizard, black_mage, black_wizard: masamune only, slash.
- **Art.** `assets-src/gen/weapons.yaml:21-55` maps item -> `shape` + recolour `ramp`. Shapes are cut by `assets-src/gen/weapon_cut.py`
  from the user's ChatGPT sheets `assets-src/gen/user_art/weapons/w1..w4.png` (`assets-src/gen/weapon_shapes.yaml:78-307`). Native
  size of the level frame (angle 0, blade pointing left) and grip point from its top-left, `assets/sprites/weapons-ai.json`
  `weapons.<id>.frames[0]` = `[x, y, w, h, gx, gy]`:

  | shape | w x h | grip gx, gy | shape | w x h | grip gx, gy |
  |---|---|---|---|---|---|
  | short_sword | 26 x 8 | 20, 4 | rapier | 37 x 12 | 29, 6 |
  | long_sword (12 recolours) | 34 x 11 | 29, 6 | masamune | 39 x 10 | 31, 4 |
  | curved_sword (sabre, falchion, scimitar) | 33 x 10 | 26, 4 | katana | 38 x 6 | 30, 3 |
  | sun_blade | 34 x 10 | 26, 5 | great_sword | 46 x 11 | 37, 6 |
  | defender, excalibur | 35 x 12 | 27, 6 | | | |

- **Grip point.** gx = blade length past the grip; w - gx (5 to 9 px) = handle and pommel behind it. The point is a 2 x 2 cyan dot the user's sheet draws on the grip; `weapon_cut.py:141-170` reads its centre and in-paints it. One point per shape, carried
  into every rotated frame.
- **Rotation.** 32 pre-rotated frames per weapon, 11.25 degrees apart (`weapon_cut.py:37`, `gripPlacement.ts:6-7`), turned about the
  grip with RotSprite (`weapon_cut.py:206-219`). Frame i points the blade at i x 11.25 degrees, so every label is a multiple of 11.25
  (33.75 = index 3, 292.5 = 26, 348.75 = 31). No finer step, no mirror. Each frame also has a stone-grey copy. Page
  `assets/sprites/weapons-ai.png`, 2048 x 977.

## 3. Placement data

- **`assets-src/gen/hero_hw.yaml`** (6110 lines). Per class: `grips` (hand overrides of the importer, 7-23 rows), optional
  `hand_colours`, `palette`, `mirror`, and `renders`. A `grips.<key>` row: `at: [x, y]` (cell native px), `angle`, `lock: true` (a
  person placed it), `placed: [n, n]`, optional `z`, `prior`, `second` (two-hand), `kind: none`, `stow: true`. A key with no row uses
  the grip the importer measured from the render's marker rod. This is NOT the runtime table: `hero_hw.py approve` writes the result to
  `approved/<cls>/hw/battle.json`, and the atlas build copies it to the atlas `grips.<frame>` = `{x, y, angle, a (index 0-31), z, hand,
  align, twoHand?, second?, drop?}` (`hero_hw_atlas.py:48-62`). Do not run `record`: it rewrites the file and drops its comments.
- **`assets/data/weapon-motion.yaml`**: `idleHold` :48 (staff; axe / hammer on the knight's kneel), `groundRule` :84 `{tolerance: 4,
  maxTurn: 67.5, slide: 2}` (every weapon), `midGrip` :95 (staff only), `carryGrip` :401 (hammer only), `weaponHands` :434:
  `classes.<cls>.<animation>` = `{weaponHand: lead|rear, frames: {<frame>: {at: [x, y], angle, z, why, inferred}}}`. `lead` =
  left-most hand, layer back; `rear` = right-most hand, layer front; a frame `z` is an exception and needs a `why`.
  **For a blade only `weaponHands` and `groundRule` move the recorded grip.**
- **Runtime** (`src/scenes/battle/weapon/`), in order:
  1. Frame name: `src/scenes/battle/partySpriteView.ts:77-83` resolves the weapon's profile (`src/data/heroProfiles.ts:59-69`) and maps
     the choreography poses (`profileChoreography.ts:15-24`): `atk_wind1` -> `slash_b1`; `atk_wind2`, `atk_mid` -> `slash_wind`;
     `attack` -> `slash_strike`; `atk_follow` -> `slash_follow`. **Fight plays the slash keys with a sword or katana, the heavy keys
     with the great sword, the thrust keys with the rapier.** `_b2` / `_b3` show only in the preview loop (inferred from the mapping).
  2. `HeroWeaponView.ts:57` `show` -> `:119` `gripAt` -> `weaponHands.ts:46-78` `handGrip`. The animation is the caller's if it lists
     the frame, else the one animation naming it, else `idle` (`:18-39`). Live battle passes none (`partySpriteView.ts:97`), so READY
     is always the idle frame. Layer = frame `z`, else the hand's. `at` replaces x, y; `angle` replaces the angle (index =
     round(angle / 11.25) mod 32); `inferred` forces back.
  3. `:127` `placeAngled`: holds, midGrip and carryGrip skip blades, so `gripPlacement.ts:36-44` `placeWeapon`: frame index = `g.a`,
     weapon top-left = (g.x - gx, g.y - gy) native, x 2. The weapon frame's grip point lands on the hero grip point.
  4. `groundRule.ts:24-70` (not on a `drop` grip): if the weapon's bottom edge is over 4 px under row 77, turn it about the grip
     toward level in 11.25 steps (at most 67.5), then slide up to 2 px along its axis.
  5. `:172-185` `order` sets the layer (section 4).
- **Python twins** (review sheets, lints): `assets-src/gen/hero_hw_hands.py:52-83`, `hero_hw_hold.py`, `hero_hw_mid.py`,
  `hero_hw_ground.py:38`, composed by `hero_hw_poses.py:66-94` `HoldAtlas.placement` over `hero_hw_review.py:38-79` `Atlas`. Parity with
  the runtime: `tests/data/hwGroundParity.test.ts`.
- **red_wizard, long_sword, every frame** (computed with `HoldAtlas.placement`: final grip x,y; drawn angle; layer B / F; `fist` =
  fist patch drawn; "rec" = recorded value where it differs).
  Recipe rows (`hero_hw.yaml:3591-3709`): cast, evade, heavy_follow, heavy_strike, item, kneel, ready, slash_follow, slash_wind,
  victory, victory_b (locked), chant_b `kind: none`, defend `stow: true`, walk_a / walk_b `z: back`. Hand rows
  (`weapon-motion.yaml:1031-1095`): rear for cast, defend, offhand, chant_b, item; lead for everything else.
  - idle (L): ready 24,39 67.5 B (rec 65, front) | idle_b 24,40 67.5 B
  - attack_slash (L): slash_b1 25,39 67.5 B | slash_wind 57,23 123.75 B | slash_strike 12.7,46.2 292.5 B (rec 295.82) | slash_b2
    14.8,47.2 303.75 B | slash_follow 49.7,54.5 326.25 F fist (`z: front` exception) | slash_b3 49.7,54.5 326.25 F fist
  - attack_heavy (L): heavy_b1 24,39 67.5 | heavy_raise 52.6,13 112.5 | heavy_strike 16.9,61.1 348.75 | heavy_b2 15.9,61.1 348.75 |
    heavy_follow 14.8,64.6 0 | heavy_b3 15.8,64.6 0; all B
  - attack_thrust (L): thrust_b1 25,39 67.5 | thrust_draw 25,38.6 67.5 | thrust_lunge 8.9,41.4 0 | thrust_b2 19.3,41.5 22.5 |
    thrust_recover 25.2,38.7 0 | thrust_b3 24.2,38.7 0; all B
  - attack_punch (L, all B): punch_b1 24,39 67.5 | chamber 27,38 0 (moved) | jab 8,39.6 337.5 | b2 12.9,37.4 315 | recover, b3 24.3,36.3 45
  - attack_core (L, all B): the aliases at their slash sources' point and angle; `atk_follow` is B where `slash_follow` is F
  - cast (R): cast_gather 52,50 292.5 F no fist (moved from 24,39 at 65) | cast_rise, cast, cast_release 56,52 292.5 F fist (rec 0)
  - kneel (L): kneel_in1 20,39 67.5 B | kneel_in2 18,56 303.75 B | kneel, kneel_b 14,56 303.75 B (rec 270, turned by the ground rule)
  - walk (L): walk_a 21.2,55.9 56.25 B | ready 24,39 67.5 B | walk_b 25.3,54.3 56.25 B. run (L): run_a 12.1,44.9 33.75 B | run_b
    32.3,47 11.25 B
  - hurt (L): 26,58 315 B (rec 212.24; override 303.75, then the ground rule). down: drop grip 7,74.6 at 0, back by the lead hand
    (the atlas records drops as front, `hero_hw_atlas.py:51-52`). victory (L): 21,9 90 B | victory_b 25,35 45 B
  - ready_gauge (L): 15.3,41.5 78.75 F fist (`z: front` exception) | evade (L): 32,47 22.5 B
  - defend (R): 57,51 292.5 F no fist (no recorded grip) | offhand (R): 61.1,45.2 123.75 F no fist (rec back) | chant_b (R): 48,45
    191.25 B inferred | item (R): 51.5,48 292.5 F no fist
  - Totals (computed): 43 of 53 frames draw the sword BEHIND the body, READY, the wind-up and the strike included, although 46 of
    the 50 recorded grips are `front`. The H8 rule (lead hand = back) puts them behind.

## 4. Layering

- The weapon and a fist patch are sibling sprites of the body (`HeroWeaponView.ts:1-7`). `back`: weapon under the whole body. `front`:
  body, then weapon, then the fist patch on top (`:172-185`).
- **A fist-over-hilt mechanism exists, but it is crude and often absent.** It is not a hand mask: the patch is every opaque body px
  within 3 px along the recorded blade line and 3 px across it round the recorded grip point (about 7 x 7 px, `hero_hw.py:430-445`),
  stored in the atlas fist band; a bridge's patch is re-cut on its own frame (`hero_hw_atlas.py:40-44`).
- It is drawn only when the RECORDED grip is `front` and not a drop (`src/rendering/heroSheet.ts:67-68`), the final layer is front,
  and the grip has no `at` override and is not `inferred` (`weaponHands.ts:77`, `HeroWeaponView.ts:68-73`).
- Gaps: a frame recorded `back` but drawn front has no patch (red_wizard offhand); a moved grip has none (cast_gather, defend, item),
  so the whole hilt lies over the hand; an `angle`-only override keeps the patch cut for the old angle; on the back layer the whole
  body covers the weapon, so a hilt can never sit in front of the palm and behind the fingers. No per-frame finger mask, depth
  split of the body or second hero layer exists: "fingers over the hilt" needs a new mechanism.

## 5. Mechanical checks (run from `W`; read-only apart from `__pycache__` unless `-B` is passed)

- `python3 -I -B assets-src/gen/hero_weapon_lint.py --all [--json FILE] [--sheet DIR]` (`hero_weapon_lint.py:1-27`). Per atlas frame
  with a grip, probe = long sword (hammer on heavy keys, claw on punch): W1 error grip over 1.5 px from glove px; W2 warn no hand
  found; W3 error blade off the forearm's across / along line (skipped for `locked` grips); W4 warn front blade over the head; W5
  warn weapon in the back fist; W6 error blade through the floor; W7 warn over 90 degrees between loop neighbours; W8 warn over 165
  between sequence neighbours; W9 warn enclosed hole; W10 warn hair-band colour drift; V1 error visibility. `--sheet` writes flagged
  frames at 4x. Last gate: 0 errors, 215 frames with warnings.
- V1 = `assets-src/gen/hero_weapon_visible.py` (`:1-18`, `:34-38`): every class x art shape it can equip x animation x frame, placed
  by the review twins; fails when the weapon shows under 25 % AND under 12 px outside the body, or under 10 %; px within 4 px of the
  grip and dark px on the body's rim do not count. Visibility only: not the fist, not the layer. Handoff: lenient for small weapons.
- `python3 -I -B assets-src/gen/hero_hw_frames.py check` (`hero_hw_frames.py:1-27`): `hero_hw_frames.json` pins all 600 frames by
  sha1 of body cell, fist cell and grip entry, plus `weapons-ai.{json,png}` and every non-hw page. A change to a hero frame, a
  recorded grip or the weapon atlas fails until a new batch entry is written (`write --batch ID --pre-root DIR`). 23 batches so
  far. `weapon-motion.yaml` is NOT pinned.
- `npx vitest run tests/scenes/battle/weapon/ tests/data/hwGroundParity.test.ts tests/data/hwVisible.test.ts
  tests/data/hwAtlas.test.ts tests/data/hwBatchD.test.ts tests/data/hwBridgeRows.test.ts` (341 tests, 14 files at the tip):
  - `weaponHands`: animation lookup, overrides, no patch on a moved / inferred grip; real data: one hand per animation, every frame
    on that hand's layer unless it has `z` + `why`. `weaponHandsWalk`: warrior / knight walk in the lead hand behind the body;
    their cast at most 45 degrees a frame from READY. `groundRule`, `idleHold`, `midGrip`, `carryGrip`: the ground rule's limits,
    staff and hammer holds. `hwPure`, `heroWeaponScene`, `nunchakuFrames`: placement maths, the overlay following the body.
  - `hwAtlas`: every frame, fist and grip inside its page; a weapon frame for every equippable weapon at every gripping frame.
    `hwGroundParity`: runtime = Python twin. `hwVisible`: V1 selftest + all data. `hwBatchD`, `hwBridgeRows`: redraw and bridge selftests.
- Full gate (handoff): `npm run play -- --maxWorkers=4 --minWorkers=1`. All five in one script: scratch `tools/gates_final.sh`.
  No check asserts that a hilt sits inside the fist or that a strike points at the target (W1, W3 are closest; W3 skips locked grips).

## 6. Review tooling

Scratch tools in `/Users/wlmmoor/temp/ff-game/hw/hw-weapons-v4/tools/` (copy, do not modify; run with `python3 -I -B`):
- `matrix.py <worktree> <out matrix.json> [class,...]`: the (class, family) units and one representative weapon per art shape. No image.
- `render.py <worktree> <matrix.json> <out dir> [--only cls,cls] [--units file,file] [--zoom N]`: one flat PNG per (class, family[,
  extra weapon]), `<cls>__<family>[__<weapon>].png`, and `<cls>__overview.png`; rows = animations in playback order, only the attack
  that family plays; magenta, cyan ground line; composed by the repo's `HoldAtlas`. 4x if the sheet stays under 5000 px, else 3x
  (`render.py:50-51`); v4 was published at 3x (12 sheet px = 4 native px). Tile label (`render.py:180-205`): `key angle F|B L|R [inf]`.
- `below_count.py <worktree> <matrix.json> <out.json>`: placements over 1 px under the ground. `fb_rows4.py <render module>
  <worktree|archive> <plan.json> <out dir> plan|win|render [win.json]`: before / after strips.
- `images4.py <worktree> <S dir> <P dir>`: `00_FEEDBACK_<cls>.png`, `00_HAND_RULES_ALL_*`, `00_STAFF_ALL`, `00_SUMMARY`, `00_HAMMER_ALL`.
  `publish4.py <worktree> <S dir> <P dir>`: `00_VERDICTS.tsv`, `00_FINDINGS.tsv`, `00_README.txt`.
- `hands.py <worktree> <out dir> [--only cls,cls]`: the hand sheets below. The other 30-odd scripts there were not read (UNVERIFIED).
- In the repo: `python3 -I -B assets-src/gen/hero_hw_poses.py <classes> --out DIR [--weapon ID]`: every drawn key, 4x, magenta.

Hand sheets in `/Users/wlmmoor/temp/ff-game/hw/hw-weapons-v3/hands/` (four files a class):
- `<cls>_hands_1.png`, `_2.png` (red_wizard 3166 x 4236, 3166 x 3638): key frames only, hero without weapon at 6x on magenta, a grid
  every 8 native px numbered in cell coordinates, the recorded grip as a yellow cross.
- `<cls>_grips.json`: the labellers' form: per key `cell, at, angle, z, drop, stow, lock, second, recipe_row, animations, label{}`.
- `<cls>_labels.json`: the answers. `animations.<a>.pinned_hand` + `why`; `keys.<key or ready@anim>` = `{animation, weapon_hand,
  hand_visible, layer, recorded_at, recorded_z, on_pinned_fist, proposed_at, inferred, proposed_z, confidence, note}`; `bridges`;
  `hidden_weapon[{key, free_hand, free_fist_at, layer}]`; `needs_art`; `art_defects`.
- **Handoff: the fist coordinates are useful; the `layer` values and the warrior / knight walk hand are wrong.** They predate the
  screen-side rule: red_wizard `ready@idle` says `layer: front`; the data now draws it back.

## 7. Standing rules for review files (`AGENTS.md:250-263`, quoted)

> - Review sprites as flat PNGs: one PNG per character showing all its poses at once, each labelled, nearest-neighbour upscaled.
> - Background black or magenta (#FF00FF).
> - All of a batch's review files go in ONE folder, `~/temp/ff-game/review/<batch>/`, with no subfolders.
> - No GIF-only reviews (a GIF may sit beside the PNGs). [...]
> - Weapon-holding pose batches [...] follow `docs/sop/hw-weapon-pose-review.sop.md`: a scripted matrix and sheets, at most two
>   adversarial review passes and one data-only fix round, and the run always publishes its previews [...].
> - Weapon placement follows "Weapon placement rules: the current set (consolidated 2026-12-13)", D-HW40 [...].

SOP rubric v4 (`docs/sop/hw-weapon-pose-review.sop.md:83-97`): R1 handling, R3 in the fist, R4 layer by hand side, R5 never
disappears, R6 motion (over 90 degrees a frame), R7 ground (over 4 px), R8 face (minor at most).

## 8. Known sword findings (v4)

Source: `/Users/wlmmoor/temp/ff-game/review/hw-weapons-v4/00_FINDINGS.tsv` (60 rows), `00_README.txt`. Warrior, knight: no sword row.
- OPEN blocker, pass 2, thief, rapier (also sword, katana), `defend` (R3): the point-down weapon hangs between two empty fists, its
  grip over the eye and cheek, 4-5 px right of the screen-left fist. (Pass 1: not drawn at all.) The user was asked which hand.
- OPEN blocker, pass 2, white_wizard, katana, `slash_follow` (R5): blade behind the robe while its fist is in front; only a tip and
  a 2 px hilt nub show; it reappears on `slash_b3`.
- OPEN blocker, pass 2, red_mage, sword (also knife, large dagger; partly rapier, katana, sabre, iron_sword, sun_blade), `hurt`
  (R5): behind the body at 213.75 B L, only a pommel nub shows.
- FIXED blocker, pass 1, white_mage and white_wizard, katana, `slash_wind`: blade hidden behind the hood (B, 123.75); now in front.
  Pass 2 minor (R8): it crosses the middle of the face.
- FIXED blocker, pass 1, red_wizard, great_sword (also every sword shape, katana, rapier), the four cast frames: blade level across
  the coat at belt height, "tucked through the belt"; now 292.5. Same on `defend` and `item` (row: sword), now 292.5.
- Minor, pass 1, R6 (a big one-frame step from `slash_wind` to `slash_strike`): thief sword and katana 90 -> 326.25; black_mage
  katana 135 -> 337.5; black_wizard katana 123.75 -> 337.5; red_wizard sword, katana 123.75 -> 292.5 (and great_sword raise -> strike).
- Minor: monk katana `kneel_in2` (11.25 -> 270) and `chant_b` (only guard and tip show); master katana `ready` in the walk (layer
  flipped each step; pass 2 says fixed); white_wizard katana `slash_b3` (guard under the fist, handle out, blade back along the
  forearm); red_mage `hurt` (pass 1, with knife); red_mage sword `chant_b` (level at the belt, 348.75 F R); red_wizard sword
  `chant_b` (level behind the hip from a hidden hand, 191.25 B R inf).
- Art: red_wizard `sword__defender` `kneel_in1`, a see-through hole inside the Defender's hilt (weapon art). Hero art leftovers beside
  a held blade: red_wizard `ready_gauge`, `walk_b`, `slash_follow`, `heavy_raise` (`hands/red_wizard_labels.json` `art_defects`).

**"slash_strike 292.5 B L" (red_wizard).** Label = frame, drawn angle, layer, hand (`render.py:180-205`).
- 292.5: no `weapon-motion.yaml` row and no `hero_hw.yaml` `grips` row touches this frame. It is the importer's measured grip,
  `assets-src/gen/approved/red_wizard/hw/battle.json:1208-1226`: `at [12.69, 46.19]`, `angle 295.82`, `fit {forearm 175.82, offset
  30.0, align perp}`. The atlas stores index 26, and 26 x 11.25 = 292.5. Why 295.82 (`assets-src/gen/hero_hand.py:180-217`): the
  blade is set across the fist, forearm line 175.82 + 90 = 265.82 (almost straight down), then leaned toward the brief's 330
  (`hero_hw.py:54`). The normal lean cap is 20 (`hero_hand.py:28`); the recorded 30 fits the floor rule leaning further so a 32 px
  probe blade stays above the feet row (inferred from the numbers, not re-run). Result: 37.5 degrees short of the brief, steeply down.
- B: `weapon-motion.yaml:1033-1034` `attack_slash: {weaponHand: lead}`, and lead = back (`weaponHands.ts:31-33`). The recorded grip is
  `z: front`; the hand rule overrides it, so the strike blade is under the body with no fist patch.
- L: that row's `weaponHand: lead` (the left-most hand).
