# Factory backlog (until F1)

**Retired 2026-12-23: every task below is a bead in the factory's queue (imported after F2). Do not append here; use `factory add`.**

Tasks waiting for the software factory (`factory/PLAN.md`, section 8.1). At F1 this file is imported once with `bd create -f factory/backlog.md` and retired. Append only; do not reorder or edit another session's entries. One task per `##` heading, in this shape:

    ## {short title, imperative}
    ### Description
    What and why, with file paths, branch names and the plan or issue document it comes from. Enough for an agent with no other context.
    ### Acceptance
    Commands and observable results that show it is done.
    ### Area
    One or more of: battle, scenes, field, world, maps, data, art-heroes, art-monsters, art-items, ui, tests-infra, docs, tools
    ### Priority
    0-4 (0 broken play, 1 the user's playtest findings, 2 default, 3-4 later)
    ### Signoff
    yes if the user must approve it visually before merge (art), else no
    ### Source
    The session and branch that filed it, and the date

For a render that is still owed (a sheet not yet drawn), say so in the description and name the pack directory, the pipeline and the check that judges the render; it becomes an art request.

---

## Redraw the three Remix tools thicker (RA-I-225)
### Description
Pass RW (game repo, on `mainline`; `docs/REMIX_GEAR_PLAN.md` 14.6) drew the kit line (`tool_roll`, `mythril_tools`, `masters_kit`; family `tool`) as weapons on sheet `w29`, cut at scale 0.33 to 0.35: in battle the spanner and wrench are 22 to 24 px long but 1 to 2 px thick and read as wire (`docs/REMIX_ATTACK_OPEN_ISSUES.md` RA-I-225). A render is owed: a new sheet (id `w29c`, tools only) with stubbier, thicker tools drawn at about 24 art px long and 6 to 8 px thick so that the cut scale is near 1. Pack directory `$TF_WIP_DIR/packs/hw-weapons/w29c/` (the old pack `w29/` has the guide, prompt and layout to copy). Pipeline: the tools repo's `hw/wlayout.py` guide and prompt, a web render (Gemini or ChatGPT), `python3 -I assets-src/gen/weapon_cut.py record w29c <render> <layout.fit.json>`, new `scale` rows in `assets-src/gen/weapon_shapes.yaml` (the w29 tool rows renamed `*_w29`, retired, never deleted), `python3 -I assets-src/build_assets.py weapons_ai`, then re-record `weapons.files` and its `why` in `assets-src/gen/hero_hw_frames.json`.
### Acceptance
`python3 -I assets-src/gen/weapon_cut.py check` prints `weapons_ai: OK`; `npx vitest run tests/data/hwBatchD.test.ts tests/data/hwAtlas.test.ts` and `npm run play` pass; in scenario `remix_weapons_rw_b` (`?mute=1&scenario=remix_weapons_rw_b`) the tinker's tool is at least 4 px thick at 1x and reads as a wrench in a 4x capture.
### Area
art-items
### Priority
2
### Signoff
yes
### Source
Remix engine / RW session (branches rg-art, rw-weapons, both merged), 2026-12-23

## Redraw the three Remix tomes with a page edge and clasp (RA-I-226)
### Description
The tomes (`primer`, `grimoire`, `lufenian_codex`; family `tome`, sheet `w28`, pass RW, `docs/REMIX_GEAR_PLAN.md` 14.6) read as plain blocks at 16 x 12 px: no page edge or clasp survives (`docs/REMIX_ATTACK_OPEN_ISSUES.md` RA-I-226). A render is owed: sheet `w28b` (tomes only) with a clearly lighter page edge on one long side, a spine band and a clasp or emblem of at least 2 x 2 art px, each tome a different cover colour. Pack directory `$TF_WIP_DIR/packs/hw-weapons/w28b/` (copy from `w28/`). Pipeline and re-recording as in the task "Redraw the three Remix tools thicker".
### Acceptance
`weapon_cut.py check` OK; `hwBatchD`, `hwAtlas` tests and `npm run play` pass; in `remix_weapons_rw_b` the scholar's tome shows a page edge at 4x.
### Area
art-items
### Priority
2
### Signoff
yes
### Source
Remix engine / RW session, 2026-12-23

## Make a whip's coil at rest readable (RA-I-221)
### Description
The five Remix whips show a coiled `rest` frame (sheet `w31`, rows `<whip>_rest` in `assets-src/gen/weapon_shapes.yaml`, scale 0.775; `named: {rest, wind}` rows in `assets-src/gen/weapons.yaml`). In battle the coil is about 11 x 18 px at the fist and hard to read as a whip (`docs/REMIX_ATTACK_OPEN_ISSUES.md` RA-I-221). First try raising the `_rest` scale (to about 1.0 to 1.1) and rebuilding (`build_assets.py weapons_ai`, re-record `hero_hw_frames.json` `weapons`); only if the coil still does not read, order a new coiled sheet (`w31b`, pack `$TF_WIP_DIR/packs/hw-weapons/w31b/`, same pipeline as sheet w31).
### Acceptance
`weapon_cut.py check` OK; in `remix_weapons_rw_a` the beastmaster's coil is at least 16 px wide and reads as a coiled whip at 4x; `tests/scenes/battle/weapon` and `npm run play` pass (re-pin `tests/fixtures/ra/liveFights.json` only if rows move, and list them).
### Area
art-items, battle
### Priority
2
### Signoff
yes
### Source
Remix engine / RW session, 2026-12-23

## Make a flail read as a flail on attack keys (RA-I-222)
### Description
Pass RW splits a flail into handle, link and head (`chain:` rows in `assets-src/gen/weapons.yaml`, `assets-src/gen/weapon_cut.py`); at rest the head hangs, but on a strike frame `HeroWeaponView.framesOf` (`src/scenes/battle/weapon/HeroWeaponView.ts`, `strikeFrame` in `gripPlacement.ts`) shows the whole flail as one straight 36 to 38 px piece, which reads as a thin spear and lies level on the ground on a move's last key (`docs/REMIX_ATTACK_OPEN_ISSUES.md` RA-I-222; `docs/REMIX_GEAR_PLAN.md` 14.6). Wanted: on move keys the handle follows the hand and the head swings on its link (trailing the handle's turn, as the nunchaku's second stick does in `twoStickLayout`), with the taut whole sprite only on the hit key; the last key must not rest the flail flat on the floor. Classes: cleric, paladin, inquisitor (`lash`), clockmaker, chronomancer (`pendulum`), plague_doctor (`censer_swing`).
### Acceptance
A unit test in `tests/scenes/battle/weapon/` shows the head placed off the handle's line on a non-hit move key; 4x captures of the cleric's `lash` in `remix_weapons_rw_a` show handle, chain and head on every key; `npx tsc --noEmit -p .`, `tests/scenes/battle` and `npm run play` pass.
### Area
battle, art-items
### Priority
2
### Signoff
yes
### Source
Remix engine / RW session, 2026-12-23

## Fix the layer of the fan and the flask on two move keys (RA-I-224, RA-I-227)
### Description
Two placement defects of pass RW's weapon art, in `docs/REMIX_ATTACK_OPEN_ISSUES.md`: RA-I-224, the open fan (18 x 26) lies over the dancer's face on `pirouette` key 1 (check the blade dancer's `double_spin` too); RA-I-227, the flask is behind the fist on the apothecary's and plague doctor's `lob` key 2 and only its tip shows. Both are grip layer / point fixes in `assets/data/weapon-motion.yaml` (`weaponHands` rows, a key's `z`) or the classes' recipe rows in `assets-src/gen/hero_hw.yaml`; read `docs/agents/heroes.md` first. No new render.
### Acceptance
4x captures of `ra_dancer_hero_fight` and `ra_apothecary_fight` (`?mute=1&scenario=...`) show the face clear on pirouette key 1 and the whole flask in front of the fist on lob key 2; `tests/scenes/battle/weapon` and `npm run play` pass.
### Area
art-heroes, battle
### Priority
2
### Signoff
yes
### Source
Remix engine / RW session, 2026-12-23

## Decide and fix how an instrument is held (RA-I-223)
### Description
The Remix instruments (`mandolin`, `silver_harp`, `sirens_lyre`; sheet `w28`) are held by the neck like a club: at READY the body hangs below the fist and on the bard's `strum` / the virtuoso's `windmill_strum` it is out in front at head height; nothing lies across the chest (`docs/REMIX_ATTACK_OPEN_ISSUES.md` RA-I-223). The weapon art follows the hand's rod, so this needs either a grip point and angle of its own for family `instrument` on those keys (`assets/data/weapon-motion.yaml`), or redrawn strum keys on the hero sheets (pass RA, `docs/agents/heroes.md`). Put the two options to the user with a mock-up before building. Also: the harp's and lyre's strings are lost at atlas size (`docs/REMIX_GEAR_PLAN.md` 14.6 "Known weak spots"); if a new instrument sheet is ordered (`w28c`, pack `$TF_WIP_DIR/packs/hw-weapons/w28c/`), ask for 3 to 4 strings one art px wide in a light colour.
### Acceptance
The user's choice is recorded in the issue row; 4x captures of `ra_bard_fight` with a mandolin show it across the body on the strum keys; `npm run play` passes.
### Area
art-heroes, art-items
### Priority
2
### Signoff
yes
### Source
Remix engine / RW session, 2026-12-23

## Lengthen the Remix muskets to the long-gun rods (RA-I-228)
### Description
The muskets (`matchlock`, `arquebus`, `mythril_musket`, `blunderbuss`, `long_rifle`; `assets-src/gen/weapons.yaml`, shapes in `weapon_shapes.yaml`) are about 38 px long, while the arquebusier, rifleman, aeronaut and sky captain sheets were drawn for rods of 49 px and more: the gun ends about 10 px past the forward hand on the fire keys (`docs/REMIX_ATTACK_OPEN_ISSUES.md` RA-I-228; `docs/REMIX_GEAR_PLAN.md` 14.5; the art brief `$TF_WIP_DIR/review/ra/WEAPON_ART_BRIEF.md` suggests 46 to 52 px). Raise the shapes' `scale` if the art holds at that size, else order a new sheet (pack `$TF_WIP_DIR/packs/hw-weapons/<new id>/`, pipeline as the bows' sheet w27: `hw/wlayout.py`, web render, `weapon_cut.py record`, `build_assets.py weapons_ai`, re-record `hero_hw_frames.json` `weapons`).
### Acceptance
`weapon_cut.py check` OK; in `ra_arquebusier_fight` and `ra_rifleman_fight` the barrel reaches the rod's muzzle end (within 3 px) on the fire keys at 4x; `hwBatchD`, `hwAtlas`, `tests/scenes/battle/weapon`, `npm run play` pass.
### Area
art-items
### Priority
2
### Signoff
yes
### Source
Remix engine / RW session, 2026-12-23

