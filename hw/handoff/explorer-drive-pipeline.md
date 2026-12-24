# Explorer briefing: Drive image pipeline and three hero art defects (read-only, 2026-12-13)

Worktree inspected: `/Users/wlmmoor/personal/terminal-fantasy/.claude/worktrees/hw-p2-wrap` (HEAD 08776499, clean) = `$W`.
Scratch tools live outside the repo: `~/temp/ff-game/tools/` = `$T`, `~/temp/ff-game/hw/` = `$HW`.
Nothing was submitted, edited or built. My scratch files: `/tmp/sword-explorer-drive/` (`fr.py`, PNG crops, `hist/`).
Frame coordinates are native px in the 80x80 cell, (x, y), origin top-left.

## A. Pipeline

### A1. End to end (a hero frame redraw job)

| Step | Command | Reads | Writes |
|---|---|---|---|
| 1 notes | hand-written JSON: `{KEY: "fix text"}`, optional `_refs` (`cls/key` pose refs), v3 only `_pose` | - | e.g. `$HW/v3-art/n_black_mage_fix4.json` |
| 2 pack | `TF_GAME_REPO=<repo snapshot> python3 -I -B $HW/v3-art/fixpack_v3.py <cls> <job> <notes.json>` (stock: `$HW/p2/tools/fixpack.py`) | `$T/build_hero_jobs.py`; `$TF_GAME_REPO/assets-src/gen/approved/<cls>/battle.png` (+ partner, `barbarian`); `hero_hw.cut(cls)` of the repo | `$HW/packs/hw-<cls>-<job>/`: `prompt.txt`, `1_this_hero.png`, `2_partner.png`, `3_style.png`, `4_layout_guide.png`, `5_previous.png`, optional `6_pose_ref.png`, `layout.json` |
| 3 submit | `python3 -I $T/gdrive_jobs.py submit hw-<cls>-<job> <packdir>` | pack dir | Drive `<job>/` (prompt.txt + every image; `layout.json` is NOT uploaded); local `~/temp/ff-game/gdrive-prompts/jobs.json` |
| 4 wait | `... gdrive_jobs.py wait <job> [--every 60] [--max 3600]`, `status [<job>]` | Drive listing | - |
| 5 import | from the worktree: `sh $HW/p2/tools/imp.sh <cls> <job>` = `gdrive_jobs.py fetch hw-<cls>-<job> /tmp/hw-p2/renders/hw-<cls>-<job>` then `python3 -I assets-src/gen/hero_hw.py record <cls> <job> <render.png> <pack>/layout.json` then `hero_hw.py cut <cls>` (prints errors) | Drive `output/` | `$W/assets-src/gen/user_art/<cls>/hw/hw-<cls>-<job>.png`; a render row in `assets-src/gen/hero_hw.yaml` |
| 6 approve | `hero_hw.py approve <cls>`; `python3 -I assets-src/build_assets.py battle_ai`; `hero_weapon_lint.py --all`; frame manifest batch | recipe + renders | `assets-src/gen/approved/<cls>/hw/battle.{png,json}`, `assets/sprites/battle-characters-ai.json` + `-5.png`, `assets-src/gen/hero_hw_frames.json` |

