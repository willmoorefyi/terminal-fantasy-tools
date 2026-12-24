# Oracle design: the hold pipeline for every other weapon family, 2026-12-13
Read-only design. `W` = `/Users/wlmmoor/personal/terminal-fantasy/.claude/worktrees/hw-sword` (HEAD 628c1e98 plus fix round 2's uncommitted work); repo paths are relative to
`W`. Angles: 0 = screen-left (the enemy), 90 = up, 180 = right, 270 = down; a weapon's angle is the direction of its FAR END from the hand (blade tip, hammer head,
staff head, claw tines). "Computed" = my read-only one-liners over the committed data; "viewed" = the v4 sheets in `~/temp/ff-game/review/hw-weapons-v4/`; "guess" is
marked. Rulings R1-R22 stand for every family.

**Bottom line.** Six of the seven remaining families are gripped at the art's own grip point with the far end away from the hand, so they reuse the record, solver,
gates and fist mask with an intent table of their own. Only the staff (mid grip, planted hold) and the nunchaku (named frames, no angle) need new placement code.
Generalise once (WP F0: several hold tables a sheet; a hit bypasses `idleHold`, `midGrip`, `carryGrip`), label the 66 attack keys the sword pass skipped, then go family
by family. The hammer complaint is the carry grip (D-HW39): retire it and a hammer is held as the axes already are. **Effort:** Medium, about 5 to 6 h of wall time with
agents in parallel; the cut line if the night runs short is after the knives (section 6).

**Assumptions.** (1) Fix round 2 lands first, or the code packages run in a sibling worktree cut from `hw-sword` and merge after it. (2) A frame's weapon hand is the
same for every family (`weaponHands` is per class and animation, `weapon-motion.yaml:434`), so one over band serves every table. (3) Walk, run and the one-frame ATB
keys stay tier 2 (`heroFrames.ts:8-10`): solved, gated, never blocking. (4) No Drive job tonight: a loose hand is fixed by angle, then a fist transplant (R7).

## 1. Families as the data has them (computed: `items.yaml`, `weapon-motion.yaml:6-22`, `weapons-ai.json` frame 0 = level, far end left)
| Family (profile = drawn keys) | Art shapes: w x h, grip gx,gy (px behind the grip) | Classes | Group |
|---|---|---|---|
| hammer (heavy) | hammer 45x16, 36,8 (9); thor_hammer 50x17, 35,8 (15) | warrior, knight, ninja, white_mage, white_wizard (thor: knight, ninja, white_wizard) | `haft` |
| axe (heavy) | axe 46x17, 37,7 (9); great_axe 62x17, 49,8 (13); light_axe 50x17, 34,8 (16) | warrior, knight, ninja | `haft` |
| great_sword (heavy) | great_sword 46x11, 37,6 (9) | warrior, knight, ninja, red_mage, red_wizard | `great` |
| staff (bludgeon, which plays the slash keys: `heroProfiles.ts:27-29`) | staff 57x6, 50,3; rod lengthened to 57x11, 49,5 (heal, mage, wizard staff) | all but thief (11) | `staff` |
| rapier (thrust) | rapier 37x12, 29,6 (8) | warrior, knight, thief, ninja, red_mage, red_wizard | `rapier` |
| knife (thrust) | knife 16x7, 13,4 (3); dagger 21x9, 16,4 (5) | those six, black_mage, black_wizard | `knife` |
| claw (punch) | claw 14x11, 12,6 (2) | knight, ninja, red_wizard, black_wizard; NOT monk or master | `claw` |
| nunchaku (flail) | 5 named frames, never rotated: rest 9x20, wind 17x32, whirl_a and whirl_b 26x18, snap 33x6; each has its grip point | ninja, monk, master | `nunchaku` |

Missed by the user's list: `great_sword`; `katana` is done with the swords. `spear, bow, gun, instrument, tome, tool` are in `families` with no item and no art: out of
scope. The `sword: thrust` overrides (`weapon-motion.yaml:1118-1121`) name copy classes with no `@hw` sheet, and the view resolves profiles by the sheet's class
(`partySpriteView.ts:81`), so no sword plays the thrust keys (guess: ever). The punch keys of the 8 classes without claws are bare hands and need nothing.

