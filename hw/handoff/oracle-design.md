# Oracle design: sword-only hold pipeline (grip record, angle solver, fist mask), 2026-12-13

Read-only design. `W` = `/Users/wlmmoor/personal/terminal-fantasy/.claude/worktrees/hw-p2-wrap` (HEAD 08776499); repo paths are relative to `W`.
Angles: 0 = screen-left, 90 = up, 180 = right, 270 = down. Coordinates: native px in the 80 x 80 cell, origin top-left, x right, y
down, continuous, a px centre at +0.5 (as `assets-src/gen/hero_hand.py:85`). "Computed" = my read-only one-liners over the committed
files with the repo's own twin (`HoldAtlas.placement`); "guess" is marked. Scope: families `sword` and `katana`, the slash set.

**Bottom line.** Keep A, B, E, F in reduced form; change C and D. The smallest mechanism that gives a visibly held sword is: (1) a
per-frame fist box for the weapon hand (the grip record), (2) a third atlas band holding that fist's own pixels, drawn over the sword
on `front` frames, with `back` frames left exactly as today, (3) a family-scoped, frame-keyed hold table (`bladeHold`) that replaces
the recorded grip only for sword and katana, solved from the record and an intent table, keeping today's placement wherever it
passes. For swords alone the placement work is small: 11 of the 312 current placements I checked fall outside the intent windows of
section 3 (computed, 12 classes, the slash bridges not checked; red_wizard `slash_strike` is one). The record and solver are worth
building because every later family reuses them. **Effort:** Medium (1-2 d) for WP1-WP6; Large (3 d+) if WP8 (redraws) is needed for many frames.

## 1. Verdict on A to F

- **A (grip record): sound, but invert who measures.** A vision model is poor at px coordinates and good at choosing among drawn
  candidates. The data already puts the grip on hand colour: 357 of 360 in-scope placements (READY counted in idle and in walk)
  are within 2 px of a hand-colour px (computed). So mechanics propose (the hand-colour blob at the current grip,
  `hero_hand.settle`, `hero_hand.py:146-162`), and the labeller confirms on an overlay: which numbered blob is the weapon hand's fist, is it closed, which of 16 arrows runs from the fist
  back to the elbow. Drop two labelled fields. "The range of blade directions the hand could hold" cannot be read from a 7 x 7 px
  fist; derive it from the forearm direction (section 3, H2). `can_hold` is derived, not labelled (section 2).
- **A, front or behind: keep D-HW40 as the rule.** The record stores where the fist sits against the torso (`side`), but it only
  proposes a per-frame exception; it never sets the layer (`docs/HERO_WEAPON_PLAN.md:1163`: do not decide the layer from the overlap).
- **B (solver): sound, with three changes.** (1) The fault is the perpendicular prior, `base = forearm + 90`
  (`hero_hand.py:206`), leaned at most 20 (`:28`) or 45 for the floor (`:198-200`): on an extended arm it gives a blade hanging down.
  Replace it with a window per action plus a wrist limit, with no perpendicular term. (2) "Smoothing" must not move a frame that is
  already right: pin those, solve only the rest (section 3). (3) The wind-up to strike step is over 90 degrees on 10 of 12 classes today
  (computed, 112.5 to 168.75); it is the cut itself. Continuity must exempt a step where the fist travels (section 6, G5).