## Draw projectile art for arrows, shots and a muzzle flash
### Description
Left out of pass RW (`docs/REMIX_GEAR_PLAN.md` 14.5): the arrow, bolt and shot a move's `projectile` flies, and a muzzle flash for the musket and pistol fire moves, are the placeholder shapes of pass RA's `MoveStage` (`src/scenes/battle/weapon/moveStage.ts`). Wanted: small drawn sprites (an arrow about 14 px, a bolt, a round shot with a short streak, a 3-frame muzzle flash) built from `assets-src/` (never hand-edited under `assets/sprites/`), wired where the projectile is drawn. Read `docs/agents/art-pipeline.md` and `docs/agents/heroes.md` first. A render is owed if they are not drawn procedurally: one small sheet, pack `$TF_WIP_DIR/packs/hw-weapons/proj1/`, judged by eye at 4x on a magenta contact sheet.
### Acceptance
In `remix_weapons_rw_b` the ranger's arrow and in `remix_abilities_r` the rifleman's shot are drawn sprites; a flash shows at the muzzle on the fire key; `npm run play` passes.
### Area
art-items, battle
### Priority
3
### Signoff
yes
### Source
Remix engine / RW session, 2026-12-23

## Give the kusarigama a chain
### Description
Pass RW split the flails into handle, link and head but left the five kusarigama (`family: kusarigama` in `assets/data/remix/items.yaml`; rows in `assets-src/gen/weapons.yaml`) as one rigid sprite (`docs/REMIX_GEAR_PLAN.md` 14.6). Give them `chain:` rows (sickle as the handle, weight as the head; `assets-src/gen/weapon_cut.py` `build_frames`) if the drawn art splits cleanly at fixed columns, as the flails' did; do it after the task "Make a flail read as a flail on attack keys" so the same swing applies.
### Acceptance
`weapon_cut.py check` OK and its selftest pass; the atlas rows of the kusarigama carry `twoStick.head`; a 4x capture shows the weight hanging at rest; `hwBatchD`, `hwAtlas`, `npm run play` pass.
### Area
art-items, battle
### Priority
3
### Signoff
yes
### Source
Remix engine / RW session, 2026-12-23

## Finish the six harpoons and flasks as Remix gear (droppers, traits, fishing harpoon art)
### Description
Pass RW added `fishing_harpoon`, `whalers_harpoon`, `leviathan_spine`, `acid_flask`, `fire_flask`, `philosophers_flask` to `assets/data/remix/items.yaml` with starting numbers that were the agent's call (`docs/REMIX_GEAR_PLAN.md` 14.2, 14.6). Open: (1) the four sold ones have no dropper in `assets/data/remix/drops.yaml` (named as an exception in the test title of `tests/data/remixWorld.test.ts`, "every sold piece has a dropper but ..."): give each a monster of its stage and shrink the exception; (2) no trait: propose one each for the user (for example the acid flask lowering armour, the harpoon's bonus against aquatic monsters on all three) following the weapon rules of `docs/agents/remix-world.md`; (3) the Leviathan Spine lies in the Sky Castle (`CHEST_WND_D2_INSTRUMENT_B` in `assets/data/remix/treasure-rules.yaml`) only because the Windworks' deep chests were taken: propose a sea-themed stage-8 place if one has a free deep chest; (4) the fishing harpoon's shaft is one pixel wide in the weapon atlas (sheet `w30`): raise its `scale` in `weapon_shapes.yaml` or thicken on a redo sheet.
### Acceptance
`python3 -I assets-src/tools/remix_treasure.py --check` passes; `npx vitest run tests/data/remixWorld.test.ts tests/systems/remixWorldRuntime.test.ts` pass with the dropper exception shortened; the user's rulings on traits and numbers are logged in `docs/REMIX_GEAR_PLAN.md`; `npm run play` passes.
### Area
data, art-items
### Priority
3
### Signoff
no
### Source
Remix engine / RW session, 2026-12-23