## 2. Handling models and intent tables
A group's intent file overlays the sword's (section 3). Frames not listed keep the sword row of `hero_hw_intent.yaml`: walk within 45 of `ready`; `b1` and `kneel_in1`
within 45 of `ready`; `b2`, `b3` on the arc between their keys widened 22.5; `hurt`, `victory`, `evade`, `ready_gauge`, `defend`, the resting hand. `keep` = today's
angle while inside the window.

### 2.1 `haft`: hammer and axe (viewed: `00_HAMMER_ALL.png`, `warrior__axe.png`)
- **Fault today.** Idle and walk place the hammer by `carryGrip` (fraction 0.8, `weapon-motion.yaml:401-415`): the head sits on the fist, the haft hides behind the
  body, and `heavy_b1` pops to the haft grip. The axes have no carry and read as held at 22.5.
- **Grip and axis.** The art's grip point (the lowest quarter to third of the haft) in the weapon fist on every frame, never slid toward the head. The fist covers at
  least 4 px of haft; the butt may show behind it. The head leaves the thumb side, at most 112.5 from `fore`; no "continues the arm" clause.
- **Two fists.** Every heavy key records a second fist (computed: 7 classes x 3 keys have `second`). The haft runs through both: the weapon fist at the grip, the second
  fist between it and the head, at most 3 px off the axis; the two fists' line gives the angle within 22.5. It is an automatic `two_hand` row (R17).
- **Must show, and where the head is.** The head (at least 60 % of the far 12 px) and the haft from the outer fist outward (within 7 px). Raise: the head above the
  hero's head, over or behind the fists. Strike: screen-left of both fists by at least 0.7 of the haft, between hand height and the ground. Follow: on the ground line
  in front (its low edge 3 px above to 2 px under).