- **C (occlusion): right storage, wrong generality.** Do not replace the `back` layer with a whole-body mask. `follow` copies the
  body's alpha to every sibling (`src/scenes/battle/weapon/HeroWeaponView.ts:193`), so pixels drawn twice (body, then over-sprite) get
  denser during the KO fade; a whole-body mask would double the whole figure. `back` already hides the hilt under the fist and needs
  no change. The fault is on `front`: the patch is cut round the recorded grip and angle (`assets-src/gen/hero_hw.py:430-445`), exists
  only for a recorded-front grip (`src/rendering/heroSheet.ts:67-68`) and is dropped for a moved grip
  (`src/scenes/battle/weapon/weaponHands.ts:77`): 49 of 144 in-scope front placements draw no patch (computed). Fix: one fist mask
  per frame, cut from the hand art, independent of grip and angle. The cell can also carry extra regions ("near arm in front of the
  blade"); I expect under 10 such frames (guess) and would add them only when an evaluator asks.
- **A simpler design, not the same result:** a sub-rectangle of the body texture as the over-sprite (no atlas change). The box also
  covers torso px and the guard. Rejected; it is the fallback if the atlas change is refused.
- **D (redraw): needed rarely for swords, and the paste-back needs a new importer hook.** The approved sheet is rebuilt byte for
  byte from renders (`hero_hw.py:546-556`), so a native-px paste cannot be made on `battle.png`. The existing redraw tool works in
  render px (`assets-src/gen/hero_hw_redraw.py:35-47`) and its `write` calls `hero_hw.record` (`:255-261`), which re-dumps
  `hero_hw.yaml` (`hero_hw.py:76-77`) and would drop its 87 comment lines (computed). Section 5 gives a native patch layer instead,
  and three cheaper fixes to try first.
- **E (gates): sound.** Section 6 gives thresholds. Add two the list lacks: non-sword placements identical before and after, and the
  runtime ground rule a no-op on every solved frame.
- **F (blind evaluation): sound; judge strips, not single frames** (motion needs neighbours), and discard an evaluator that misses
  the seeded controls. Three rounds conflicts with the SOP's one fix round (`docs/sop/hw-weapon-pose-review.sop.md`); see section 8.
- **Missing from A to F:** the hold must be family-scoped (today a `weaponHands` override moves every weapon); a home for the record
  that `hero_hw.py` never writes; the frame manifest's sheet-entry hash (`assets-src/gen/hero_hw_frames.py:94`); stub pixels painted
  beside fists (`~/temp/ff-game/review/hw-weapons-v3/00_SPRITE_DEFECTS.txt`, 59 rows per the handoff), which will show beside a sword.
- **Left out on purpose:** finger-level masks (palm behind, fingers in front), a depth split of the body, two-hand sword grips,
  per-shape holds, runtime interpolation, the heavy and thrust rows (great sword, rapier), any new hero frame.

## 2. Grip record

**Store:** `assets-src/gen/hero_hw_grip/<class>.json`, one file a class, written only by the new `assets-src/gen/hero_hw_grip.py`.
Nothing in `hero_hw.py`, `hero_hw_redraw.py` or the atlas build writes there, so `record` and `approve` cannot touch it. Example (values illustrative):

```json
{"class": "red_wizard", "version": 1, "frames": {"slash_strike": {
  "body": "1a2b3c4d", "source": "measured",
  "hands": {
    "lead": {"vis": "full", "fist": [12.5, 46.5], "box": [9, 43, 16, 50], "closed": true, "fore": 0.0, "side": "free", "px": 34},
    "rear": {"vis": "full", "fist": [57.5, 50.0], "box": [54, 47, 61, 53], "closed": true, "fore": 135.0, "side": "front", "px": 30}},
  "weapon": {"hand": "lead", "can_hold": true}, "over_extra": [], "label": {"by": ["L1", "L2"], "agree": true}}}}
```

| Field | Unit and meaning |
|---|---|
| `body` | the manifest's 8-hex digest of the frame's body cell (`hero_hw_frames.py:61-62`). A record whose digest differs from the atlas is stale and fails G1, so a redraw forces a re-measure |
| `source` | `measured` (a drawn key), `carried` (a bridge or drop: carried from key A, then re-measured on its own px), `alias` (with `of`) |
| `hands.lead`, `.rear` | D-HW40 names: lead = left-most fist in the image. `lead.fist.x < rear.fist.x` unless `crossed: true` with a note |
| `vis` | `full`, `partial`, `hidden` (H7: the point is inferred; no box, no mask, layer back) |
| `fist` | the fist blob's centre, native px, to 0.5 |
| `box` | `[x0, y0, x1, y1]`, inclusive px, the fist's tight box; each side 4 to 9 px |
| `closed` | the hand is drawn as a fist (not an open palm, a pointing hand, a hand holding a potion) |
| `fore` | direction the forearm points, elbow to fist, in the blade convention, on the 22.5 grid; `null` when not readable |
| `side` | `free` (fist outside the torso silhouette), `front` (drawn over the torso), `behind` (partly covered) |
| `px` | hand-colour px inside the box |
| `weapon.hand` | the hand `weapon-motion.yaml` `weaponHands` gives the frame's animation (`:434-455`); copied, never chosen here |
| `weapon.can_hold` | derived: `vis != hidden and closed and px >= 8` (`hero_hand.MIN_PX`, `hero_hand.py:26`); `"inferred"` when hidden |
| `over_extra` | `[{rect: [x0, y0, x1, y1], why}]`: body px drawn over the weapon besides the fist. Empty by default |

**Mechanical proposal and snap** (per visible hand; hand colours from `approved/<cls>/hw/battle.json` `hand_colours`, mask by
`hero_hand._mask`, `hero_hand.py:50-52`, dilated 1 px inside the opaque body so dither holes and the outline ring belong to the fist):
1. Seed = the current sword placement's grip for the weapon hand; for the other hand the nearest fist in
   `~/temp/ff-game/hw/hw-weapons-v3/hands/<cls>_labels.json` (use only its coordinates; the handoff says its layers are wrong).
2. `fist` = centroid of mask px within 3.5 px of the seed, iterated to a fixed point (at most 6 rounds). Reject when under 8 px lie
   within 5 px, or the fixed point is over 3 px from the seed.
3. `box` = tight box of mask px within 5 px of `fist`, each side clamped to 4..9.
4. The labeller sees the hero-only frame at 8x on magenta with every candidate box numbered, and 16 numbered arrows from each fist.
   It answers per hand: box number (or "none drawn"), `closed`, `vis`, `side`, the arrow that runs back along the forearm. `fore` = that
   arrow + 180. Two blind labellers per class; a third adjudicates when they differ in box, `closed`, `side`, or `fore` by over 22.5.
5. Sanity: `lead` left of `rear`; `fore` within 25 degrees (mod 180) of the importer's `fit.forearm` where the grip has one
   (`approved/red_wizard/hw/battle.json:1208-1226`), else a flag for the adjudicator; a box with fill under 0.45 or a side over 9 px is
   flagged "open?" and needs both labellers to say closed.

**Derived frames** (about 10 a class, beside about 20 labelled keys) get their own entries, measured on their own pixels. The seed is key A's fist carried through the bridge the way
grips are (`assets-src/gen/hero_drawn.py:6-10`), then steps 2-3 run on the bridge frame; a fist that moves over 5 px
(`hero_hand.BRIDGE_MOVE`, `hero_hand.py:143`) or fails step 2 goes to the labellers like a key. `closed`, `side` and `fore` are copied
from the nearer key (A for u = 0.35). Drops (`idle_b`, `kneel_b`) re-measure from A's fist. Aliases point at their source.

## 3. Angle solver

**Inputs:** the record; the intent table (`assets-src/gen/hero_hw_intent.yaml`, authoring data); the current placement of every
in-scope frame (`HoldAtlas.placement`, `assets-src/gen/hero_hw_poses.py:66-94`); the weapon atlas frames of every sword and katana
shape the class can equip; `weaponHands.animations` in playback order. **Output:** `assets-src/gen/hero_hw_hold/<cls>.json`:
per frame `{x, y, a, z, over, keep, body, why?, lock?}`. A `lock: true` row is hand-set and the solver leaves it.

**Candidates:** `a` in 0..31 (blade direction 11.25 x `a`, so the result is on the grid by construction); grip point = today's point
when it is inside the fist box, else the fist centre. **Hard limits:**
- H1 in the fist: the grip point is inside `box` and at most 2.5 px from `fist`.
- H2 wrist: with `fore` known, the blade is at most 112.5 degrees from `fore` (it never folds back over its own forearm); on
  `slash_strike` at most 67.5 (arm and blade make the line of the cut).
- H3 the intent window below. H4 ground and H5 visibility as gates G7 and G6, for every equippable shape, not only the longest.

**Intent table** (window read from the first angle clockwise through up to the second; "keep" = today's angle is the preferred one):

| Frames | Intent | Preferred | Hard window |
|---|---|---|---|
| `ready`, `idle_b` | guard, blade forward | keep, else 22.5 | 303.75 to 90 |
| `walk_a`, `walk_b` | carried | `ready`'s | 303.75 to 90, and within 45 of `ready` (black_mage, black_wizard: the accepted rotation, no 45 limit) |
| `run_a`, `run_b` | forward and level | 11.25 | 315 to 67.5 |
| `slash_b1` | leaving the guard | `ready`'s turned 0.35 toward the wind-up | within 45 of `ready` (`docs/HERO_WEAPON_PLAN.md:1151`) |
| `slash_wind` | cocked up and back | 123.75 | 56.25 to 191.25 |
| `slash_strike` | the cut lands toward the enemy | 337.5 | 315 to 33.75 |
| `slash_b2` | between strike and follow | midway | the arc strike to follow, widened 22.5 each side |
| `slash_follow` | blade low after the cut | keep, else 315 | 202.5 to 22.5 |
| `slash_b3` | back toward the guard | follow's turned 0.35 toward `ready` | the arc follow to `ready`, widened 22.5 |
| `cast_gather`, `cast_rise`, `cast`, `cast_release`, weapon in the resting hand | lowered at the side | keep, else 315 | 247.5 to 348.75; rise, cast, release equal |
| the same four, weapon in `ready`'s hand (warrior, knight, monk, master) | keeps the guard | `ready`'s | within 45 of `ready` |
| `kneel_in1` | leaving the guard | `ready`'s | within 45 of `ready` |
| `kneel_in2`, `kneel`, `kneel_b` | tip on the ground in front (`:1159`) | the angle that puts the longest blade's tip on row 77 | 258.75 to 326.25 |
| `hurt` | recoil, blade low or forward | keep, else 315 | 213.75 to 45 |
| `victory`, `victory_b`, weapon hand raised (fist above the shoulder row) | raised | 90 | 33.75 to 157.5 |
| `ready_gauge` | raised guard | 45 | 337.5 to 90 |
| `evade` | blade up, clear of the body | 90 | 11.25 to 123.75 |
| `defend`, `offhand`, `chant_b`, `item`, and `victory*` with the weapon hand low | resting hand | keep, else 303.75 | 123.75 to 348.75 |
| `down`; `attack`, `atk_*` | drop grip; aliases | `down` has no hold row; an alias takes its slash source's row | - |

Calibration (computed): today's placements outside these windows are red_wizard `slash_strike` 292.5; master `cast_rise` / `cast` /
`cast_release` 33.75 / 45 / 33.75 and `kneel_in2` / `kneel` / `kneel_b` 33.75 / 45 / 45; master and monk `item` 0; monk `victory`
22.5; ninja `evade` 326.25. The monk and master rows may be right for a pivoted body (`:1129`): an evaluator decides, and a
`lock` row with a `why` records the answer.

**Keep rule (no regression).** A frame whose current drawn placement (after its `weaponHands` override and the ground rule) meets H1-H5 is pinned: `keep: true`, the same point, angle and layer.
Back frames with `keep` render pixel-identical to today (no mask is drawn on `back`). Front frames with `keep` change only inside
the fist box (the new mask replaces the old patch); G11 proves it. **Order:** solve `ready` first and pin it in every animation that
shows it. Then per animation, a shortest-path pass over the unpinned frames in playback order (loops closed): cost = distance to the
preferred angle + 0.5 x distance to today's angle + 0.5 x the wrist excess over 90 + the step to each neighbour above 45; a step
G5 forbids is infeasible. When two pinned frames make a sequence infeasible, unpin the one further from its preferred angle and
report it. No feasible candidate on a frame means `can_hold` fails there: section 5.
**Layer:** `z` = the hand's layer (`weaponHands.ts:31-33`) or the frame's existing `z` exception in `weaponHands`; the solver
proposes a new `front` exception (never applies one) when a lead-hand frame has `side: front` and fails G6 on `back`.

## 4. Occlusion mechanism

**The mask** of a frame = opaque body px inside the weapon hand's `box` grown by 1 px that are hand-colour px or touch one
(8-neighbour), plus opaque body px inside each `over_extra` rect. It is cut at atlas-build time from the record and the built frame
(`hero_hw_grip.over_mask`), deterministic, and stored only as pixels. No mask for a hidden hand or a `back` hold.
The sword hilt fits it: the long sword's handle spans 4 px each side of its grip point and the guard sits 4 to 8 px ahead (read from
`assets/sprites/weapons-ai.png`, frame 0), so a fist of radius 4 hides the handle and leaves guard and pommel showing.

**Atlas** (`assets-src/gen/hero_hw_atlas.py`): a third band per class, the over band, same columns as the body and fist bands
(`:91-107`; the row test at `:92` becomes `3 * bands`). The fist band and `grips` are written exactly as today. New sheet key:
`"bladeHold": {"families": ["sword", "katana"], "overRow": N, "frames": {"<frame>": {"x", "y", "a", "z", "over"?: true}}}`, copied from
`hero_hw_hold/<cls>.json` after checking each row's `body` digest against the built frame. Packing (computed from the frame counts and
`MAX_ROWS` 51, `:64`): page 5 holds black_mage to red_mage (51 rows, 4080 px), page 6 the other five; red_wizard, thief and warrior
move to page 6. Still two pages.