- Source of these steps: `HW_P2_HANDOFF.md:94-103`; `imp.sh` (8 lines); `gdrive_jobs.py:61-77` (submit), `:108-116` (fetch), `:119-127` (wait).
- WARNING: `record` rewrites `hero_hw.yaml` with `yaml.safe_dump` and drops all comments (`hero_hw.py:76-77`; `HW_WRAP_HANDOFF.md` "Things that bite"). The two fix4 imports on this branch must have added their rows another way; how is UNVERIFIED.
- `gdrive_jobs.py wait` takes ONE job (`rest[0]`, `:141-144`); `HW_P2_HANDOFF.md:99` says "wait <jobs...>", which the code does not do.
- Pack assembly: `fixpack.py` calls `build_hero_jobs` as `B`. Image 1/2 = `B.sheet_keys()` of the PRE-HW approved sheet (`approved/<cls>/battle.png`, 6 poses + kneel; `build_hero_jobs.py:173-185`), image 3 = barbarian sheet, image 4 = `B.guide()` (3x3 grid of 276 px boxes on 1024x1024 magenta, box scale 3.45; `:203-222`), image 5 = the current cut of each key from `hero_hw.cut` (the HW art).
- Prompt = `B.prompt()` (`:237-262`): redraw the same hero from image 1 in image 3's style, one figure per box, READY's 14 most-used colours as hex (`palette_hex`, `:265-272`), the MARKER rule (`:225-234`: no weapon drawn, a 3 px cyan/yellow stick through the fist, "where a part would cross the body, leave that part out"), the pose list, format rules (flat #FF00FF, no text, one square image). `fixpack.py` appends "THIS IS A CORRECTION JOB ... fixing exactly this:" + the notes + "never draw any part of the marker stick over the body".
- Stock pose text (`build_hero_jobs.py:73-137`, `KEYS`; no-shield overrides `:62-70`). `WALK_A` (`:92-93`): "stepping forward to the left (walk frame A: the near foot forward), the weapon carried low in the near hand, blade pointing down and forward", grip tag `front`. It predates the hand rules (D-HW38/40).
- What `fixpack_v3.py` changed (diff vs `p2/tools/fixpack.py`: docstring + 2 lines): notes may carry `_pose: {KEY: [text, grip]}`, which overwrites `B.KEYS[KEY]` before the prompt and layout are built. For fix4 it set WALK_A to "... the staff is carried in the near (screen-left) hand, gripped at the MIDDLE ... that hand is BEHIND the body" with grip `back` (so `layout.json` grips WALK_A = `back`, importer z back). Caveat: `B.pose()` returns `NO_SHIELD[k]` first for READY / DEFEND / OFFHAND on non-shield classes (`:159-160`), so `_pose` cannot override those three keys for the 10 P2 classes.
- fix4 packs were built against `$HW/v3-art/repo-61296bb4/` (a `git archive` of the branch at 61296bb4), noted in `$HW/v3-art/submitted.md`.
- No `CAST_RISE` key exists in the job tables: `cast_gather`, `cast_rise`, `cast_release`, `kneel_in*`, `*_b1..b3`, `idle_b` are bridges made by `assets-src/gen/hero_drawn.py:36-60` from the drawn keys (`cast_rise` = `cast` re-timed 0.35 toward `ready`).

### A2. Who generates, turnaround, limits

- Automated on the user's side. `gdrive_jobs.py:1-6,13-14`: "the user's ChatGPT assistant follows" the Drive layout, writes `output/<job>/` and moves inputs to `processed/<job>/`. `docs/MONSTER_REGEN_PLAN.md:218`: "The Drive assistant picks jobs up every 30 min". `:17`: "the Drive assistant handles one image per job". `HW_P2_HANDOFF.md:129`: "Never ask the user to prompt ChatGPT; use `gdrive_jobs.py`". What runs that assistant (a scheduled ChatGPT task or other) is not in the repo or `$T`: UNVERIFIED. No local watcher exists in `$T` (only pack builders and `gdrive_jobs.py`).
- Observed turnaround of the two jobs: submitted 2026-12-13 12:21 (black_mage) and 12:22 (black_wizard) per `jobs.json`; fetched renders in `/tmp/hw-p2/renders/hw-<cls>-fix4-walk/` carry mtimes 12:35:45 and 12:35:40 (rclone keeps the Drive modification time: assumption), so about 14 min. Imported and committed at 13:22:34 (652bcab5) and 13:26:53 (01eabd05).
- Returned files are already exact pixel art: 1024x1024 RGB, 15 colours (a1: 17 incl. magenta and the two marker colours), every colour run a multiple of 3 px (measured on a1 and both fix4 renders). So the art grid is 3 render px per art px. How the ChatGPT side achieves that is UNVERIFIED.
- Limits found: 9 keys per job (3x3 guide; `class_jobs` chunks by 9, `build_hero_jobs.py:152-156`); one output image per job; a job name can be used once (`gdrive_jobs.py:63-67`); `wait` polls every 60 s, gives up after 3600 s; long waits under `caffeinate -i`. No quota or rate limit is recorded in the files searched (handoffs, `docs/HERO_WEAPON_PLAN.md`, `docs/MONSTER_REGEN_PLAN.md`, `$T`). Throughput evidence: `jobs.json` holds 444 jobs, 202 submitted on 2026-12-09.
- Cost rule: `HW_P2_HANDOFF.md:130` "Gemini and OpenAI are paid: use them only on request. Bedrock is free"; `docs/HERO_WEAPON_PLAN.md:22` (S1) "ChatGPT renders only, through the Drive pipeline. No Bedrock or Gemini art".

### A3. What the importer does (`assets-src/gen/hero_hw.py`)

- `record` (`:63-78`): copies the render to `user_art/<cls>/hw/hw-<cls>-<job>.png`, adds `{job, file, sha256, tool, layout{keys, boxes, grips, scale, foot, canvas, k_from}}` to `hero_hw.yaml` `<cls>.renders`. `source()` refuses a render whose sha256 differs (`:81-85`).
- `cut` (`:148-310`), per job (`a1` first, then the others sorted by name):
  - figure mask = not magenta; marker px (pure cyan / yellow, a 6 px fringe, and saturated cyan or yellow-lime hues within 14 render px of a marker) leave the figure (`_marker_all`, `:93-123`); boxes assign px to keys.
  - Scale k (render px per native px): a1 uses the guide scale 3.45 when READY is within 10 % of the old sheet's READY height (`:169-171`); other jobs use a1's; a fix job whose keys differ by more than 6 % from their earlier native heights is sized from its own keys (`:177-184`, D-HW32 8). Recorded: black_mage a1/a2/b1 k 3.45, fix1 3.034, fix4-walk 3.019; black_wizard fix4-walk 3.062 (`approved/<cls>/hw/battle.json` `k`).
  - Downscale: `monster_sheet_cut.native` (`monster_sheet_cut.py:162-190`): majority palette label per native cell, opaque when over half the cell is figure, specks dropped, a dark outline ring added. With k 3.45 over a 3 px art grid this is a 0.87x non-integer resample (see B6).
  - Palette: one 16-colour palette over every job, or the recipe's locked `palette` (D-HW24, `:193-197`). black_wizard, white_mage, monk, red_mage have a locked palette; black_mage has none (recipe keys: only `grips`). The fix4 job did not change black_mage's palette (measured).
  - A key drawn by a later job replaces the earlier copy whole (`:200-204`, D-HW32 4).
  - Placement: `place()` (`:403-427`): READY centred, every key's foot anchor on READY's, lowest row on row 76, up to 16 px slide to stay in the cell. Grips: read from the marker, or recipe overrides (`at`, `angle`, `lock`, `placed`, `z`, `stow`), holes left by the marker near the grip filled (`hero_holes.fill_near`, `:293-296`), hand fit (`fit_hands`, `:313-362`).
- Guards: `approve` (`:500-518`) refuses on cut errors and on weapon-lint errors (`weapon_gate`, `:521-543`), restoring the previous sheet. `check` re-imports byte for byte (`:546-556`). `hero_hw_frames.py` pins every atlas frame by hash; a changed frame must be listed in a batch with its reason (docstring `:1-27`); the fix4 entries are `hero_hw_frames.json:1649-1662` ("hw-weapons-v3-black_mage-fix4-walk" and the wizard's).
- There is NO region or diff guard: nothing compares a redrawn key with its previous version or limits changes to the requested area. The manifest only records that the whole frame changed. (The only bounds check, `hero_hw_redraw_bounds.py`, applies to hand redraws.)
- Provenance: the render row in `hero_hw.yaml` (black_mage fix4 at `:415-416`, black_wizard at `:1103-1104`; `tool: ChatGPT (user Drive pipeline)`, 70 rows; `hand redraw ...`, 19 rows), `approved/<cls>/hw/battle.json` (`backend: user`, `tool`, `k`, `palette`, `grips`), the manifest batch, and the local `jobs.json` + pack dir + notes JSON outside the repo.
- Cache key tied to `characters.yaml`: it belongs to the PRE-HW Gemini sheets (`approved/black_mage/battle.json:7`, `approved/black_wizard/battle.json:7`, field `cache_key`); `assets-src/gen/selftest.py:306-307` checks the planned key equals the approved one. The brief text is at `characters.yaml:70` (black_mage "short gold rod") and `:119` (black_wizard "purple rod"). The HW importer does not use this key.

### A4. Safety rules recorded for the Drive

- Never move or delete anything on the user's Drive unless asked (`HW_P2_HANDOFF.md:128`, `HW_WRAP_HANDOFF.md:138`).
- Keep credentials out of logs; keep the rclone token private (same lines). The credential is the rclone remote `gdrive:` in the user's `rclone.conf`; the tool holds no secret itself.
- Use is approved per request: on 2026-12-13 for the two walk frames only; ask before submitting anything else (`HW_WRAP_HANDOFF.md:137-138`).
- Tool rules (`gdrive_jobs.py:13-15`): touch only folders named by a job this tool submitted; never delete or move on the Drive (the assistant moves inputs); job names `[a-z0-9][a-z0-9_-]*`, never `output` / `processed`; a name already present on the Drive or in `jobs.json` is refused.
- Do not add remotes or push repo data off-host (git steering). Review images go to `~/temp/ff-game/`, never the Desktop.

### A5. Non-ChatGPT route for small local redraws

- `assets-src/gen/hero_hw_redraw.py` (297 lines; docstring `:1-47`; D-HW33 at `docs/HERO_WEAPON_PLAN.md:657-680`). Recipe `gen/hero_hw_redraw.yaml`: per class, per job, the source job (`from`) and per key a list of pixel ops in that job's render px: `erase`, `erase_rect`, `paint`, `paint_rect`, `recolor`, `copy`, `marker`, `marker_src`; a key may start as `copy_of` another key. `build <class> <job>` writes the render and records it (`tool: hand redraw ...`, layout `k_from` keeps the source job's scale), then the normal importer cuts it. `check` rebuilds every job px for px; `verify` runs acceptance rules (`clear`, `absent`, `empty`, `two_fists`, `angle`, `arc`).
- Properties: deterministic, every untouched px of the key stays byte-identical, every op must stay inside the key's guide slot (`hero_hw_redraw_bounds.py`), the class palette is locked first. It works in render px of the source job (3 render px per art px), so it can add or restore single art pixels.
- Measured: 19 hand-redraw render records covering 28 keys (white_mage 7 jobs, black_wizard 7, monk 4, red_mage 1). The handoff says 27; the recipe shows 19 files / 28 keys.

## B. Art defects (measured)

### B6. Black mage `cast` and `cast_rise`: eyes

- Atlas names: sheet `black_mage@hw`, frames `cast` (index 1), `cast_rise` (28), `cast_release` (29) on page `battle-characters-ai-5.png`. `cast_rise` and `cast_release` are pixel-identical bridges of `cast`.
- Method: eye px = opaque non-black islands (<= 6 px) fully enclosed by the face-shadow component (largest near-black blob in the upper figure); "gold" = one of (231,198,107), (198,181,132), (198,165,99).

| Frame | island px in face shadow | gold px | where |
|---|---|---|---|
| `cast` | 1 | 0 | one brown px (123,90,57) at (33,31) |
| `cast_rise`, `cast_release` | 1 | 0 | same px |
| `ready` (also `idle_b`, `cast_gather`) | 2 real eye px of 5 islands | 1 | brown (32,30), gold (37,31) |
| `chant_b` | 5 | 2 | (37,27-29), (42,28-29) |
| `walk_a` | 6 | 4 | (28,30-31), (33-34,29-31) |
| `victory` / `hurt` | 4 / 4 | 2 / 2 | two 1x2 eyes |

- So the eyes are absent in `cast`, `cast_rise`, `cast_release` (0 gold px), and READY itself is weak (1 gold px). Other frames with 0 gold eye px: `down`, `kneel_in1`, `kneel_in2`, `kneel_b`.
- Cause: NOT the ChatGPT render. The tracked raw render `assets-src/gen/user_art/black_mage/hw/hw-black_mage-a1.png` (CAST box 374,62-650,338) has both eyes: 4 gold art px, each eye 1 art px wide, at art cells (45,30), (45,32) and (51,31), (51,32) of the box's 3 px grid (render px x 135-137 and 153-155, y 90-98 inside the box). The importer lost them: a1 is cut at k 3.45 over a 3 px art grid, and a 1-art-px-wide feature is out-voted in the majority resample (`monster_sheet_cut.py:180-184`). Raw READY has only 1 gold px + 1 brown px, so ChatGPT drew READY's eyes weakly too.
- History: `cast` comes from job `a1`, first imported in d2c77dc8 (2026-12-11 09:27, "hw-p2: the five mages imported and gated"). The `cast` cell is byte-identical in all 5 revisions of `approved/black_mage/hw/battle.png` (d2c77dc8, fcfc01d7, 9bb51014, f463a748, 652bcab5): it never had eyes in the HW sheet. The fix4-walk job changed only `walk_a`.
- Versions with eyes: (1) the raw render above (in git since d2c77dc8); (2) the pre-HW Gemini sheet `assets-src/gen/approved/black_mage/battle.png` (poses ready, attack, cast, ...), whose cast shows two clear eyes (viewed; different drawing, not a drop-in).
- Fix options the pipeline already supports: a hand-redraw job (`hero_hw_redraw.py`, `paint_rect` of 2 gold art px per eye on CAST from job a1) restores them without a Drive job; black_mage has no locked palette, so pin it first as batch D did for the other classes.

### B7. Ninja `kneel`: front leg

- Atlas: sheet `ninja@hw`, frame `kneel` (index 5); `kneel_b`, `kneel_in1`, `kneel_in2` derive from it.
- Fully enclosed transparent px: 0 (4-connected flood from the cell border; no semi-transparent px). The defect is an open slot, not a closed hole: a transparent column at x 20-24, y 59-65 (23 px) that cuts the front shin below the fist and opens into the gap between the front boot and the planted hand. The whole roofed concavity is 113 px, bbox (20,59)-(30,76). Same measure on other classes' kneel: thief 17, master 7, black_mage 15, warrior 72, monk 88 (those are gaps between legs, viewed only for thief).
- Origin: the hero art itself. In the raw render `assets-src/gen/user_art/ninja/hw/hw-ninja-a1.png` (KNEEL box) the yellow marker end (9 render px wide, box y 204-215) sits under the fist, and directly below it ChatGPT painted a magenta column down to the ground: 45 render px = 15 art px = 13 native px, at least marker-wide. The prompt's rule "where a part would cross the body, leave that part out" was drawn as a cut through the leg. Not weapon compositing: the hero-only frame shows it, and the kneel grip is a hand-placed lock at (22,55), 270 deg, directly above the slot.
- W9 (hole lint, `hero_weapon_lint.py:15,139-147`) only sees enclosed gaps, so it did not flag this.
- History: job `a1`, imported in f6ad9d51 (2026-12-11 09:05, "hw-p2: thief, ninja, monk, master imported"). The `kneel` cell is byte-identical at f6ad9d51, 5c6b753b and HEAD. No intact HW version exists; the raw render has the same slot. The pre-HW kneel is `assets-src/gen/approved/ninja/battle_kneel.png` (different drawing; not checked for this defect).
- Not in `~/temp/ff-game/review/hw-weapons-v3/00_SPRITE_DEFECTS.txt` (no ninja kneel or black_mage cast row found by grep).

### B8. Black wizard `walk_a`: before / after job `hw-black_wizard-fix4-walk`

- Compared the atlas frame at `01eabd05^` and `01eabd05` (page 5 + JSON via `git show`); the frame at HEAD equals the post-job frame.
- 755 px differ = 11.8 % of the 80x80 cell = 36.6 % of the figure (union of opaque px, 2062). 620 are recolours of px opaque in both, 135 are alpha changes; opaque px 2039 -> 1950. No shift of up to 3 px reduces the count, so it is a redraw, not a re-placement.
- Bounding box of the changes: (14,6)-(52,75), nearly the whole figure. By 10 px row band from the top: 32, 108, 186, 113, 111, 90, 85, 30. By column band: 0, 76, 278, 204, 184, 13, 0, 0.
- The job asked for the fist at about (19-20, 54) only. Changes inside a generous hand zone (x 10-30, y 44-66): 164 px; outside it: 591 px (78 % of the changes). Top recolour pairs are outline / dark-purple swaps: (33,8,41)->(6,4,10) 69 px, the reverse 41 px, (99,33,140)->(6,4,10) 28 px.
- Palette unchanged (locked); grip unchanged (19.5, 54), 310 deg, z back; only `walk_a` changed in the class.
- Same measure for black_mage (`652bcab5^` -> `652bcab5`): 70 px = 1.1 % of the cell = 3.7 % of the figure, bbox (11,7)-(48,63), 50 px in the hand zone and 20 outside.
- The previous black_wizard `walk_a` was the hand redraw `fix3-walk` (keys WALK_A, WALK_B), still tracked at `assets-src/gen/user_art/black_wizard/hw/hw-black_wizard-fix3-walk.png`; the pre-job sheet is `git show '01eabd05^:assets-src/gen/approved/black_wizard/hw/battle.png'`. Review image: `~/temp/ff-game/review/hw-weapons-v3/00_ART_black_wizard_walk_a.png`.

## Recommendations

1. Treat B6 as an importer loss, not a model fault: restore the CAST eyes with a hand-redraw job; the bridges follow on rebuild.
2. For B7, redraw the shin through the slot (hand redraw `paint` in a1's render px, or a Drive fix job that says the leg must be drawn whole and the marker only over magenta).
3. For B8, the least-change route is a hand redraw of only the fist on top of `fix3-walk`; a Drive job cannot be confined to a region, and the importer has no guard that would catch a re-shade.
4. Any new Drive submission needs the user's go-ahead first (A4).