| Frames | Intent | Preferred | Hard window |
|---|---|---|---|
| `ready`, `idle_b` | carried at the guard, head up-forward | keep, else 45 | 0 to 101.25 |
| `run_a`, `run_b` | head forward | 22.5 | 315 to 90 |
| `heavy_raise` | overhead, head up and back | the two-fist line, else 112.5 | 67.5 to 157.5 |
| `heavy_strike` | the head comes down on the enemy | the two-fist line, else 0 | 315 to 33.75 |
| `heavy_follow` | head on the ground in front | `tip` (the head's low edge on the line) | 303.75 to 11.25 |
| cast, resting hand | lowered, head toward the ground in front | keep, else 315 | 247.5 to 348.75 |
| `kneel_in2`, `kneel`, `kneel_b` | head rests on the ground in front | `tip` | 258.75 to 348.75 (the knight's planted haft, D-HW36, may stay as a `plant` lock row) |

`great` (great sword) is this table with `families: [great_sword]`, no head clause, and the sword's own kneel row.

### 2.2 `staff` (viewed: `00_STAFF_ALL.png`, `black_mage__staff.png` at 4x)
- **Faults today.** Black mage `ready` in the walk (33.75 B L): the pole lies on the forearm's line and its lower half is behind the body, so it reads as a short stick
  on the back of a fist. `cast_gather` (123.75 F R): the rear hand is drawn open, fingers down, and the pole is pasted over it. A moved
  grip draws no fist patch (`weaponHands.ts:77`); an unmoved one's patch is cut for the recorded angle, not the staff's.
- **Two holds.** PLANTED (`ready`, `idle_b`, `kneel_in1`, `kneel_in2`, `kneel`, `kneel_b`): upright, the foot on the ground line, the pole through the fist wherever the
  fist is, at least 6 px of pole above it. MID (every other frame): the fist at 0.5 of the pole on every frame; the head stays the head (a directed angle, never end for
  end); the pole turns about the fist.
- **Axis.** A pole crosses the palm: its line is at least 33.75 off the forearm's line (mod 180). Not checked on a planted row (the ground carries the pole, so a
  resting hand reads as holding) or where `fore` is null.
- **Must show.** Pole on BOTH sides of the fist (each side within 7 px of it; together at least 60 % of the pole); `defend` and `offhand` may show one side (D-HW40). On
  `front` the fist mask over the pole.
- **How a blind judge tells a correct hold.** Planted: the foot touches the cyan line, the pole is upright and unbroken, a hand is on it below the head. Mid: about
  equal pole each side of one fist, fingers over the pole or the pole coming out of both sides of the fist, the same end the head from tile to tile, the pole never
  along its own forearm.

| Frames | Intent | Preferred | Hard window (head direction) |
|---|---|---|---|
| the six planted frames | planted | 90, `plant` | 78.75 to 101.25 |
| `ready@walk`, `walk_a`, `walk_b` | carried upright at the middle | 78.75 | 45 to 135; the three within 22.5 of each other |
| `run_a`, `run_b` | carried, head forward-up | 45 | 0 to 135 |
| `slash_b1` / `slash_wind` | lifting off the ground / head up and back | 101.25 / 112.5 | 45 to 135 / 56.25 to 191.25 |
| `slash_strike` | the leading end forward and down at the enemy | 337.5 | 326.25 to 45 |
| `slash_follow` | head low in front | keep, else 315 | 270 to 348.75 |
| cast, hand = `ready`'s / resting hand | diagonal, head up / diagonal at the side | keep, else 67.5 / keep, else 123.75 | 33.75 to 146.25; rise = cast = release |
| `hurt`, `evade`, `ready_gauge`, `defend`, `offhand`, `chant_b`, `item`, `victory*` | mid grip | keep, else 45 (`victory` raised: 135) | any direction that passes the axis, ground and visibility rules |

### 2.3 `rapier`, `knife` (viewed: `thief__knife.png`), `claw` (`knight__claw.png`), `nunchaku` (`monk__nunchaku.png`)
- **Rapier, knife.** Grip and axis as the sword. `thrust_draw` 0 (326.25 to 45); `thrust_lunge` 0 (337.5 to 22.5, and within 33.75 of `fore`: the blade continues the
  arm); `thrust_recover` keep, else 11.25 (315 to 67.5).
- **Knife: what differs from a sword.** 13 to 16 px of blade and 3 to 5 px of handle: the fist hides the whole handle and leaves about 8 px of blade. So the grip point
  may sit up to 3 px toward the blade edge of the fist; the blade shows from 5 px out with no gap over 1 px; at least 60 % of it and 8 px show. A `back` hold across the
  torso fails these numbers by design.
- **Thief.** At rest his weapon hand is the low rear hand at the hip while the raised lead fist is empty (viewed), and his thrust uses the lead hand
  (`weapon-motion.yaml:584-585`). Default tonight: keep the rear hand, blade forward and clear of the thigh, and render the lead-fist variant (idle, walk) as a proposal
  sheet (question U2); it needs the `hands` parameter, onto a `back` layer only.
- **Claw.** Worn on the weapon fist: the art's grip (2 px from the claw's back edge) on the fist centre or up to 3.5 px toward the knuckles; the tines continue the
  forearm on every frame (within 33.75 of `fore`; the window alone where `fore` is null). The fist covers the base; at least 60 % of the tines show, from 5 px out.
  Resting frames prefer `fore`; `punch_chamber` 0 (315 to 67.5); `punch_jab` 0 (337.5 to 22.5, within 22.5 of `fore`); `punch_recover` keep, else 11.25 (315 to 67.5).
- **Nunchaku.** One handle in the weapon fist: each named frame's grip point is on the held handle and goes in the fist, which covers at least 4 px of it. The free
  handle is where the drawn frame puts it (`gripPlacement.ts:53-60`): `rest` (every resting frame and `flail_b1`): both handles hang folded 17 px below the fist;
  `flail_wind`: swung up and back over the fist; `flail_whirl`: two frames alternating, circling below and beside the fist; `flail_b2`, `flail_snap`, `flail_b3`: chain
  taut, the free handle level and screen-left of the fist. No angle to solve: a row is the point, the layer and the mask. Ground: at most 2 px under the line.

## 3. What generalises, parameters, new code
**No change:** the record format, snap and labelling flow; `over_mask` and the over band; the keep rule, the shortest-path solve, lock rows, `loose_hand`; G1 and G9 to
G14; the patch layer (it already paints derived frames, `hero_hw_patch.py:100-135`).

