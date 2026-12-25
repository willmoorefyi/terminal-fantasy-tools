# ATB battle art framework: states and frames (rev 2, 2026-12-08)

The goal: list every state a battler can be in under an Active Time Battle system and the frames each state needs,
so the image generation for the remix mode can be planned. Model: the SNES / Pixel Remaster side-view ATB games
(the 16-bit sequels of the original; a later 3D sequel's poses as a reference for the idea, not the format).

**Scope of rev 2 (user, 2026-12-08):** art only, no engine changes now. The first use is the monster regeneration:
most of today's AI monster sheets are to be redrawn, and each new sheet must already carry every frame the remix
battle engine will need, so no monster is drawn twice.

## 0. Rulings and recommendations
| # | Question | Answer | Status |
|---|---|---|---|
| R1 | Kneel frames | **Only for status effects** (sleep, stun, paralysis and the like), never for low HP | user ruling 2026-12-08 |
| R2 | Cast and special | Every monster that casts gets a distinct **cast** pose; every monster with a special attack (breath, gaze, dazzle ...) a distinct **special** pose | user ruling 2026-12-08 |
| R3 | Engine | No engine work now; the art is drawn to the state model below so the engine can be built on it later | user ruling 2026-12-08 |
| Q1 | Which ATB model | The 16-bit sequels' style: a gauge per hero, a ready pose; limits an optional Tier 2 add-on | recommended |
| Q2 | Back attacks | Mirror both sides (heroes and monsters); the light from the top right is accepted; no right-facing keys | recommended |
| Q3 | Defend command | Yes (one hero key); it matters more when the player reacts in real time | recommended |
| Q4 | Copy classes' commands | Their own commands, else a copy plays exactly like its source class; this sizes Tier 2 | recommended |

## 1. Why ATB needs more art than the original's turn system
- **Time never stops.** Heroes stand idle while their gauge fills, wait in a ready stance, hold a chant or a charge.
  Every one of those is a visible state with a loop.
- **Actions overlap.** One battler can be hit while another casts, so a hurt reaction must be able to interrupt any
  loop and hand back to it.
- **Telegraphs matter.** A strong enemy's big attack needs a visible wind-up, because the player may react in real
  time (Defend, heal, kill it first).
- **More commands.** ATB games give each class its own commands (Steal, Jump, Throw ...), each with its own pose.

## 2. One state model, priced per side
Heroes and monsters share **one** state model; what differs is how each state is drawn:

| State | Hero | Monster |
|---|---|---|
| Idle | 2 keys (stand + breath) | idle key + `idle_b` tween |
| Ready (gauge full) | its own key | none (enemy gauges are hidden) |
| Charging / chant | chant loop (2 keys) | the **cast** key held (spells) or the **special** key's wind-up held (bosses, strong enemies) + a glow overlay |
| Acting | attack, cast, item, command keys | attack, cast, special keys + tweens, plus code motion (lunge) |
| Hurt | key + recoil tween | key + tweens + code shake |
| Status: sleep / stun / paralysis | kneel or slumped key | **kneel key** (R1) |
| Weak (low HP) | kneel key (hero rule unchanged) | **nothing**: no pose change (R1); optional palette pulse |
| KO | down key | code effect (dissolve / flash), no frames |
| Status looks (poison, blind ...) | shared overlays | shared overlays |

Why the asymmetry: the player reads the heroes' states constantly, so they are drawn; monsters are many (128
records on 124 sprites) and up to three times a hero's size, so most of their states are code motion over few keys.
Even the SNES ATB games barely animated enemies; this game already animates them more.

**The contract between the sides** (what the engine will rely on, so the art must mark it):
- every attack, cast and special has a **contact / release frame** (`atk_mid`, `cast_release`, `spc_release`): the
  defender's hurt, the hit spark and the number start on it;
- a **head point** and a **centre point** per sheet (status icons over the head, poison bubbles and glows on the
  centre, the target cursor and numbers beside the body);
- the shared assets (effect sheets, overlays, the frog / mini set, the mirror rule) are written once for both sides.

Bosses are the exception: they get hero-level treatment (telegraph key, cast, special, a second attack, form changes;
Chaos already has it).