**Runtime** (about 40 lines):
- `src/rendering/heroSheet.ts`: `HwSheetEntry.bladeHold?` (`:13-20`); `HeroSheetFrames.bladeHold?` and `overs: (Texture | null)[]`,
  sliced like `fists` (`:60-70`): `overs[i] = bladeHold.frames[pose]?.over ? at(bladeHold.overRow, i) : null`.
- New pure module `src/scenes/battle/weapon/bladeHold.ts`: `bladeHoldFor(hold, family, frame)` returns the row only when `family`
  is in `hold.families` and the frame has a row; `holdGrip(row)` = `{x, y, a, angle: a * 11.25, z}`.
- `HeroWeaponView.gripAt` (`:119-121`): try `bladeHoldFor(this.hero.bladeHold, this.item?.family, name)` first. A hit returns
  `{grip: holdGrip(row), patch: false, over: row.over ? overs[i] : null, anim, overridden: true}`; a miss is today's `handGrip`
  call unchanged. Both `show` and `boxAt` go through `gripAt`, so the lunge reach follows too.
- `HeroWeaponView.show` (`:68-73`): `fistTex` = when the placement is `front`: the hold's `over` texture if a hold applied, else
  today's expression. The `fist` sprite, `order` (`:172-185`), `follow`, the stone texture (`:75`) and `rebind` are unchanged.