**Parameters** (keys of a group's intent file; `-` = not set; mask limits are the sword's for every group):

| Parameter | great | haft | rapier | knife | staff | claw | nunchaku |
|---|---|---|---|---|---|---|---|
| `families` | great_sword | hammer, axe | rapier | knife | staff | claw | nunchaku |
| `model` | hilt | haft | hilt | hilt | pole | hilt | named |
| `grip.mid` (fist's place from the foot) | - | - | - | - | 0.5 | - | - |
| `plant` frames, `minHead` | - | lock rows only, 16 | - | - | section 2.2, 6 | - | - |
| `limits.fist.reach` | 2.5 | 2.5 | 2.5 | 3.0 | 2.5 (to the axis when planted) | 3.5 | 2.5 |
| `limits.wrist` | max 112.5 | max 112.5 | max 112.5 | max 112.5 | cross 33.75 | max 33.75 | - |
| `limits.arm.frames` | - | - | lunge 33.75 | lunge 33.75 | - | jab 22.5 | - |
| `limits.visible` hilt, minPx, share, run | 5, 12, 0.4, 0.4 | same | same | 3, 8, 0.6, 0.6 | 5, 12, 0.6, both sides | 3, 8, 0.6, 0.5 | whole sprite 0.6 |
| `limits.visible.head` len, show | - | 12, 0.6 | - | - | 8, 0.6 | - | - |
| `limits.depth` start, gap | 7, 3 | 7, 3 | 7, 3 | 5, 1 | 7, 3 each side | 5, 1 | - |
| `twoFist` frames; apart, off-axis px | heavy keys; 16, 3 | heavy keys; 16, 3 | - | - | - | - | - |
| `today.without` / `hands` (class, animation: hand) | - | carryGrip / - | - | - / thief proposal | - | - | - |

**New code (module, function).**
- Intent overlay: `hero_hw_solve_intent.load(path)` reads `base:` (the sword file), then the group's `families`, `model`, `playback` (its attack row replaces
  `attack_slash`), `limits` (deep merge) and `rules` (the group's first; a base rule whose frames are all outside the group's playback is dropped). Files
  `assets-src/gen/hero_hw_intent_<group>.yaml`. Tables: `hero_hw_blade_hold.py solve|check --group G` writes `hero_hw_hold/<G>/<cls>.json`; the sword tables stay where
  they are; `check` (G14) walks every group.
- Record tool: `hero_hw_grip_propose.scope(keys, profiles)` (it drops `OTHER_PROFILES` today, `:46,54-60`); `Env.weapon` takes the profile's seed weapon (hammer, knife,
  claw; the recorded grip for the nunchaku) and seeds the recorded `second` fist; `hero_hw_grip_apply.write(..., add=True)` adds frames and leaves every existing
  frame's bytes alone.
- Solver inputs: `hero_hw_solve_inputs.Inputs.shapes` applies `grip.mid` with `hero_hw_mid.mid_frames` and lists the named frames for `model: named`; `Inputs.todays`
  reads today's placement with `today.without` switched off and, for `pole`, as (fist point, angle, planted); a key `ready@walk` reads `ready`'s cell and record.
- Rules: one new module a model, dispatched from `hero_hw_gates_rules.faults` by `intent.model`, so families do not edit shared files: `hero_hw_gates_haft.py` (`head`,
  `two_fist`; `hero_hw_gates_blade.two_hand` accepts a solver-written row on `twoFist` frames), `hero_hw_gates_pole.py` (`on_shaft`, `cross`, `both_sides`, `planted`;
  `hero_hw_gates_blade.geometry` takes an optional weapon top-left, so a planted pole is measured from the fist), `hero_hw_gates_named.py` (`visible_named`).
- Atlas: `hero_hw_blade.sheet_hold` returns the sword table plus `groups: [{name, families, frames, mid?, minHead?}]`; a row may say `plant: true`; a frame's over cell
  is cut when any group's row says `over` (`hero_hw_atlas.py:118-141`).