## 3. Hero states and frames
Key = a pose drawn as its own image (user render). Tween = an in-between the puppet tools make from the keys
(`gen/puppet.py`), no image. "Have" = already in the approved battle sheets.

### Tier 1: every class
| State | When | Frames | Have? |
|---|---|---|---|
| Idle (gauge filling) | default | stand key + breathing tween | yes |
| Ready (gauge full) | waiting for a command | 1 key: weight forward, weapon raised | **new** |
| Step forward / back | taking and ending its turn | 2 walk keys (contact, pass), 4-frame cycle | **new** |
| Physical attack | Fight | wind-up, strike, follow-through + 4 tweens | yes |
| Off-hand strike | dual wield, combos | 1 key | **new** |
| Chant | casting time | 2 keys looping | partly (a second chant key) |
| Release | the spell fires | 1 key | yes (tween) |
| Item use | Item | 1 key | **new** |
| Defend | Defend (Q3) | 1 key | **new** |
| Hurt | a hit; interrupts any loop | key + recoil tween | yes |
| Evade / block | a miss on the hero | 1 key | **new** |
| Weak | HP < 25 % | kneel key + bridge tweens | yes |
| Status: sleep / stun | the status | the kneel key (shared with Weak) | yes |
| KO / get up | 0 HP / revived | down key; the kneel bridge reversed | yes / tweens |
| Run away | Flee | 2 run keys (today the mirrored ready pose) | **new** |
| Victory | the battle is won | 2 keys, a 2-frame loop | 1 of 2 |

### Tier 2: class commands (1-4 keys per command, per class that has it; Q4)
Steal / Mug (grab key), Jump (crouch, dive, land), Throw, Kick / Chakra / Pray, Shoot (draw, hold, release),
Song / Dance (2-4 frame loop), Summon (chant + a large release), Charge / Focus (gather key + glow), Limit (1-2
signature keys + aura; optional with Q1).

### Tier 3: status looks (overlays and palette)
Poison, berserk, zombie, doom: tint pulse and an icon. Blind, silence, confuse, charm: icon or overlay (confuse
sways). Sleep: the kneel key + Zz. Stone / stop / paralysis: the current frame frozen and greyed. Haste / slow: the
same frames at another speed. Float: the idle raised 8-16 px, the shadow left. Image: after-images. Frog / mini:
one shared sprite set (idle, hop, hurt). Back attack: mirrored (Q2).

### Hero cost
About 18 class pairs = 36 classes. Tier 1 adds about 11 keys a class (ready, 2 walk, off-hand, chant B, item,
defend, evade, 2 run, victory B): about 400 keys, one second "ATB sheet" per class pair beside today's (80 x 80
cells, facing left, feet on row 76; the lance classes and the death knight in their own cell geometry). The approved
sheets stay untouched. Tweens (get-up, walk, chant in-betweens, recoils) stay the puppet tools'.

## 4. Monster frames for the regeneration (the first deliverable)
### 4.1 The sheet
| Key | Who | Notes |
|---|---|---|
| IDLE | every monster | subtle: many idles show at once under ATB, so no big motion in the loop |
| ATTACK | every monster | the physical attack; its strike is the contact frame |
| CAST | the 21 casters (`spells` in enemies.yaml) | arms / staff / eyes raised, a gather pose; held as the chant loop; the spell itself is an effect sheet |
| SPECIAL | the 31 with `specials` (blaze, gaze, dazzle, squint ...) | the body of the special: mouth open for a breath, eye flared for a gaze; the breath or beam itself is an effect sheet, so it can be recoloured per element and timed |
| HURT | every monster | |
| KNEEL (status) | every monster | sleep / stun / paralysis pose (R1): slumped, eyes shut or dazed; a blob squashes, a flier sinks toward the ground |
| CHARGE | bosses and the strong list (4.3) | the wind-up held before a big attack; may be the special's wind-up if it reads as a threat |

Counts from today's data: 128 enemy records, 21 casters, 31 with specials, 6 with both, 82 with neither. So most
sheets have 5 keys (IDLE, ATTACK, HURT, KNEEL + nothing), the casters 6, the special users 6, the 6 with both 7, a
boss up to 8.

Rule for "both": if a monster's spell and special are the same gesture (a gaze that casts), one key may serve both;
the recipe says so explicitly, never silently.