- `placeAngled` (`:127-137`) is unchanged: holds, mid and carry grips already skip blades, and `restOnGround` stays as a safety that
  G7 proves is a no-op. The hold is keyed by frame, so live battle passing no animation (`partySpriteView.ts:97`) does not matter.
  That is valid because every in-scope frame has one weapon hand across the animations that show it: idle and walk use the same
  hand in all 12 classes (computed from `weapon-motion.yaml`); G9 fails if that stops being true.

**Python twin:** new `assets-src/gen/hero_hw_blade.py` (`hold_for`, `hold_grip`); `HoldAtlas.grip`, `placement` and `_layers`
(`hero_hw_poses.py:53-56`, `:66-94`, `:96-122`) take the hold first when the weapon's family (`self.families`) is opted in, and
`_layers` crops the over band instead of the fist band. `hero_weapon_visible.py` and `hero_weapon_lint.py` place through
`HoldAtlas`, so they follow with no edit.

**Other weapons.** A sheet without `bladeHold`, a family outside `families`, or a frame without a row takes today's path byte for
byte: recorded grip, `weaponHands` override, fist band patch. `weapon-motion.yaml` is not edited; the sword's `weaponHands`
angle and point overrides no longer apply to swords, and the keep rule has already carried their results into the hold table. A later family opts in with its own solved table (and its own key if its
angles differ); nothing else changes for it. G11 checks every non-opted class x weapon x frame placement and composite against a pre-change snapshot.