- Runtime, about 50 lines. `bladeHold.ts`: `BladeHold.groups`, `BladeHoldRow.plant`; `bladeHoldFor` finds the group by family and tries `<frame>@<anim>` before
  `<frame>`; `bladeGrip` returns the group's `mid` and `minHead`; new pure `placeHold(g, held, frames, scale, foot, rule)`: a `plant` row calls `idleHold.placeHeld` at
  the row's angle, else `midGrip.midFramesCached` when `mid` is set, then `placeWeapon` and `restOnGround`. `HeroWeaponView.placeAngled` (`:139-149`) calls it when a
  hold applied and skips `holdAt` and `midAt`; `ownFist` (`:72`) is false on a hold. `heroSheet.ts:82`: an over texture when any group's row is `over`. Twins:
  `hero_hw_blade.hold_for`, `HoldAtlas.placement` (`hero_hw_poses.py:81-109`). A named weapon needs nothing: `placeAt` reads the grip.

**The family modules and the hold table.** For a family in a group, a frame with a row is placed by the row alone: `idleHoldFor`, `midGripFor` and `carryGripFor` are
not consulted (replaced). The row reuses their mechanisms (`placeHeld`, `midFrames`). Their data stays as the fallback for a frame without a row (R16) and as the
solver's "today". One data edit: `carryGrip.families: []`, so a hammer frame without a row falls back to the haft grip, never the rejected carry (the real-data cases of
`carryGrip.test.ts` go; D-HW39 gets a superseded line). Tests that pin a drawn staff or hammer placement (`midGrip.test.ts`, `idleHold.test.ts`,
`hwGroundParity.test.ts`) read the table, as the sword pass did for H8.

**Gates per model** (numbers from the table above; G1, G9 to G14 unchanged; G11 needs a fresh `--pre` snapshot before each family opts in):

| Gate | hilt (great, rapier, knife, claw) | haft | pole (staff) | named (nunchaku) |
|---|---|---|---|---|
| G2 in fist | unchanged; reach 3.0 knife, 3.5 claw | unchanged, plus the second fist at most 3 px off the axis, between 4 px from the grip and the head | mid: unchanged. Planted: fist centre at most 2.5 px from the axis, 6 px of pole above the fist, 6 hand px within 3 px | unchanged |
| G3 wrist | 112.5; claw 33.75 on every frame | 112.5, no strike cap | the pole's line at least 33.75 off the forearm's (mod 180); not on planted rows | skipped |
| G4 intent | windows of 2.3; arm clause lunge 33.75, jab 22.5 | windows of 2.1; the two-fist line within 22.5; strike: head at least 0.7 of the haft screen-left | windows of 2.2; no arm clause | the named frame is `namedFrame`'s |
| G5 continuity | unchanged (90 / 12 px / 45 / open 45 / offset 2) | unchanged | directed head step at most 90; a planted-to-mid pair is exempt from `open` and `offset` (D-HW40 accepted list) | offset 2 only |
| G6 visible | the sword's clauses; knife and claw numbers | the sword's clauses plus head 60 % | each side of the fist shows; 60 % of the pole; implement head 60 %; 4 px of pole under the fist | 60 % of the sprite; 4 px of the held handle under the fist |
| G7 ground | 2 px; kneel tip as the sword (great, rapier), none (knife, claw) | 2 px; follow and kneel: the head's low edge 3 above to 2 under | 2 px; planted: the foot exactly on the line | 2 px |
| G8 mask | 8 to 121 px, 0.30, one piece; `empty` reads the row (`over` exactly on a front, drawn hand); the cell may hold px for another group's row | same; each fist a piece on a two-fist row | same | same |
| G15 depth | 7 / 3; knife, claw 5 / 1 | 7 / 3 from the outer fist | 7 / 3 on both sides of the fist | skipped |

## 4. Labelling still needed
- **Reused as they are:** the 30 slash-set frames of all 12 classes. A fist box does not depend on the weapon, so the staff needs no labelling, and every other family
  reuses the 24 frames it shares with the sword (17 common keys, 7 derived).