### 4.2 Tweens (no images, from the keys)
- the existing monster rig sequences: `idle_b`, attack wind-up / mid / follow / recover, `hurt_in1/2`;
- `cast_gather/rise/release` for **every** caster, not only bosses as today;
- a new special sequence `spc_wind`, `spc_release`, `spc_recover` (same rules as the cast sequence);
- the kneel bridge (`kneel_in1/2`, `kneel_b`) unchanged, now played on entering and leaving a status;
- the charge loop: the CHARGE key + a 1 px breathing tween.

### 4.3 Other enemy-sprite considerations
1. **Which sheets are redone.** Of the 124 approved monster sheets, 102 are Gemini renders, 21 are already the
   user's ChatGPT renders (EF-H batches) and 1 is Bedrock. The 21 user sheets need only their missing CAST /
   SPECIAL keys added, not a redraw. (The request said "Bedrock"; it is the Gemini sheets that are the bulk.)
2. **Palette-swap variants share a render.** A sheet's `variants` in `monsters.yaml` and every site boss
   (`baseEnemy`) inherit its poses. The union of what the family does decides the keys: if one variant casts, the
   base sheet needs CAST. Re-check `siteBossLook.test.ts` after a base is redrawn.
3. **Facing and light.** Every monster faces right, light from the top left; a back attack or pincer mirrors them
   (Q2). Nothing that reads wrong mirrored (text, a one-sided emblem) should be drawn on a body.
4. **Effects off the body.** Breaths, beams, spell glows and projectiles go on the effect sheets, never baked into a
   key: they must be recoloured per element, timed to the contact frame and drawn above other battlers. Only an
   intrinsic glow (eyes, a crystal) stays on the body, as a rig `fx` part.
5. **Anchors to mark per sheet.** Feet row (as today), head point, centre point, mouth / hand point (where a breath
   or spell effect starts), and the contact frame of each sequence. A floating monster keeps its drawn hover
   offsets (`floating: true`) and marks its shadow point.
6. **Sizes stay in their bands.** Each redraw keeps its size class and screen height (`efSizes.test.ts`, the boss
   and site-boss height rules); "resize, don't regenerate" applies: a pose too big or small is normalised in the
   cutter.
7. **Smoothing rule.** Every new sheet gets despur + a Scale2x texture at its scale (the standing EF rule) and is
   re-locked.
8. **The strong list for CHARGE.** To be named: proposed every boss (Garland, the four Fiends, their rematches, the
   site bosses, Chaos's forms already have theirs), the dragons, hydras, giants, Death Machine-class robots and the
   Warmech-like optional bosses. Everyone else telegraphs with the glow overlay alone.
9. **Distinct silhouettes.** The redraw is the chance to fix look-alikes: the roster report
   (`monster_roster_report.py`) ranks distinctness; families of palette swaps should stay one silhouette, others
   should differ.
10. **Retire, never delete.** Every replaced sheet and rig goes to `_retired/<id>_vN/` first.
11. **Pipeline changes needed (art side only, no battle engine):**
    - `monster_user.py`: a variable key count per recipe (5-8 pieces, named in the recipe) instead of exactly four;
    - the rigs: cast sequences on non-bosses, the new special sequence, the charge loop, the new anchors;
    - the atlas json: the new frame names and anchors (the runtime ignores what it does not use yet);
    - the render pack: one ChatGPT sheet per tranche of monsters, a row per monster, the columns IDLE, ATTACK,
      CAST, SPECIAL, HURT, KNEEL, CHARGE with an X in the cells a monster does not need.

## 5. The effect sheets (shared by both sides)
Weapon trails and hit sparks per weapon type; spell effects per element and tier; breaths, gazes and beams per
element (the monster specials); status icons and overlays; an ATB readiness flash and cursor; auras (limit, charge,
haste, slow); projectiles.

## 6. Order
1. The monster sheet format (4.1), the importer and rig changes (4.3 item 11), and a pilot tranche of ~6 monsters
   covering every case: a plain biter, a caster, a special user, one with both, a floater, a boss with CHARGE.
2. The monster regeneration, tranche by tranche.
3. The effect sheets the specials need (breaths, gazes) beside the regeneration.
4. Later, with the engine: the hero ATB sheet (pilot warrior / knight), then every class, then Tier 2.