**Frame manifest and tests.** No hero frame, fist cell or grip entry changes, so all 600 `body.fist.grip` digests hold and no batch
is written for WP2-WP5. One line changes: `hero_hw_frames.py:94` adds `"bladeHold"` to the keys left out of the sheet-entry hash
(the baseline hashes were taken without it, so they still match); the manifest keys frames by name, so the re-pack is not a
change (`:23`). The hold and the over band are pinned by their own rebuild check (G14). Tests: `tests/helpers/hwFixtures.ts:37` has
no `bladeHold`, so `heroWeaponScene.test.ts:182-184` and the `weaponHands*` tests run unchanged; `tests/data/hwAtlas.test.ts:40`
adds `overs` to its in-page loop; new `tests/scenes/battle/weapon/bladeHold.test.ts` and `tests/data/hwBladeHoldParity.test.ts`
(the `hwGroundParity.test.ts` pattern).

## 5. Redraw step

**When.** A frame has no feasible candidate (section 3) or its weapon hand has `can_hold: false`. Try in this order:
1. **Another angle or point**: already exhausted by the solver; an evaluator may still ask for a `lock` row.
2. **The other hand**, only where D-HW40 allows it: a one-frame animation (`hurt`, `defend`, `offhand`, `chant_b`, `item`, `evade`,
   `ready_gauge`), or a whole animation when the other hand is closed on every frame (`:1134`). It is a `weaponHands` edit with a
   reason and it moves every weapon on that animation, so it needs the v4 sheets of that class re-reviewed. Never one frame inside
   an animation. Thief `defend` stays the user's open question (default: rear hand, lowered, as today).