- **New:** each profile's 3 keys and 3 bridges, only for the classes that play it with a weapon (computed): heavy 7 classes (warrior, knight, ninja, white_mage,
  white_wizard, red_mage, red_wizard), thrust 8 (warrior, knight, thief, ninja, red_mage, red_wizard, black_mage, black_wizard), flail 3 (ninja, monk, master), punch 4
  (knight, ninja, red_wizard, black_wizard): 66 drawn keys to label and 66 bridges. Ninja 12; knight, red_wizard 9; warrior, red_mage, black_wizard 6; the rest 3.
- **Carry:** `b1` is `ready` turned toward key 1, so it carries from `ready`'s existing answers; `b2` and `b3` carry from keys 2 and 3 once labelled (all at u 0.35). A
  bridge is asked only where its fist fails to carry (over 5 px); expect under 10 (guess).
- **Sheets:** one overlay sheet a class (12); two blind labellers a class and an adjudicator on disagreements: 24 labeller runs. The heavy keys show two fists on one
  haft; the answer form already takes both hands on one box (R10) and `crossed` (R9).

## 5. Evaluation
**Units** (class : weapon), the minimum set for tonight in bold; 30 frames a unit (24 shared + 6 of its profile; 31 with `ready@walk`).
- haft: **warrior, knight, ninja, white_mage, white_wizard : hammer; warrior, knight, ninja : hand_axe**; knight : thor_hammer; ninja : great_axe; warrior : light_axe.
- staff: **all 11 classes : staff; black_mage : mage_staff**; white_wizard : heal_staff. knife: **8 classes : small_knife**; thief, black_wizard : large_dagger.
- rapier: **thief, red_mage, knight**; the other 3. great: **warrior, red_wizard**; the other 3. claw: **all 4**. nunchaku: **all 3**.

**Action sentences for the new keys** (the style and banned words of `units.py` `DESC`; `{w}` = hammer, axe, great sword, rapier, knife). Each set is `b1`, key 1, key 2
(impact), `b2`, key 3, `b3`; the `b1` and `b3` sentences are "<name>, start: leaving the idle stance." and "<name>, recovery: returning to the idle stance.":
- Heavy swing: raise "wind-up: the {w} raised high with both hands, about to be brought down on an enemy to the left."; strike "impact: the moment the {w} comes down on
  an enemy to the left."; b2 "just after impact: the blow carrying on downward."; follow "follow-through: the blow has ended low in front of the hero."
- Thrust: draw "wind-up: the weapon hand drawn back, about to stab at an enemy to the left."; lunge "impact: lunging forward, the moment the point reaches an enemy to
  the left."; b2 "just after impact: starting to pull back."; recover "stepping back out of the lunge."
- Nunchaku attack: wind "wind-up: the nunchaku swung up and back."; whirl "whirling the nunchaku in front of the body (the game alternates two pictures)."; b2 "the
  whirl opening out toward an enemy to the left."; snap "impact: the free handle snaps out at an enemy to the left."
- Claw punch: chamber "wind-up: the clawed fist pulled back."; jab "impact: the moment the clawed fist reaches an enemy to the left."; b2 "pulling the fist back.";
  recover "recovery." Staff: the slash sentences with "Staff strike" and "the staff".

**Controls to add** (`packets.py`): haft `head_grip` (the retired carry, fist at 0.8: the picture the user rejected); staff `end_grip` (held at the foot like a sword)
and `float` (planted with the foot 8 px above the line); every family keeps `hidden`, `offset`, the impact frame pointing away, and through the ground.

**Rubric wording to generalise** (one template, `rubric_families.md`; every standard and number kept; `{w}` = the weapon noun; `{part}` = hilt for blades, lower haft
for hammer and axe, pole for staff, handle for nunchaku, base for claw):
1. "The hero holds a sword." -> "The hero holds a {w}. Read 'This weapon' first.", with a block per family: section 2's model in plain words (what is gripped, which end
   is the far end, what must show). Elsewhere "the sword" -> "the {w}", "the blade" -> "its far end".
2. Rule 5, "A sword tip that touches the cyan line or dips at most 2 pixel squares under it is fine; a sword that goes 3 or more ..." -> "Any part of the {w} that
   touches the cyan line or dips at most 2 pixel squares under it is fine; 3 or more is wrong." Staff adds: "A staff standing upright with its foot on the line is
   correct when the hero stands or kneels."