## Build the Remix off-hand traits still marked pending
### Description
Nine records of `assets/data/remix/items.yaml` carry `pending: trait` (for example the kit line's "Devices and remedies stronger", `masters_kit` "Stronger, and shorter cooldowns"): the trait text shows on the card but nothing reads it. List them (`grep -n "pending: trait" assets/data/remix/items.yaml`), implement each against the abilities framework (`docs/REMIX_ABILITIES_PLAN.md`, `src/battle/remix/abilities/`) or, where the ability it strengthens does not exist yet, say so in the plan and leave the mark. Battle logic stays rendering-free (`docs/agents/architecture.md`).
### Acceptance
Each implemented trait has a test under `tests/battle/remix/` and its `pending` mark removed; the count of `pending: trait` and the reason for each one left is written into `docs/REMIX_GEAR_PLAN.md`; `npx tsc --noEmit -p .` and `npm run play` pass.
### Area
battle, data
### Priority
3
### Signoff
no
### Source
Remix engine / RW session (pass RG's gear), 2026-12-23

## Run the full Remix balance pass, with parties that use items
### Description
The user's ruling of 2026-12-23: a full balance pass later, and the earlier assessment of a party without healers is not trusted because such a party would use potions and other items. The battle harness's policies (`tests/helpers/` Remix policies used by `tests/balance/remixAtb.test.ts`, `remixAbilities.test.ts`, `remixChaos.test.ts`) must first be able to use consumables (potions at the Remix heal share, item cooldowns of `docs/REMIX_ABILITIES_PLAN.md`), with a stock a party would plausibly carry at each stage. Then re-measure every stage and boss for parties S, R and a no-healer party, compare with the targets of `docs/REMIX_BATTLE_SYSTEM_PLAN.md` (battles are meant to be a challenge; boss HP of stages 5 to 8 was raised on 2026-12-23, section 19 of the abilities plan), propose changes to the user, and re-baseline pins. Balance guardrails never block a build: re-baseline and log (AGENTS.md "Balance guardrails"). Scratch sims run outside the repo.
### Acceptance
A policy test shows a hero drinking a potion under a threshold; a results table (win rate, rounds, items used per stage, three parties) is added to `docs/REMIX_BATTLE_SYSTEM_PLAN.md`; changed pins are listed with old and new values; `npm run play` passes.
### Area
battle, data
### Priority
2
### Signoff
no
### Source
Remix engine session (branch rg-art, merged), 2026-12-23

## Get the user's rulings on the open Remix battle design calls
### Description
Four plan calls of the Remix battle were put to the user and not answered (Remix engine session, 2026-12-22 / 23): (1) the command menu's shape, with Row and Defend moved to side keys; (2) whether only mage classes may cast; (3) the rifleman's "Steady" replacing "Fire" as its first verb; (4) whether abilities get cast times (now none: an ability costs recovery on the next fill, `docs/REMIX_ABILITIES_PLAN.md` row "Cast shares"). Also listed as not built, for a ruling on whether to build: the mirrored view of a Back Attack and the two-sided view of Surrounded, the animated step between rows (`docs/REMIX_BATTLE_SYSTEM_PLAN.md`, the "Not built" line of the rows section), Focus's "0 evade" (`docs/REMIX_ABILITIES_PLAN.md`). This task is a question round: write each as a one-paragraph proposal with a recommendation, ask the user, record the rulings in the two plans, and file a build task per accepted item.
### Acceptance
Each call has a dated ruling in `docs/REMIX_ABILITIES_PLAN.md` or `docs/REMIX_BATTLE_SYSTEM_PLAN.md`, and accepted items exist as their own tasks.
### Area
battle, ui, docs
### Priority
3
### Signoff
no
### Source
Remix engine session (branch rg-art, merged), 2026-12-23

## Split RemixBattleMachine.ts and remixMenus.ts
### Description
`src/battle/remix/RemixBattleMachine.ts` (348 lines) and `src/scenes/battle/remix/remixMenus.ts` (262 lines) are over the project's 250-line prompt to decompose (AGENTS.md "File Size Guidelines": a heuristic, the intent is one job per module). Extract cohesive parts (for the machine: the queueing of raging heroes' turns, enemy turn resolution or the end-of-battle rewards; for the menus: the ability list and its choices) with no behaviour change, following `docs/agents/architecture.md` (battle stays rendering-free; no new import cycle).
### Acceptance
Both files under 250 lines or a one-line reason in `docs/agents/remix-world.md`; `npx tsc --noEmit -p .`, `npx vitest run tests/battle tests/scenes/battle tests/data/architecture.test.ts` and `npm run play` pass; no balance pin changes.
### Area
battle, scenes
### Priority
4
### Signoff
no
### Source
Remix engine session (branch rg-art, merged), 2026-12-23

## Commit the tools repo's harpoon and flask placeholder rows; remove the merged RW worktrees
### Description
Housekeeping left by pass RW. (1) `~/personal/terminal-fantasy-tools/items/ishapes.py` has an uncommitted change: `WEAPONS` gained `"harpoon": ("bar", 700, 90)` and `"flask": ("round", 150, 190)` (needed by `items/ilayout.py` for sheet `rw21`); commit it alone, with nothing else of that repo's uncommitted work. (2) The game repo's worktrees `.claude/worktrees/rw-weapons` (branch `rw-weapons`) and `.claude/worktrees/rg-art` (branch `rg-art`) are fully contained in `mainline` (`git merge-base --is-ancestor rw-weapons mainline`); remove the worktrees and delete the branches only after the user says so (project rule: worktrees are removed when merged; deletion is the user's word).
### Acceptance
`git -C ~/personal/terminal-fantasy-tools log -1 -- items/ishapes.py` shows the commit; after the user's word, `git worktree list` in the game repo shows neither worktree.
### Area
tools
### Priority
4
### Signoff
no
### Source
Remix engine / RW session, 2026-12-23

## Redraw the inquisitor's walk with one weapon hand on all four keys
### Description
The one real defect of the queue. The inquisitor's walk (sheet W, keys WALK_A to WALK_D) shows the sword changing hand inside the walk sequence; WALK_A's rod drawing also has three fists and its rod ends 5 px ahead of the belt fist. The user (entry A6): "This is a real defect. Document it for the factory to fix. The sword needs to stay in the same hand throughout the animation sequence." The data fix in place (`grips.walk_a`, hand-marked and locked, in the `inquisitor` block of `assets-src/gen/hero_hw.yaml`) only puts the weapon on the belt fist of that key; it does not change which hand is drawn holding it. Redraw sheet W so that the same hand holds the rod on all four keys (name the hand in the card's walk words and `hand_rule`), then remove the `grips.walk_a` hand-set. The inquisitor is the promoted class of the card `witch_hunter`; it keeps a whip-handle copy and a long-gun copy on sheet W, so the copies are drawn again too. It is row Q1 of the re-render queue, `docs/REMIX_ATTACK_OPEN_ISSUES.md` section 7 (the user's rulings of 2026-12-23 on `$TF_WIP_DIR/review/ra/12-23-approvals.html`); the detail is row RA-I-047 of `docs/REMIX_ATTACK_OPEN_ISSUES_ART.md`. The art is live in the game repo `~/personal/terminal-fantasy` (everything named here is on `mainline`) and was accepted only for now. This is a render still owed (an art request). Pack directory: `$TF_WIP_DIR/packs/chatgpt-inquisitor/` (`TF_WIP_DIR` = `~/personal/terminal-fantasy-wip`; accepted renders are `out/<sheet>.png`, `out/<sheet>-bare.png`). Pipeline: the tools repo `~/personal/terminal-fantasy-tools/hw/webui/newclass/` (read its `README.md`): the card `cards/witch_hunter.yaml` holds the pose words, `card.py check witch_hunter` must pass, `prompt.py inquisitor W` (or `fix.py inquisitor <sheet> <KEY>` for single keys) writes the prompt and the sender, `send.py` drives the browser. ChatGPT image generation is back on Sunday 2026-12-27 12:58 AM ET; Gemini (`--via gemini`) is the alternative (see `REFUSALS.md` for its content refusals). Import, in the game repo: `python3 -I assets-src/gen/hero_hw_newclass.py record inquisitor <pack> --shared` (not `--shared`: the inquisitor is on drawn group copies; use the form its block was recorded with), then `hero_hw.py cut` / `approve`, `python3 -I assets-src/build_assets.py battle_ai`, `hero_hw_frames.py reimport` and `check` (the steps and the hand-set rules are in `docs/agents/heroes.md`; a re-record drops comments and some hand-sets of the class block in `assets-src/gen/hero_hw.yaml`: restore them). Judge: `hw/webui/newclass/ACCEPTANCE.md` (N1 to N6 are not defects, D1 to D4 are), `checks.py layout` / `rods` / `skeleton`, a limb trace of every figure, `python3 -I assets-src/gen/sprite_lint.py --sheet assets-src/gen/approved/inquisitor/hw` and `hero_weapon_lint.py inquisitor` with 0 errors. The old approved sheet is retired, never deleted (`assets-src/gen/approved/_retired/<class>_hw_vN`), and the user signs off on the new picture before it replaces the approved art.
### Acceptance
A limb trace shows the same hand on the weapon in WALK_A, B, C and D; `tests/scenes/battle/weapon/weaponHandsWalk.test.ts` passes; the `grips.walk_a` hand-set is gone. Trial cut without errors; sprite lint 0 errors and weapon lint 0 errors for `inquisitor`; `python3 -I assets-src/gen/hero_hw_frames.py check` exits 0; `npx tsc --noEmit` clean; `npm run play` passes; the live-fight pins of `tests/fixtures/ra/liveFights.json` re-recorded for the class and the change stated; the row closed in the issues list and taken out of its section 7; a before / after strip and slow GIFs in `$TF_WIP_DIR/review/ra/` shown to the user, who approves the picture.
### Area
art-heroes
### Priority
1
### Signoff
yes
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Redraw the necromancer's sheets A2 and C2 in the robe
### Description
The necromancer has two looks: sheets A2 (READY, CAST and the rest of sheet A) and C2 (the dagger stab, the staff strike, the invocation) wear a brown-trimmed dark coat; sheets W2, D2 and E2 wear the concept's black ragged robe (the pack's `look.png`). The user (A3): "document as a defect and keep for now." Redraw A and C in the robe of W2 / D2 / E2, with their body-only copies and sheet A's pole copy. The user finds WALK_A the closest to the concept. Keep the hand-sets of the class block that still apply (`key_scale` on CAST and the dagger stab, the `z: front` grips of the stab's keys 2 and 3) or drop them if the new figures fit. It is row Q2 of the re-render queue, `docs/REMIX_ATTACK_OPEN_ISSUES.md` section 7 (the user's rulings of 2026-12-23 on `$TF_WIP_DIR/review/ra/12-23-approvals.html`); the detail is row RA-I-713 (with RA-I-091 and RA-I-714) of `docs/REMIX_ATTACK_OPEN_ISSUES_ART.md`. The art is live in the game repo `~/personal/terminal-fantasy` (everything named here is on `mainline`) and was accepted only for now. This is a render still owed (an art request). Pack directory: `$TF_WIP_DIR/packs/chatgpt-necromancer/` (`TF_WIP_DIR` = `~/personal/terminal-fantasy-wip`; accepted renders are `out/<sheet>.png`, `out/<sheet>-bare.png`). Pipeline: the tools repo `~/personal/terminal-fantasy-tools/hw/webui/newclass/` (read its `README.md`): the card `cards/warlock.yaml` holds the pose words, `card.py check warlock` must pass, `prompt.py necromancer A` (or `fix.py necromancer <sheet> <KEY>` for single keys) writes the prompt and the sender, `send.py` drives the browser. ChatGPT image generation is back on Sunday 2026-12-27 12:58 AM ET; Gemini (`--via gemini`) is the alternative (see `REFUSALS.md` for its content refusals). Import, in the game repo: `python3 -I assets-src/gen/hero_hw_newclass.py record necromancer <pack> --shared`, then `hero_hw.py cut` / `approve`, `python3 -I assets-src/build_assets.py battle_ai`, `hero_hw_frames.py reimport` and `check` (the steps and the hand-set rules are in `docs/agents/heroes.md`; a re-record drops comments and some hand-sets of the class block in `assets-src/gen/hero_hw.yaml`: restore them). Judge: `hw/webui/newclass/ACCEPTANCE.md` (N1 to N6 are not defects, D1 to D4 are), `checks.py layout` / `rods` / `skeleton`, a limb trace of every figure, `python3 -I assets-src/gen/sprite_lint.py --sheet assets-src/gen/approved/necromancer/hw` and `hero_weapon_lint.py necromancer` with 0 errors. The old approved sheet is retired, never deleted (`assets-src/gen/approved/_retired/<class>_hw_vN`), and the user signs off on the new picture before it replaces the approved art.
### Acceptance
One strip shows READY, CAST, a walk key, an item key, the reap and the three attacks in the same robe. Trial cut without errors; sprite lint 0 errors and weapon lint 0 errors for `necromancer`; `python3 -I assets-src/gen/hero_hw_frames.py check` exits 0; `npx tsc --noEmit` clean; `npm run play` passes; the live-fight pins of `tests/fixtures/ra/liveFights.json` re-recorded for the class and the change stated; the row closed in the issues list and taken out of its section 7; a before / after strip and slow GIFs in `$TF_WIP_DIR/review/ra/` shown to the user, who approves the picture.
### Area
art-heroes
### Priority
2
### Signoff
yes
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Redraw the dark fighter's sheet C (the drag cut) at sheet A's build
### Description
Sheet C of `dark_fighter_hero` (keys MV_DRAG_CUT_K1 to K3) was drawn a sixth small and with a slimmer build than sheet A (narrower shoulders, a smaller helm, longer legs). It is sized up by `key_scale` (0.84 / 0.9; a factor under 1 sizes up) but the body still narrows as the move starts. The user (A12): "another defect, accept for now and mark for re-rendering with chatgpt." Redraw the sheet and its body-only copy at sheet A's build and size, the rod with a cyan tip on key 3; then remove the `key_scale` and the key 3 `rod_angles` hand-sets if the new sheet reads without them. Gemini refused this class's attachments (`REFUSALS.md`): ChatGPT is the route. It is row Q3 of the re-render queue, `docs/REMIX_ATTACK_OPEN_ISSUES.md` section 7 (the user's rulings of 2026-12-23 on `$TF_WIP_DIR/review/ra/12-23-approvals.html`); the detail is row RA-I-716 (with RA-I-717) of `docs/REMIX_ATTACK_OPEN_ISSUES_ART.md`. The art is live in the game repo `~/personal/terminal-fantasy` (everything named here is on `mainline`) and was accepted only for now. This is a render still owed (an art request). Pack directory: `$TF_WIP_DIR/packs/chatgpt-dark_fighter_hero/` (`TF_WIP_DIR` = `~/personal/terminal-fantasy-wip`; accepted renders are `out/<sheet>.png`, `out/<sheet>-bare.png`). Pipeline: the tools repo `~/personal/terminal-fantasy-tools/hw/webui/newclass/` (read its `README.md`): the card `cards/dark_fighter_hero.yaml` holds the pose words, `card.py check dark_fighter_hero` must pass, `prompt.py dark_fighter_hero C` (or `fix.py dark_fighter_hero <sheet> <KEY>` for single keys) writes the prompt and the sender, `send.py` drives the browser. ChatGPT image generation is back on Sunday 2026-12-27 12:58 AM ET; Gemini (`--via gemini`) is the alternative (see `REFUSALS.md` for its content refusals). Import, in the game repo: `python3 -I assets-src/gen/hero_hw_newclass.py record dark_fighter_hero <pack> --shared`, then `hero_hw.py cut` / `approve`, `python3 -I assets-src/build_assets.py battle_ai`, `hero_hw_frames.py reimport` and `check` (the steps and the hand-set rules are in `docs/agents/heroes.md`; a re-record drops comments and some hand-sets of the class block in `assets-src/gen/hero_hw.yaml`: restore them). Judge: `hw/webui/newclass/ACCEPTANCE.md` (N1 to N6 are not defects, D1 to D4 are), `checks.py layout` / `rods` / `skeleton`, a limb trace of every figure, `python3 -I assets-src/gen/sprite_lint.py --sheet assets-src/gen/approved/dark_fighter_hero/hw` and `hero_weapon_lint.py dark_fighter_hero` with 0 errors. The old approved sheet is retired, never deleted (`assets-src/gen/approved/_retired/<class>_hw_vN`), and the user signs off on the new picture before it replaces the approved art.
### Acceptance
On the frame strip of the move the helm and shoulders are as wide as READY's (within 1 px at native size). Trial cut without errors; sprite lint 0 errors and weapon lint 0 errors for `dark_fighter_hero`; `python3 -I assets-src/gen/hero_hw_frames.py check` exits 0; `npx tsc --noEmit` clean; `npm run play` passes; the live-fight pins of `tests/fixtures/ra/liveFights.json` re-recorded for the class and the change stated; the row closed in the issues list and taken out of its section 7; a before / after strip and slow GIFs in `$TF_WIP_DIR/review/ra/` shown to the user, who approves the picture.
### Area
art-heroes
### Priority
2
### Signoff
yes
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Redraw the death knight's sheet C (the level sweep), key 1 with the blade clear of the helm
### Description
Sheet C of `death_knight_hero` (keys MV_LEVEL_SWEEP_K1 to K3) came back at 2688 x 1512 with figures about twice the planned size in finer pixels than sheet A. Sized by `key_scale` 0.88 they stand upright and narrower than READY, with finer shading; on key 1 the blade is held behind the helm, so a sword shows only above the head. The user (A13): "Another defect, accept for now and mark for re-rendering with chatgpt." A weapon over the face is not a defect (the user's ruling); the fault on key 1 is the blade being mostly hidden. Redraw the sheet and its body-only copy at sheet A's size and pixel grid, key 1 with the rod clear of the helm; then remove the `key_scale` hand-set. The class is the promoted one of the card `dark_fighter_hero`. It is row Q4 of the re-render queue, `docs/REMIX_ATTACK_OPEN_ISSUES.md` section 7 (the user's rulings of 2026-12-23 on `$TF_WIP_DIR/review/ra/12-23-approvals.html`); the detail is row RA-I-718 (with RA-I-719) of `docs/REMIX_ATTACK_OPEN_ISSUES_ART.md`. The art is live in the game repo `~/personal/terminal-fantasy` (everything named here is on `mainline`) and was accepted only for now. This is a render still owed (an art request). Pack directory: `$TF_WIP_DIR/packs/chatgpt-death_knight_hero/` (`TF_WIP_DIR` = `~/personal/terminal-fantasy-wip`; accepted renders are `out/<sheet>.png`, `out/<sheet>-bare.png`). Pipeline: the tools repo `~/personal/terminal-fantasy-tools/hw/webui/newclass/` (read its `README.md`): the card `cards/dark_fighter_hero.yaml` holds the pose words, `card.py check dark_fighter_hero` must pass, `prompt.py death_knight_hero C` (or `fix.py death_knight_hero <sheet> <KEY>` for single keys) writes the prompt and the sender, `send.py` drives the browser. ChatGPT image generation is back on Sunday 2026-12-27 12:58 AM ET; Gemini (`--via gemini`) is the alternative (see `REFUSALS.md` for its content refusals). Import, in the game repo: `python3 -I assets-src/gen/hero_hw_newclass.py record death_knight_hero <pack> --shared`, then `hero_hw.py cut` / `approve`, `python3 -I assets-src/build_assets.py battle_ai`, `hero_hw_frames.py reimport` and `check` (the steps and the hand-set rules are in `docs/agents/heroes.md`; a re-record drops comments and some hand-sets of the class block in `assets-src/gen/hero_hw.yaml`: restore them). Judge: `hw/webui/newclass/ACCEPTANCE.md` (N1 to N6 are not defects, D1 to D4 are), `checks.py layout` / `rods` / `skeleton`, a limb trace of every figure, `python3 -I assets-src/gen/sprite_lint.py --sheet assets-src/gen/approved/death_knight_hero/hw` and `hero_weapon_lint.py death_knight_hero` with 0 errors. The old approved sheet is retired, never deleted (`assets-src/gen/approved/_retired/<class>_hw_vN`), and the user signs off on the new picture before it replaces the approved art.
### Acceptance
On key 1 at least half of a long sword's blade shows outside the figure; the three figures match READY's pixel size. Trial cut without errors; sprite lint 0 errors and weapon lint 0 errors for `death_knight_hero`; `python3 -I assets-src/gen/hero_hw_frames.py check` exits 0; `npx tsc --noEmit` clean; `npm run play` passes; the live-fight pins of `tests/fixtures/ra/liveFights.json` re-recorded for the class and the change stated; the row closed in the issues list and taken out of its section 7; a before / after strip and slow GIFs in `$TF_WIP_DIR/review/ra/` shown to the user, who approves the picture.
### Area
art-heroes
### Priority
2
### Signoff
yes
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Redraw the sage with the concept picture attached
### Description
Every sheet of `sage_hero` (A, W, C, D) was drawn without the concept picture, which the renderer refused, so the look is only near the concept (white beard, teal cap and robe, tan coat). The user (A8): "Again mark as a defect for chatgpt, and accept what we have." Redraw all four sheets on ChatGPT with the pack's `look.png` attached, with the body-only copies and the pole copies of sheets A, W, D. The class is the promoted one of the card `scholar_hero` (an object rod: a tome or an orb in one hand). It is row Q5 of the re-render queue, `docs/REMIX_ATTACK_OPEN_ISSUES.md` section 7 (the user's rulings of 2026-12-23 on `$TF_WIP_DIR/review/ra/12-23-approvals.html`); the detail is row RA-I-703 of `docs/REMIX_ATTACK_OPEN_ISSUES_ART.md`. The art is live in the game repo `~/personal/terminal-fantasy` (everything named here is on `mainline`) and was accepted only for now. This is a render still owed (an art request). Pack directory: `$TF_WIP_DIR/packs/chatgpt-sage_hero/` (`TF_WIP_DIR` = `~/personal/terminal-fantasy-wip`; accepted renders are `out/<sheet>.png`, `out/<sheet>-bare.png`). Pipeline: the tools repo `~/personal/terminal-fantasy-tools/hw/webui/newclass/` (read its `README.md`): the card `cards/scholar_hero.yaml` holds the pose words, `card.py check scholar_hero` must pass, `prompt.py sage_hero A` (or `fix.py sage_hero <sheet> <KEY>` for single keys) writes the prompt and the sender, `send.py` drives the browser. ChatGPT image generation is back on Sunday 2026-12-27 12:58 AM ET; Gemini (`--via gemini`) is the alternative (see `REFUSALS.md` for its content refusals). Import, in the game repo: `python3 -I assets-src/gen/hero_hw_newclass.py record sage_hero <pack> --shared`, then `hero_hw.py cut` / `approve`, `python3 -I assets-src/build_assets.py battle_ai`, `hero_hw_frames.py reimport` and `check` (the steps and the hand-set rules are in `docs/agents/heroes.md`; a re-record drops comments and some hand-sets of the class block in `assets-src/gen/hero_hw.yaml`: restore them). Judge: `hw/webui/newclass/ACCEPTANCE.md` (N1 to N6 are not defects, D1 to D4 are), `checks.py layout` / `rods` / `skeleton`, a limb trace of every figure, `python3 -I assets-src/gen/sprite_lint.py --sheet assets-src/gen/approved/sage_hero/hw` and `hero_weapon_lint.py sage_hero` with 0 errors. The old approved sheet is retired, never deleted (`assets-src/gen/approved/_retired/<class>_hw_vN`), and the user signs off on the new picture before it replaces the approved art.
### Acceptance
A strip of the concept beside READY, CAST and WALK_A shows the same face, cap, robe and coat. Trial cut without errors; sprite lint 0 errors and weapon lint 0 errors for `sage_hero`; `python3 -I assets-src/gen/hero_hw_frames.py check` exits 0; `npx tsc --noEmit` clean; `npm run play` passes; the live-fight pins of `tests/fixtures/ra/liveFights.json` re-recorded for the class and the change stated; the row closed in the issues list and taken out of its section 7; a before / after strip and slow GIFs in `$TF_WIP_DIR/review/ra/` shown to the user, who approves the picture.
### Area
art-heroes
### Priority
3
### Signoff
yes
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Redraw the automaton and the android (the look of the two mount classes)
### Description
The automaton and the android are mount classes: no hand holds the weapon, it rides the forearm at each frame's recorded point and angle, so a long weapon reaches well past the fist. The user accepted and merged them and asked for a re-render later (A9: "Same as A8. Accept and merge, and document as a defect to re-render later."). The android's sheet C was also drawn 1.55x too large and is sized down (`oversize` and `key_scale` 1.2 in its block). Redraw the sheets on ChatGPT nearer the concept (`look.png` of each pack); the weapon's place on the arm is data (`places` and the mount group in `assets/data/weapon-motion.yaml`) and can be changed without a render: ask the user which they mean before rendering. Both classes are on the card `automaton`. It is row Q6 of the re-render queue, `docs/REMIX_ATTACK_OPEN_ISSUES.md` section 7 (the user's rulings of 2026-12-23 on `$TF_WIP_DIR/review/ra/12-23-approvals.html`); the detail is row RA-I-707 (with RA-I-099) of `docs/REMIX_ATTACK_OPEN_ISSUES_ART.md`. The art is live in the game repo `~/personal/terminal-fantasy` (everything named here is on `mainline`) and was accepted only for now. This is a render still owed (an art request). Pack directory: `$TF_WIP_DIR/packs/chatgpt-automaton/` (`TF_WIP_DIR` = `~/personal/terminal-fantasy-wip`; accepted renders are `out/<sheet>.png`, `out/<sheet>-bare.png`). Pipeline: the tools repo `~/personal/terminal-fantasy-tools/hw/webui/newclass/` (read its `README.md`): the card `cards/automaton.yaml` holds the pose words, `card.py check automaton` must pass, `prompt.py automaton A` (or `fix.py automaton <sheet> <KEY>` for single keys) writes the prompt and the sender, `send.py` drives the browser. ChatGPT image generation is back on Sunday 2026-12-27 12:58 AM ET; Gemini (`--via gemini`) is the alternative (see `REFUSALS.md` for its content refusals). Import, in the game repo: `python3 -I assets-src/gen/hero_hw_newclass.py record automaton <pack> --shared`, then `hero_hw.py cut` / `approve`, `python3 -I assets-src/build_assets.py battle_ai`, `hero_hw_frames.py reimport` and `check` (the steps and the hand-set rules are in `docs/agents/heroes.md`; a re-record drops comments and some hand-sets of the class block in `assets-src/gen/hero_hw.yaml`: restore them). Judge: `hw/webui/newclass/ACCEPTANCE.md` (N1 to N6 are not defects, D1 to D4 are), `checks.py layout` / `rods` / `skeleton`, a limb trace of every figure, `python3 -I assets-src/gen/sprite_lint.py --sheet assets-src/gen/approved/automaton/hw` and `hero_weapon_lint.py automaton` with 0 errors. The old approved sheet is retired, never deleted (`assets-src/gen/approved/_retired/<class>_hw_vN`), and the user signs off on the new picture before it replaces the approved art. The android's pack is `$TF_WIP_DIR/packs/chatgpt-android/`.
### Acceptance
The user has said what to change (the figure, or the weapon's place and length) and the before / after shows it, for both classes (`android` too). Trial cut without errors; sprite lint 0 errors and weapon lint 0 errors for `automaton`; `python3 -I assets-src/gen/hero_hw_frames.py check` exits 0; `npx tsc --noEmit` clean; `npm run play` passes; the live-fight pins of `tests/fixtures/ra/liveFights.json` re-recorded for the class and the change stated; the row closed in the issues list and taken out of its section 7; a before / after strip and slow GIFs in `$TF_WIP_DIR/review/ra/` shown to the user, who approves the picture.
### Area
art-heroes
### Priority
3
### Signoff
yes
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Redraw the apothecary's WALK_C with the dark leg forward (low priority)
### Description
Accepted for this round, not perfect: on the apothecary's walk (sheet W) the lit green leg is forward in both WALK_A and the redrawn WALK_C, so the legs do not clearly alternate. The user (A2): "Fine for now, not perfect, note as such but accept for this round." When the class is next rendered, draw WALK_C again with the dark (far) leg forward: `fix.py apothecary W WALK_C`. Judge a walk by the hip joins and the thigh overlap, never by recolouring a leg. It is row Q7 of the re-render queue, `docs/REMIX_ATTACK_OPEN_ISSUES.md` section 7 (the user's rulings of 2026-12-23 on `$TF_WIP_DIR/review/ra/12-23-approvals.html`); the detail is row RA-I-081 of `docs/REMIX_ATTACK_OPEN_ISSUES_ART.md`. The art is live in the game repo `~/personal/terminal-fantasy` (everything named here is on `mainline`) and was accepted only for now. This is a render still owed (an art request). Pack directory: `$TF_WIP_DIR/packs/chatgpt-apothecary/` (`TF_WIP_DIR` = `~/personal/terminal-fantasy-wip`; accepted renders are `out/<sheet>.png`, `out/<sheet>-bare.png`). Pipeline: the tools repo `~/personal/terminal-fantasy-tools/hw/webui/newclass/` (read its `README.md`): the card `cards/apothecary.yaml` holds the pose words, `card.py check apothecary` must pass, `prompt.py apothecary W` (or `fix.py apothecary <sheet> <KEY>` for single keys) writes the prompt and the sender, `send.py` drives the browser. ChatGPT image generation is back on Sunday 2026-12-27 12:58 AM ET; Gemini (`--via gemini`) is the alternative (see `REFUSALS.md` for its content refusals). Import, in the game repo: `python3 -I assets-src/gen/hero_hw_newclass.py record apothecary <pack> --shared`, then `hero_hw.py cut` / `approve`, `python3 -I assets-src/build_assets.py battle_ai`, `hero_hw_frames.py reimport` and `check` (the steps and the hand-set rules are in `docs/agents/heroes.md`; a re-record drops comments and some hand-sets of the class block in `assets-src/gen/hero_hw.yaml`: restore them). Judge: `hw/webui/newclass/ACCEPTANCE.md` (N1 to N6 are not defects, D1 to D4 are), `checks.py layout` / `rods` / `skeleton`, a limb trace of every figure, `python3 -I assets-src/gen/sprite_lint.py --sheet assets-src/gen/approved/apothecary/hw` and `hero_weapon_lint.py apothecary` with 0 errors. The old approved sheet is retired, never deleted (`assets-src/gen/approved/_retired/<class>_hw_vN`), and the user signs off on the new picture before it replaces the approved art.
### Acceptance
In the slow walk GIF the forward leg changes between WALK_A and WALK_C. Trial cut without errors; sprite lint 0 errors and weapon lint 0 errors for `apothecary`; `python3 -I assets-src/gen/hero_hw_frames.py check` exits 0; `npx tsc --noEmit` clean; `npm run play` passes; the live-fight pins of `tests/fixtures/ra/liveFights.json` re-recorded for the class and the change stated; the row closed in the issues list and taken out of its section 7; a before / after strip and slow GIFs in `$TF_WIP_DIR/review/ra/` shown to the user, who approves the picture.
### Area
art-heroes
### Priority
4
### Signoff
yes (the user accepted the current walk for this round; do not start without the user's word)
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Redraw the sky captain's KNEEL for a two-rod class (low priority, left by the user)
### Description
On the sky captain's KNEEL (sheet A) both rods trail from one fist and the other fist rests empty on the knee, so the off-hand weapon is not drawn on that key. The user (A1): "leave for now." Do nothing until the user asks. Then: reword KNEEL on the card for a class with two rods (one rod in each fist, both trailing on the ground), `fix.py sky_captain A KNEEL`, one drawing and its body-only copy. The class is the promoted one of the card `aeronaut`. It is row Q8 of the re-render queue, `docs/REMIX_ATTACK_OPEN_ISSUES.md` section 7 (the user's rulings of 2026-12-23 on `$TF_WIP_DIR/review/ra/12-23-approvals.html`); the detail is row RA-I-045 (card wording: RA-I-303) of `docs/REMIX_ATTACK_OPEN_ISSUES_ART.md`. The art is live in the game repo `~/personal/terminal-fantasy` (everything named here is on `mainline`) and was accepted only for now. This is a render still owed (an art request). Pack directory: `$TF_WIP_DIR/packs/chatgpt-sky_captain/` (`TF_WIP_DIR` = `~/personal/terminal-fantasy-wip`; accepted renders are `out/<sheet>.png`, `out/<sheet>-bare.png`). Pipeline: the tools repo `~/personal/terminal-fantasy-tools/hw/webui/newclass/` (read its `README.md`): the card `cards/aeronaut.yaml` holds the pose words, `card.py check aeronaut` must pass, `prompt.py sky_captain A` (or `fix.py sky_captain <sheet> <KEY>` for single keys) writes the prompt and the sender, `send.py` drives the browser. ChatGPT image generation is back on Sunday 2026-12-27 12:58 AM ET; Gemini (`--via gemini`) is the alternative (see `REFUSALS.md` for its content refusals). Import, in the game repo: `python3 -I assets-src/gen/hero_hw_newclass.py record sky_captain <pack> --shared` (the sky captain is a dual class on drawn copies: use the form its block was recorded with), then `hero_hw.py cut` / `approve`, `python3 -I assets-src/build_assets.py battle_ai`, `hero_hw_frames.py reimport` and `check` (the steps and the hand-set rules are in `docs/agents/heroes.md`; a re-record drops comments and some hand-sets of the class block in `assets-src/gen/hero_hw.yaml`: restore them). Judge: `hw/webui/newclass/ACCEPTANCE.md` (N1 to N6 are not defects, D1 to D4 are), `checks.py layout` / `rods` / `skeleton`, a limb trace of every figure, `python3 -I assets-src/gen/sprite_lint.py --sheet assets-src/gen/approved/sky_captain/hw` and `hero_weapon_lint.py sky_captain` with 0 errors. The old approved sheet is retired, never deleted (`assets-src/gen/approved/_retired/<class>_hw_vN`), and the user signs off on the new picture before it replaces the approved art.
### Acceptance
KNEEL draws both weapons, one in each fist. Trial cut without errors; sprite lint 0 errors and weapon lint 0 errors for `sky_captain`; `python3 -I assets-src/gen/hero_hw_frames.py check` exits 0; `npx tsc --noEmit` clean; `npm run play` passes; the live-fight pins of `tests/fixtures/ra/liveFights.json` re-recorded for the class and the change stated; the row closed in the issues list and taken out of its section 7; a before / after strip and slow GIFs in `$TF_WIP_DIR/review/ra/` shown to the user, who approves the picture.
### Area
art-heroes
### Priority
4
### Signoff
yes (left by the user on 2026-12-23: blocked until the user asks for it)
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Bring the Remix weapon access table and the attack moves' families into line
### Description
For 40 classes the weapon families a class may equip in Remix (`assets/data/remix/access.yaml`) differ from the families it has an attack move for (`classFamilies` and `attackMoves.<class>.moves.<id>.families` in `assets/data/weapon-motion.yaml`). A family with no move plays the class's fallback move on its fallback group's grips, so nothing breaks, but a class can equip weapons it has no drawn move for and has moves for weapons it cannot equip. The class by class list is section 3.1 of the issues list ("RA only" and "access only" columns), with the family names that differ between pass RA and pass RG (RA-I-220). First ask the user which table wins (suggested: the access table, the game's rule). Then change the losing table by data, and list every family that would need a new drawn move row (those become render tasks). It is task T1 of `docs/REMIX_ATTACK_OPEN_ISSUES.md` section 8 (the user, 2026-12-23: "Mark the rest as tasks to complete next"), in the game repo `~/personal/terminal-fantasy` (everything named here is on `mainline`).
### Acceptance
The user's choice is recorded in the issues list; a test (extend `tests/core/attackMovesValidation.test.ts`) asserts for every class that the two tables agree, or names each allowed exception with its reason; section 3.1 is rewritten to what remains; `npx tsc --noEmit` clean and `npm run play` passes.
### Area
data, battle
### Priority
2
### Signoff
yes (the user picks the winning table; no picture)
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Add the off-hand slot for the two-weapon classes
### Description
The sky captain and the blade dancer (and the barbarian line, which has a slot) fight with two weapons (`place: dual` moves in `assets/data/weapon-motion.yaml`), but for those two the second weapon is fixed by a debug scenario's `offhand` field (`src/systems/DebugScenarioLoader.ts`, `setDebugOffhands`): there is no slot to equip it. Add the slot the way the barbarian line has it: the equip screen, the save field, the access rows of `assets/data/remix/access.yaml`, and the battle view reading the equipped off-hand item in place of the debug value. Saves need no migration (the user's ruling: no save back-compat until the game is ready). It is task T2 of `docs/REMIX_ATTACK_OPEN_ISSUES.md` section 8 (the user, 2026-12-23: "Mark the rest as tasks to complete next"), in the game repo `~/personal/terminal-fantasy` (everything named here is on `mainline`). Rows RA-I-215 and RA-I-112 (KNEEL carries no off grip).
### Acceptance
A sky captain and a blade dancer can equip a second weapon in the Equip screen in Remix; a battle shows it in the off hand without a debug scenario; tests for the slot, the save round trip and the view; `npm run play` passes.
### Area
battle, scenes, data, ui
### Priority
2
### Signoff
no
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Draw the three refused pole copies (warlock sheets A and W, chronomancer sheet D), or close them on the rule
### Description
Three staff (pole) copies were refused by Gemini ("interests of third-party content providers"): the warlock's sheets A and W and the chronomancer's sheet D have no `-rod_pole` drawing (the warlock's sheet D copy was drawn later and is imported). On those sheets a staff is placed by the shared-rod rule from the base rod (`sharedRod.pole` in `assets/data/weapon-motion.yaml`), which looks right in the fights seen. Either leave it (the suggestion) and close the rows, or draw the three copies on ChatGPT: `prompt.py <class> <sheet> --attach --only rod_pole` in `hw/webui/newclass/`, file each as `out/<sheet>-rod_pole.png` in `$TF_WIP_DIR/packs/chatgpt-warlock/` and `chatgpt-chronomancer/`, add `copies: [pole]`, `key_copies` and `rods.pole` to the sheet's row in `assets-src/gen/hero_hw.yaml` as on the warlock's sheet D row, and re-import. It is task T4 of `docs/REMIX_ATTACK_OPEN_ISSUES.md` section 8 (the user, 2026-12-23: "Mark the rest as tasks to complete next"), in the game repo `~/personal/terminal-fantasy` (everything named here is on `mainline`). Rows RA-I-309, RA-I-080, RA-I-097.
### Acceptance
Either the three rows are closed with the user's word to stay on the rule, or the three copies are recorded, the trial cut has no errors, weapon lint has 0 errors for both classes, the staff fights of `tests/fixtures/ra/liveFights.json` are re-pinned with the change stated, and `npm run play` passes.
### Area
art-heroes
### Priority
3
### Signoff
yes
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Disk cleanup of the render packs, the browser scratch and the tracked source PNGs (deletes files: needs the user's explicit yes)
### Description
THIS TASK DELETES FILES. It is blocked until the user says yes in so many words; do not start it on an agent's or a coordinator's say-so. Three parts: (1) `$TF_WIP_DIR/packs` (2.8 GB by the coordinator's measure of 2026-12-23, 485 duplicate render files: rejected attempts `_a`, `_b`, parked `_x`, duplicate packs): delete rejected attempts and duplicates, keep every accepted `out/<sheet>.png` and copy, every `layout_*.json`, card output and prompt; (2) the browser scratch `.playwright-mcp` in the game repo's main checkout (1.4 GB): clear it; (3) the tracked source renders under `assets-src/gen/user_art/` (637 MB): lossless recompression only, no pixel change, and every `sha256` of `assets-src/gen/hero_hw.yaml` and the other recipes recorded again (they pin the files' bytes). List what would be deleted, with sizes, and show the user before deleting. It is task T5 of `docs/REMIX_ATTACK_OPEN_ISSUES.md` section 8 (the user, 2026-12-23: "Mark the rest as tasks to complete next"), in the game repo `~/personal/terminal-fantasy` (everything named here is on `mainline`). Row RA-I-403.
### Acceptance
The user's yes is quoted in the task; a list of the deleted files and the space freed; for part 3 a pixel comparison of every recompressed PNG with its original (identical), `hero_hw.py check` for every class, `hero_hw_frames.py check` exits 0 and `npm run play` passes.
### Area
tools, tests-infra
### Priority
3
### Signoff
yes (blocked: the user's explicit yes before anything is deleted)
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Run `npm run verify` on the merged tree
### Description
The nightly design-property suite has not been run since pass RA and the gear pass were merged to `mainline` (each merge passed the per-merge gate `npm run play` only). Run it from a `mainline` checkout of the game repo: `npm run verify` (about 1 h 20 min; `scripts/verify.sh`, report under `$TF_WIP_DIR/verify/`), detached and under `caffeinate -i` and a timeout of about twice the usual time (a run past that is a hang to diagnose, not to restart). Balance guardrails that trip are re-baselined and logged, never block; real defects are fixed or filed. It is task T6 of `docs/REMIX_ATTACK_OPEN_ISSUES.md` section 8 (the user, 2026-12-23: "Mark the rest as tasks to complete next"), in the game repo `~/personal/terminal-fantasy` (everything named here is on `mainline`). See `docs/agents/test-tiers.md`.
### Acceptance
The report under `$TF_WIP_DIR/verify/` shows every check green, or each failure is fixed or filed as its own task with the failing check's name.
### Area
tests-infra
### Priority
2
### Signoff
no
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Watch every Remix class in a running browser battle
### Description
Of the 50 classes of pass RA only the ranger has been watched in a live browser battle; the others were checked from built frames, GIFs and the pinned live-fight tests. Open each class's fight scenario in the dev server (`npm run dev`, then `http://localhost:5173/?mute=1&scenario=ra_<class>_fight`, always `mute=1`; the ids are in `assets/data/debug-scenarios.yaml`, the `ra_*` rows), let every hero attack once and cast or use an item where the party can, and look for: a weapon that jumps between frames, a weapon on the wrong layer, a move that does not play, an effect or number at the wrong time. Do not bring the browser to the front or open a new tab if the user's browser is shared. It is task T7 of `docs/REMIX_ATTACK_OPEN_ISSUES.md` section 8 (the user, 2026-12-23: "Mark the rest as tasks to complete next"), in the game repo `~/personal/terminal-fantasy` (everything named here is on `mainline`).
### Acceptance
A table of the 50 classes with the scenario watched and "clean" or what was seen; every fault filed in the issues list with a screenshot under `$TF_WIP_DIR/review/ra/`.
### Area
battle, art-heroes
### Priority
2
### Signoff
no
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Give a derived hold group its own layer rule on the shared rod
### Description
On the shared-rod path (one rod drawing a sheet; the other hold groups are placed by rule: `sharedRod` in `assets/data/weapon-motion.yaml`, `assets-src/gen/hero_hw_newclass.py` and the atlas build) a derived group takes the base rod's layer (in front of or behind the body) key by key. Each class therefore needs hand-sets in `assets-src/gen/hero_hw.yaml` (`grips.<key>.z`, `types_z`) where a short weapon vanishes behind the body or the walk reads on two layers; the weapon lint (H9) and `tests/scenes/battle/weapon/weaponHandsWalk.test.ts` catch them one at a time. Add a per-group layer rule to `sharedRod` (a short group in front where the base rod is behind and the weapon would be hidden), and remove the hand-sets it makes redundant. Row RA-I-102 of `docs/REMIX_ATTACK_OPEN_ISSUES.md`, in the game repo `~/personal/terminal-fantasy` (everything named here is on `mainline`).
### Acceptance
The rule is in `weapon-motion.yaml` with a test; the atlas is unchanged for every class but for removed hand-sets that produce the same layers; weapon lint 0 errors on every shared-rod class; `hero_hw_frames.py check` exits 0; `npm run play` passes.
### Area
battle, tools
### Priority
3
### Signoff
no
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Refit or review the bridge frames that keep a carried grip
### Description
A bridge (an in-between frame the build makes between two drawn keys) keeps the grip carried from its neighbour when the hand fit fails; where the fist moved far, the weapon can jump for a frame. The list with distances in px is row RA-I-104 of `docs/REMIX_ATTACK_OPEN_ISSUES.md` (witch_hunter, tinker, dragoon, dancer_hero, legionnaire, mystic_warrior, necromancer, abyssal_knight, inquisitor, machinist, chronomancer; 10 to 57 px), with RA-I-103 (bridges that fail their checks and show the whole key: clockmaker, tinker, plague_doctor), RA-I-105 (small moves of 5 to 7 px, not expected to show) and, in `docs/REMIX_ATTACK_OPEN_ISSUES_ART.md`, RA-I-715 (abyssal_knight) and RA-I-710 (scholar_hero `mv_gesture_b2`). Build slow GIFs of each listed animation (`assets-src/gen/hero_hw_poses.py`), look for a weapon jump, and where one shows hand-set the bridge's grip (`grips.<bridge key>` in `assets-src/gen/hero_hw.yaml`; a move's first bridge is `mv_<id>_b1`, not its alias `atk_wind1`) or improve the refit. In the game repo `~/personal/terminal-fantasy` (everything named here is on `mainline`).
### Acceptance
Each listed bridge is marked "no jump" or fixed, in the issues list; weapon lint 0 errors; pins of `tests/fixtures/ra/liveFights.json` re-recorded where a grip changed; `npm run play` passes.
### Area
art-heroes, tools
### Priority
3
### Signoff
no
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Make the importer keep hand-sets on a re-record, and allow the wide figure search per row
### Description
Three importer gaps in `assets-src/gen/` of the game repo `~/personal/terminal-fantasy` (everything named here is on `mainline`). (1) A re-run of `hero_hw_newclass.py record` rewrites the class block of `hero_hw.yaml` and drops comments and some hand-set fields of a row (the berserker's sheet A `marker_tol 125` is the known case; `key_scale` on a layout was lost too): add a selftest that re-records a class and compares the recipe field by field, and carry every hand-set (`hero_hw_newcopy.py` `carry`), RA-I-108. (2) The wide search (48 px) that lays the body-only copy on the rod drawing runs for shared-rod classes only; allow `wide` per recipe row and use it on the berserker's `mv_leap_cross_k2` and the aeronaut's EVADE, whose figures lie 8 px off (RA-I-110, and RA-I-019, RA-I-043 of the art list). (3) A kept copy whose rod reaches far past the figure on both sides is compared at a small search bound and fails (plague_doctor sheet W's pole copy, IoU 0.50 to 0.56): the wide search for kept copies too, RA-I-115 (and RA-I-083).
### Acceptance
`python3 -I assets-src/gen/hero_hw_newclass.py selftest` covers the re-record; the two figures register (no importer FLAG on those keys); the plague doctor's pole copy passes its comparison; `hero_hw_frames.py check` exits 0; `npm run play` passes.
### Area
tools
### Priority
3
### Signoff
no
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Make the review page tool apply a move step's weapon state
### Description
`assets-src/gen/hero_hw_poses.py --moves` (the tool that builds the pose pages and move GIFs for review) draws every key with the plain weapon: it does not apply a move step's `overlay` (hidden, drawn, named: a whip's wind and snap frames, a bow's drawn string), nor the flail's taut strike frame, it uses fixed key times instead of the move's `sequence`, and it never draws a projectile, a floating weapon's flight or the void walker's blink. The game does all of these (`src/scenes/battle/weapon/HeroWeaponView.ts`, `framesOf`). The pass RA review pictures of 2026-12-23 were built with a scratch wrapper outside the repo. Read the move's sequence from `assets/data/weapon-motion.yaml` in `hero_hw_poses`; its two files are over 250 lines: split first. Rows RA-I-118 and RA-I-111 of `docs/REMIX_ATTACK_OPEN_ISSUES.md`, in the game repo `~/personal/terminal-fantasy` (everything named here is on `mainline`).
### Acceptance
`python3 -I assets-src/gen/hero_hw_poses.py <class> --moves` shows the whip coiled at rest and snapping on the lash, the bow bent on the shot and the flail taut on the strike, with the move's own frame times; a selftest covers one move of each overlay state; no file of the tool is over 250 lines.
### Area
tools
### Priority
2
### Signoff
no
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Later engine gaps of pass RA: the long gun's body, dual KNEEL, unplayed cut keys
### Description
Deferred rows of `docs/REMIX_ATTACK_OPEN_ISSUES.md` section 2, in the game repo `~/personal/terminal-fantasy` (everything named here is on `mainline`); none breaks play. RA-I-107: the long gun is drawn on the bow pose's body (the atlas has one body cell a key), so the gun takes the copy's angle and fist place only and the second hand is not on the stock. RA-I-112: a dual class's KNEEL carries no off grip (the off weapon is not drawn there) and one-weapon moves of a two-rod class have no off grip on their bridges. RA-I-116: the `cut` keys of the beastmaster and the summoner (`mv_cut_k1..3` and bridges) stay on their sheets and in the atlas though the move was removed by the ruling of 2026-12-22. Decide each with the user's priorities: a second body cell for a long-gun key, off grips on KNEEL, removing the unplayed cells from the atlas (retire, do not delete, the source art).
### Acceptance
Each of the three rows is closed with what was done or with the decision not to do it; `hero_hw_frames.py check` exits 0 and `npm run play` passes after any change.
### Area
battle, tools
### Priority
4
### Signoff
no
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Reword the new-class cards for the faults every render shares
### Description
Faults that came back on every attempt are wording problems (ACCEPTANCE.md J2). In the tools repo `~/personal/terminal-fantasy-tools/hw/webui/newclass/` (cards under `cards/`, the words in `words.py` and `prompt.py`): RA-I-301, a key whose weapon fist is at the rear hip or behind the head with the other arm forward is drawn with the rear arm on both providers: apply the "h2" wording that cured the aeronaut, fencer, duelist and samurai to the cards still open (the ranger's throw key 1, the sky captain's swoop key 1). RA-I-302: shield arms swap inside a strike (valkyrie, shieldmaiden): name the shield arm and the rod arm in every key of the row. RA-I-303 (unverified): a two-rod class's KNEEL trails both rods from one fist and DEFEND drew two green rods in one fist: word both for two rods. RA-I-304: the walk of a robed or long-coated class is drawn hip-length over trousers: state the hem length on sheet W in every frame. The rows are in `docs/REMIX_ATTACK_OPEN_ISSUES.md` section 4 (game repo, on `mainline`).
### Acceptance
`python3 -I hw/webui/newclass/card.py check <card>` passes for every card changed; the generated `PROMPT_*.md` of one sheet per fault shows the new sentence; the four rows are closed in the issues list. No render is needed to close this (the next render of each class tests it).
### Area
tools
### Priority
3
### Signoff
no
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Record the Gemini sender's known behaviours and keep `--attach` the default
### Description
Rows RA-I-307 to RA-I-312 of `docs/REMIX_ATTACK_OPEN_ISSUES.md` section 4 (game repo, on `mainline`) describe how the Gemini web UI behaves for the new-class packs (tools repo `hw/webui/newclass/`, `send.py`, `prompt.py --via gemini`): follow-ups in a drawing's own chat fail ("unavailable in this turn"), so every copy goes by the attach form in a new chat (keep `--attach` the default for `--via gemini`); figures whose rod hand is placed by words against the guide come out with the rod unheld or a third hand (draw those sheets on ChatGPT or put the rod in the guide); content refusals (the ladder of `REFUSALS.md`); rods drawn loose and long, an extra rod stub in no fist, a green flask in a bare copy's fist (not reject reasons, N3). Make sure each is in `README.md` or `REFUSALS.md` with its remedy, and that `--attach` is the default in code.
### Acceptance
`prompt.py <class> <sheet> --via gemini` writes the attach form without a flag; the six behaviours are findable in `README.md` / `REFUSALS.md`; the rows are closed or marked "documented" in the issues list.
### Area
tools, docs
### Priority
4
### Signoff
no
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Tighten the new-class render checks (`checks.py skeleton` and `rods`, `fix.py`, `copies.py`)
### Description
Tools repo `~/personal/terminal-fantasy-tools/hw/webui/newclass/`; rows of `docs/REMIX_ATTACK_OPEN_ISSUES.md` section 4 (game repo, on `mainline`). RA-I-313: `checks.py skeleton` treats hands as points: it passed an arm swap, three hands and an unheld rod, and passed and failed the same drawing; the limb trace by eye stays the judge. RA-I-314: noise: "sequence changes arms" on every two-handed row; a wounded KNEEL fails against the stock upright kneel where the card has no `skeleton_keys`; a cyan tip outside the read column. Skip the arm line on two-hand rows and give the KNEEL overrides `skeleton_keys`. RA-I-315: fix drawings come back with dull green rods and `checks.py rods` says "no rod found" (the importer reads them with a tolerance up to 190): widen the check's tolerance the same way. RA-I-316: `fix.py` pole copies come out at about twice the stated length. RA-I-305 and RA-I-306 (unverified): `copies.py` asked a long-gun copy of a non-firing key for the shoulder hold in both hands, and a one-hand copy of a two-hand row says "the same hand or hands" with the REAR fist against the card's FRONT hand: check the current output first.
### Acceptance
The checks run on the accepted renders of three packs (`$TF_WIP_DIR/packs/chatgpt-arquebusier`, `chatgpt-ronin`, `chatgpt-legionnaire`) without the listed false failures; each row is closed or marked verified-not-present in the issues list.
### Area
tools
### Priority
4
### Signoff
no
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Give the sprite lint a per-sheet allow list for its known false errors
### Description
`assets-src/gen/sprite_lint.py` (game repo, on `mainline`) reports known false errors on pass RA sheets: the `side` check on the shieldmaiden's strike keys (the shield thrust forward on the same arm) and on the rune knight's cut keys 2 and 3 (and three warnings on the mystic warrior's sweep), and the thin-band check on the samurai's thrust keys (the scabbard). Add a per-sheet allow list (sheet, frame, check, reason) that turns a listed error into a note, so that an import can require 0 errors. Row RA-I-317 of `docs/REMIX_ATTACK_OPEN_ISSUES.md` section 4.
### Acceptance
`python3 -I assets-src/gen/sprite_lint.py --sheet assets-src/gen/approved/<class>/hw` reports 0 errors for shieldmaiden, rune_knight, mystic_warrior and samurai with the allowed entries printed with their reasons; the lint's selftest covers the list; an unlisted error still fails.
### Area
tools, art-heroes
### Priority
3
### Signoff
no
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Try one image that carries the rod drawing and the body-only copy
### Description
An untested idea from the coordinator's list (row RA-I-404 of `docs/REMIX_ATTACK_OPEN_ISSUES.md`, game repo, on `mainline`): a new class's sheet is two requests today, the rod drawing and its body-only ("bare") copy; one image holding both, side by side, would halve the requests against the providers' quotas. Try it on one sheet of one class in the tools repo `hw/webui/newclass/` (a `prompt.py` option that asks for both on a double-width canvas, and a splitter that files `out/<sheet>.png` and `out/<sheet>-bare.png`), and compare the result with the two-request route: do the two halves register (the importer's "body from the bare copy" log line, the drift in px)?
### Acceptance
A written result in `hw/webui/newclass/README.md`: the sheet tried, both halves' registration against the two-request render, and the decision (adopt or drop); the row closed in the issues list.
### Area
tools
### Priority
4
### Signoff
no
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Check the six unverified art rows of pass RA on their pose pages
### Description
Six rows of `docs/REMIX_ATTACK_OPEN_ISSUES_ART.md` (in the game repo `~/personal/terminal-fantasy` (everything named here is on `mainline`)) say "check the pose page first": none is known to show in play. RA-I-009 ranger sheet C, MV_CUT_K3: is the weapon in the rear fist against key 2? RA-I-015 barbarian sheet D, OFFHAND and CHANT_B: the green (main) rod is on the rear side there and on the forward side in READY; confirm what the guide draws. RA-I-019 berserker MV_LEAP_CROSS_K1 / K2: key 2's body-only figure lies 8 px off the rod drawing, key 1 is 53 px tall beside READY's 69. RA-I-043 aeronaut sheet D, EVADE: the rod figure is 8 px off the body-only figure. RA-I-048 inquisitor sheet D, ITEM: the whip-handle copy reads 90 degrees where the others read 270. RA-I-072 cleric sheet D, CHANT_B: the rod stands beside the open casting hand. Build each class's pose page and slow GIFs (`python3 -I assets-src/gen/hero_hw_poses.py <class>`), look at the named keys at 4x or more, and where the weapon visibly sits off the fist or points the wrong way hand-set it in `assets-src/gen/hero_hw.yaml` (`grips.<key>`: `at`, `angle`, `lock`; `types` for a copy). A weapon in another hand between READY and a separate pose is not a defect (N1).
### Acceptance
Each of the six rows is closed as "reads right" or with the hand-set made; weapon lint 0 errors for the classes touched; pins of `tests/fixtures/ra/liveFights.json` re-recorded where a grip changed; `npm run play` passes.
### Area
art-heroes
### Priority
3
### Signoff
no
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Deferred art defects of pass RA: redraw each with the class's next sheet render
### Description
The rows of `docs/REMIX_ATTACK_OPEN_ISSUES_ART.md` with the status "deferred" (in the game repo `~/personal/terminal-fantasy` (everything named here is on `mainline`)) are small drawing faults that do not break play and were not worth a single-figure render (the list's rule: no single-figure fix renders unless a defect breaks play; batch them per class). When a class is next rendered for any reason, read its deferred rows and draw those keys again in the same pack. The ids: section 1.1 RA-I-004 (centurion), 005, 006, 007 (hunter), 010, 012, 013 (ranger), 016, 017 (barbarian), 020 (berserker), 025 (beastmaster), 028, 029 (summoner), 030 (gravity_adept, void_walker); section 1.2 RA-I-050 (dancer_hero), 054 (blade_dancer); section 1.3 RA-I-065 (landsknecht), 069 (valkyrie), 075, 076, 077 (paladin, chronomancer), 084 (plague_doctor), 086 (druid), 087 (bard, virtuoso), 092, 094, 095 (rune_knight, mystic_warrior); section 1.4 RA-I-701, 702 (scholar_hero), 704 (blade_dancer), 705 (sky_captain), 706 (druid), 711 (paladin), 712 (valkyrie). Each render is an art request: pack `$TF_WIP_DIR/packs/chatgpt-<class>/`, the pipeline `hw/webui/newclass/` of the tools repo (`fix.py <class> <sheet> <KEY>`), the judge `ACCEPTANCE.md`, the import `hero_hw_newfix.py record <class> <pack> <stem>` for a fix render; retire the old art, the user signs off on the picture.
### Acceptance
For a class that was rendered: its deferred rows are closed with the render's name, or kept with the reason; lints with 0 errors, `hero_hw_frames.py check` exits 0, `npm run play` passes, and the user has approved the before / after.
### Area
art-heroes
### Priority
4
### Signoff
yes
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Remove the merged pass RA worktrees and branches
### Description
Pass RA is merged to `mainline` (2026-12-23). Its worktrees of the game repo `~/personal/terminal-fantasy` are no longer needed once the user has no more imports for them: `.claude/worktrees/ra-import` (branch `ra-import`), `.claude/worktrees/agent-a6abbc80e01f80235` (branch `ra`), `.claude/worktrees/ra-engine` (branch `ra-engine`); `rw-weapons` (the gear pass's, merged through `ra`) is the gear session's to remove. Before removing each: `git -C <worktree> status --short` is empty and `git branch --merged mainline` lists its branch; `ra-engine` was not at the same commit as `mainline` on 2026-12-23: check that nothing unmerged is on it (`git log mainline..ra-engine`) and ask the user if there is. Then `git worktree remove <path>` and `git branch -d <branch>` (never `-D`). Scratch outside the repo (`/tmp/ra-import/`) can go with it. Do not touch the `nightly` and `rg-art` worktrees.
### Acceptance
`git worktree list` no longer shows the three; `git branch` no longer lists `ra`, `ra-import`, `ra-engine`; `mainline` is unchanged; nothing was force-deleted.
### Area
tests-infra
### Priority
3
### Signoff
yes (only after the user says there are no more imports)
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23

## Push the tools repo's commits (or record that it has no remote)
### Description
The tools repo `~/personal/terminal-fantasy-tools` (branch `main`) holds pass RA's unpushed commits: the new-class cards, `hw/webui/newclass/` (`ACCEPTANCE.md`, `REFUSALS.md`, the attachment ladder) and, last, the blade dancer's throw taken off the card `cards/dancer_hero.yaml` (the user's ruling of 2026-12-23). Other sessions have uncommitted work there (`items/ishapes.py`, `factory/`): leave it alone. The standing rule of the game sessions is never to push without the user's word. Ask the user whether the tools repo has, or should have, a remote; push `main` on a yes.
### Acceptance
`git -C ~/personal/terminal-fantasy-tools status -sb` shows `main` level with its remote, or the README says the repo is local only by the user's decision.
### Area
tools
### Priority
3
### Signoff
yes (pushing needs the user's word)
### Source
The pass RA import session (game repo, all work merged to `mainline`), filed 2026-12-23