3. **A hidden hand** (H7, `:1136`): no redraw; `back`, no mask, as today.
4. **Fist transplant** (local, deterministic): copy the class's own closed fist of the same hand from a donor frame (usually
   `ready`) over the open hand as a native patch. Same palette and style by construction.
5. **ChatGPT redraw**, only after the user's go-ahead (`HW_WRAP_HANDOFF.md`: ask before any new Drive submission).

**Native patch layer** (new; needed for 4 and 5): recipe `assets-src/gen/hero_hw_patch.yaml`, per class and key
`{file, sha256, region: [x0, y0, x1, y1], src, why}`; the file is an 80 x 80 RGBA PNG under `user_art/<cls>/hw/patch/` whose opaque
px replace the cell's px and whose #00FFFF px erase. `hero_hw.cut` applies it after `place` and before `fit_hands`
(`hero_hw.py:313`), from a new module `hero_hw_patch.py`. `hero_hw.yaml` is not edited and `record` is not run. The manifest batch
uses a third recipe name in `KEYED` (`assets-src/gen/hero_hw_frames_validate.py:10`), its frames `redrawn`.

**Contract for a ChatGPT redraw** (one key a job, packed by the scratch `fixpack_v3.py` with a `_pose` text):
- The prompt must say: the same figure and pose as image 5; change only the named hand (screen-left or screen-right) into a closed
  fist that grips a handle running in a stated direction given in words and as the marker rod; no weapon drawn; nothing else changes.
- The render is cut in a scratch copy of the repo to a native cell N; O is the current cell. It is never approved as a whole frame.
- Registration: the integer shift within 3 px that maximises the overlap of N's and O's alpha outside the hand zone (both fist
  boxes grown 6 px). Overlap (IoU) under 0.80 rejects the job: the model redrew the pose.
- Patch region P = the old and the new hand blobs dilated 2 px, inside the hand zone; at most 200 px and inside an 18 x 18 box.
  The result equals O at every px outside P (asserted).