3. Q1, "The hilt sits in a hand that is drawn closed in a way that could grip it." -> "The {part} sits in a hand ...". Hammer, axe add: "A hand at or just under the
   head is `no`." Staff adds: "A hand resting on a staff that stands on the ground counts as holding it." Claw: "The claw sits on the fist, not beside it or on the
   forearm."
4. Q2, "A sword is held with the blade leaving the thumb side of the fist; it cannot fold back over its own forearm." -> blades, hammer, axe: the same with "{w}" and
   "far end". Staff: "A pole crosses the palm; it cannot lie along the forearm of the hand that grips it." Claw: "The tines continue the line of the forearm." Nunchaku:
   "One handle is in the fist; the other hangs or swings from the chain."
5. Q3, "A sword is swung as an extension of the arm. ... In a wind-up the blade is drawn up or back; in a follow-through it is low after passing the enemy." -> rapier,
   knife, claw, great sword: unchanged but for the nouns. Hammer, axe: "When the blow LANDS the head must be on the enemy's side of the hands (left), at or below hand
   height; a head still up behind the hero at impact is `no`. In the wind-up the head is high; in the follow-through it is low or on the ground in front." Staff: "At
   impact the leading end reaches toward the enemy (left, level or downward); at rest the staff stands upright on the ground." Nunchaku: "At impact the free handle is
   out toward the enemy with the chain straight."
6. Q4, "the gripping fingers over the hilt" -> "... over the {part}"; staff adds "the pole shows on both sides of the gripping hand; a pole that ends at the hand is
   `no`". Q5, "The sword is clearly visible: not a sliver, not mostly hidden, not missing." -> the same with "{w}"; hammer, axe add "its head is visible"; staff adds
   "it shows as a long pole, not a short stick".
7. The knocked-out paragraph and Q7: nouns only. Q7 adds for the staff: "the same end stays the head from tile to tile; the change between standing on the ground and
   being carried is not a jump".

## 6. Work packages (family order: haft, staff, knife and rapier, great, claw, nunchaku)
| WP | One agent does | Needs | Outputs, files touched | Verified by | Runs | Time |
|---|---|---|---|---|---|---|
| F0 | Several tables a sheet; a hit bypasses the family modules; intent overlay; `--group`; the model dispatch; `@anim` keys | section 3 | `bladeHold.ts`, `HeroWeaponView.ts`, `heroSheet.ts`, `hero_hw_blade.py`, `hero_hw_poses.py`, `hero_hw_atlas.py`, `hero_hw_blade_hold.py`, `hero_hw_solve_intent.py`, `hero_hw_solve_inputs.py`, `hero_hw_gates*.py` (G8 `empty`, G14), 3 tests | the sword tables rebuild byte for byte; G10, G11 unchanged with no group; a 2-row fixture group | first; alone on these files | 75 min |
| F1 | Record scope for the four profiles, proposals, overlays, the labellers, `apply --add` | section 4 | `hero_hw_grip_propose.py`, `hero_hw_grip_apply.py`, `hero_hw_grip/<cls>.json` (new frames only) | `hero_hw_grip.py check`; existing frames byte-identical | parallel with F0, F2 | 30 + 40 min |
| F2 | Harness for any family: units, sentences, controls, `rubric_families.md`, parity for mid, planted and named weapons | section 5 | scratch `tools/` only | parity 0 px on today's state of one unit a family; the three sword calibration defects still fail | parallel with F0, F1 | 60 min |
| E0 | Blind round on TODAY's state of rapier, great sword, claw, nunchaku (minimum units) and `hero_hw_gates.py check --today --weapons` | F2 | scratch `eval/results/base-<family>/` | controls caught | parallel with A, B | 30 min |
| A | `haft`: intent file, `hero_hw_gates_haft.py`, retire the carry data, solve, gates | F0, F1 (heavy) | `hero_hw_intent_haft.yaml`, the module, `weapon-motion.yaml` (`carryGrip.families`), `hero_hw_hold/haft/` | selftest; G1-G15 on 5 shapes; no row puts the fist within 0.55 of the weapon's length of the head | parallel with B | 60 min |
| B | `staff`: intent file, `hero_hw_gates_pole.py`, planted candidates, solve, gates; black mage `cast_gather` by angle, else a fist transplant from `cast` (a derived patch) | F0 (records exist) | `hero_hw_intent_staff.yaml`, the module, `hero_hw_hold/staff/`, maybe `hero_hw_patch.yaml` | selftest; G1-G15; the user's two defects fail on today's state and pass on the new | parallel with A | 90 min |
| I | Integrator: atlas build, `hero_hw_gates.py check --pre`, lint, hw tests, `npm run play`, commit; one family at a time | A or B | `assets/sprites/battle-characters-ai*`, tests that read the table | all green | serial; the only writer of the atlas | 25 min a family |
| V | Blind round of the family (minimum units, two judges), then at most 2 fix rounds of lock rows or patches | I, F2 | scratch results; lock rows in `hero_hw_hold/<G>/` | fresh judges on the changed strips | beside the next family's build | 30 + 30 min |
| C | `knife`, `rapier`: intent files (parameters only), solve, gates; the thief's lead-fist proposal sheet | F0, F1 (thrust) | two intent files, two table directories | G1-G15 | after A, B merge | 45 min |
| D | `great`, `claw`: full solve only where E0 failed; else keep rows from today's placement plus lock rows | F0, F1, E0 | two intent files, two table directories | G1-G15 | after C | 50 min |
| N | `nunchaku`: `hero_hw_gates_named.py`; rows of point, layer and mask | F0, F1 (flail), E0 | intent file, the module, table directory | G2, G6 to G8 | last | 45 min |
| P | Publish `~/temp/ff-game/review/hw-families-v1/`, the D-HW41 entry, STATE.md | all | docs, scratch | the orchestrator views the key images | last | 20 min |

Same files: only F0 edits the shared solver, gate and runtime files. A, B and N each add one module and their own intent file and table directory. I alone builds the
atlas and edits tests. Fix round 2 owns `hero_hw_hold/<cls>.json` until it lands. I and V repeat after C, D and N. **Cut line:** if the night runs short, stop after C;
D and N then publish E0's findings on today's placement.

## 7. Risks and open questions, with defaults
1. **One row for every shape of a group** (great_axe is 62 px, hammer 45). Default: solve on the longest, gate all; where no angle passes all, lock the row for the
   reference shape and list the others (R4).
2. **`ready` is planted in idle but carried in the walk.** Default: the `ready@walk` key. Fallback if F0 drops it: plant the walk frames too (a walking staff); that
   breaks no gate but bends "mid grip elsewhere". The walk is tier 2.
3. **The forearm rule for poles may refuse a hold a judge accepts** (a strike with the pole tucked along the arm). Default: 33.75 stays hard; a judge-approved exception
   is a lock row with a `why`.
4. **Open hands under a staff or haft.** Default: angle first, then one fist transplant a frame from the nearest key; no Drive job.
5. **A heavy key whose weapon fist is the upper hand.** Default: exchange the hands as R9 does (the grip in the lower fist), listed.
6. **The shared over band** needs one weapon hand a frame for every group. Default: G9 fails otherwise; a per-family hand (`hands`) is allowed only onto a `back` layer,
   where no mask is drawn.
7. **Tests that pin today's staff and hammer placements** fail at integration. Default: they read the table; the integrator lists each change.
8. **Judge capacity** (52 units in full). Default: the minimum sets (40 units); full sets only for haft and staff.
9. **Claws on `front` frames**: the mask covers the claw's base. Default: keep it; if judges read "held, not worn", the group sets `over: false`.

**Questions only the user can answer.** U1. Hammer at rest: on the lower haft with the head up and forward, as the axes are today (default), or the head resting on the
ground beside the feet? U2. Thief with a knife: move it to the raised front fist at rest and in the walk (a proposal sheet will be in the review folder), or keep the
low rear hand (default)? It is the same question as his `defend` (R6). U3. Staff while the other hand casts: mid grip, diagonal (the standing rule, default), or planted
upright beside the caster? U4. Knight's kneeling hammer and axe: keep the planted haft (D-HW36), or rest the head on the ground like the other classes (default)? U5.
Still open from before: the white wizard's kneeling hammer; the black wizard's re-shaded `walk_a`.