- **Automatic rejection:** a patch colour outside the class's locked palette (black_mage has none: pin it first); on the 1 px ring
  round P, alpha agreeing on under 90 % of px or colour on under 70 %; the new fist failing section 2's snap, not `closed`, its centre
  over 4 px from the requested point, or `fore` over 30 degrees from the old one; any px of the head rows changed that was not a
  hand px in O; the count and positions of eye px (light islands enclosed by the face, the explorer's B6 measure) differing from O;
  the foot row or the figure's box changed by more than 2 px.
- At most one redraw round a frame; a rejected or failed frame goes to the user as an open item with both images.
The black mage's missing `cast` eyes are an importer loss, not a model fault (`explorer-drive-pipeline.md` B6); the same patch layer
restores them, outside the sword scope, if the user asks.

## 6. Mechanical checks (new tool `assets-src/gen/hero_hw_gates.py`; every opted-in class x shape x in-scope frame)

| Id | Pass condition |
|---|---|
| G1 record | every hold frame has a record whose `body` equals the atlas frame's digest; `lead.fist.x < rear.fist.x` unless `crossed`; `weapon.hand` equals the `weaponHands` hand of every animation showing the frame |
| G2 hilt in fist | the grip point is inside `box`, at most 2.5 px from `fist`, with at least 6 mask px within 3 px of it. A hidden hand: skipped, and `z` must be `back` |
| G3 wrist | `fore` known: blade within 112.5 degrees of `fore`; `slash_strike` within 67.5 |
| G4 intent | the angle is inside the frame's window (section 3), or the row is `lock` with a `why`. `slash_strike`: 315 to 33.75, so the tip is at least 0.7 blade lengths screen-left of the fist |
| G5 continuity | consecutive frames in playback order (loops closed): step at most 90, or the fist travelled at least 12 px, or `fore` turned by at least the step minus 45. `ready` into an animation with the same hand: at most 45. `cast_rise` = `cast` = `cast_release`. The grip point's offset from `fist` changes by at most 2 px between neighbours |
| G6 visible | blade px = weapon px over 5 px from the grip on the blade side. Uncovered blade px (by the body on `back`, by the mask on `front`) at least max(12 px, 40 %). Hilt px (within 5 px of the grip): at least 4 covered by the fist; on `front` at most 70 % covered. Stricter than V1's 25 % / 12 px (`hero_weapon_visible.py:34-38`) |
| G7 ground | lowest weapon px at most 4 px under row 77; `restOnGround` returns the placement unchanged. Kneel frames: the longest blade's tip between 6 px above and 4 px below row 77 |
| G8 mask | over-cell px are the body cell's px at the same place; all inside `box` grown 1 px or an `over_extra` rect; 8 to 81 px (120 with extra); one 8-connected piece a region; at least 60 % hand-colour; empty exactly when `z` is `back` or the hand is hidden |
| G9 layer | `z` = the hand's layer unless `weaponHands` or the hold row carries the exception with a `why`; each frame has one weapon hand across its animations |
| G10 parity | runtime and twin agree on frame index, x, y, `z` and over on/off for every case; the over cell's digest equals the twin's crop |
| G11 others | against a pre-change snapshot (`git archive` of 08776499): every non-opted placement and composite tile identical; every opted `keep` frame identical outside its fist box grown 1 px |
| G12 manifest | `hero_hw_frames.py check` passes with no new batch (WP2-WP5); with patches, one batch naming each patched key |
| G13 redraw | section 5's rejection list, run again on the approved sheet |
| G14 rebuild | `hero_hw_hold.py check` rebuilds every hold table and over cell byte for byte from records, intent and locks |

## 7. Work packages

| WP | One agent does | Inputs | Outputs and files touched | Verified by | Order |
|---|---|---|---|---|---|
| 0 | Baseline snapshot: every placement and composite tile of the v4 matrix at 08776499 | `W`, scratch `matrix.py`, `render.py` | scratch `~/temp/ff-game/hw/sword-v1/pre/` only | tile count = matrix units | first |
| 1 | Record tool: propose, snap, overlay sheets, `check` | section 2 | `assets-src/gen/hero_hw_grip.py`, `hero_hw_grip/` (empty), `tests/data/hwGripRecord.test.ts` | selftest on synthetic fists; proposals for 12 classes | parallel with 2, 3 |
| 1b | Labelling: 2 blind labellers a class plus an adjudicator, 12 classes in parallel | WP1 overlays | `hero_hw_grip/<cls>.json` | G1; disagreement list empty | after 1 |
| 2 | Over band, `bladeHold`, runtime and twin, on a 2-frame fixture table | section 4 | `hero_hw_atlas.py`, `hero_hw_frames.py:94`, `heroSheet.ts`, `bladeHold.ts`, `HeroWeaponView.ts`, `hero_hw_blade.py`, `hero_hw_poses.py`, 3 tests | new tests; G10, G11, G12 with an empty table | parallel with 1, 3 |
| 3 | Solver and intent table | section 3; mechanical proposals until 1b lands | `hero_hw_solve.py`, `hero_hw_intent.yaml`, `hero_hw_hold.py` (`check`) | selftest: red_wizard strike leaves 292.5; a passing frame stays `keep` | parallel with 1, 2 |
| 4 | Gates | section 6 | `hero_hw_gates.py`, `tests/data/hwBladeGates.test.ts` | selftest with one seeded failure a gate | parallel; needs the schemas of 1-3 |
| 5 | Integration: solve 12 classes, rebuild `battle_ai`, all gates, `npm run play` | 1b, 2, 3, 4 | `hero_hw_hold/<cls>.json`, `assets/sprites/battle-characters-ai*` | G1-G14, lint, manifest, play | serial, one agent |
| 6 | Review sheets and blind evaluation, with seeded wrong controls | WP5 build, scratch `render.py` | scratch sheets, findings JSON | controls caught; verdict a strip and frame | after 5 |
| 7 | Fix rounds: `lock` rows only, then WP5's gates and WP6 on the changed strips; at most 3 rounds | findings | `hero_hw_hold/<cls>.json` | fresh evaluators | after 6 |
| 8 | Patch layer, fist transplant, and (with the user's go-ahead) Drive jobs | frames WP7 could not fix | `hero_hw_patch.py`, `hero_hw_patch.yaml`, hook in `hero_hw.py`, `hero_hw_frames_validate.py:10`, a manifest batch | G13, G12, re-record (WP1), WP5 gates | build in parallel from WP5 on; run after 7 |
| 9 | Publish the flat review folder, D-HW41 entry, SOP rubric line for R3, AGENTS.md pointer | all | `docs/HERO_WEAPON_PLAN.md`, the SOP, `AGENTS.md`, `~/temp/ff-game/review/hw-sword-v1/` | the orchestrator views the key images | last |

Same files: WP5 and WP7 both write `hero_hw_hold/`; WP2 and WP8 touch different manifest files. Nothing else overlaps. New source
files stay under 250 lines (`HeroWeaponView.ts` is 207 today; the logic goes in `bladeHold.ts`).

## 8. Risks and open questions, with defaults

1. **Hand colours equal clothing colours** (the red wizard's glove browns are his trouser browns). The box bounds the mask. Default:
   accept; the labeller picks the box when the proposal merges two parts.
2. **Fists are 7 to 8 px wide; a short sword's handle may vanish under one.** G6's hilt rule catches it. Default: the grip point may
   sit up to 2.5 px off centre toward the blade; no per-shape hold unless G6 fails for a shape.
3. **One angle for every shape of the family set.** The gates run per shape. Default: pick the angle that passes all; flag a frame
   where none does.
4. **Double-drawn pixels during fades** (present today with the patch; the mask is at most 81 px) and **the page re-pack** (three
   classes move to page 6; the manifest and tests key by name). Default: accept both.
5. **Rounds.** The SOP allows one fix round; F asks for three. Default: three rounds for data-only `lock` fixes, one redraw round,
   always publish; record it as a new SOP revision.
6. **Drive use** needs the user's go-ahead a batch. Default: transplants first; send the user one list of Drive candidates.
7. **Painted weapon stubs beside the fist** (black_mage most) will show next to the sword. Default: erase by native patch only the
   stubs an evaluator flags on in-scope frames; leave the rest for the user's sprite review.
8. **Monk and master frames outside the windows** may be right for a pivoted body. Default: evaluators decide; `lock` with `why`.
9. **The one-frame ATB keys** are not read by today's engine (`src/scenes/battle/weapon/heroFrames.ts:8-10`). Default: solve and
    gate them, but they never block the publish; list them as tier 2 in the README.
10. **Vision labellers may disagree on `fore`.** Default: `fore: null` on disagreement; H2 is then skipped and G4 alone decides.
11. **Does the user want `ready`'s layer changed** (43 of 53 red_wizard frames are `back`)? Default: no; D-HW40's hand rule stands
    and only frames failing G6 get a proposed `front` exception.
