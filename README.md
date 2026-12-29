# terminal-fantasy-tools

The tooling round the game repo (`terminal-fantasy`): the tools that request art from the
owner's ChatGPT assistant and bring the renders back, the nightly verify scheduler, the measuring scripts behind the
original's fact files (the game repo's `docs/orig-facts/`), and the art specs. It was split out of the scratch folder `~/temp/ff-game` on 2026-12-13.

The split:

| Where | Holds |
|-------|-------|
| The game repo (`TF_GAME_REPO`) | Everything the game and its gates need: sources, tracked renders (`assets-src/gen/user_art/`), approved sheets, the importers |
| This repo | Tools that build job packs, exchange them over Google Drive, run the overnight tests and report |
| The wip folder (`TF_WIP_DIR`) | Transient packs, fetched renders, review sheets, logs, the nightly's reports. Not a repo; anything in it can be rebuilt or deleted |

## Layout

| Path | What |
|------|------|
| `config.sh`, `tfconfig.py` | The two locations every tool uses (below) |
| `jobs/` | `gdrive_jobs.py` (submit, status, wait, fetch) and its manifest `jobs.json` |
| `packs/` | The pack builders (`build_*`), the town-house importer and build step, the Cornelia Castle composers |
| `msr/` | Pass MSR (monster redraw) helpers: batch wait, cut, approve, compare, the integration gates `int.sh` |
| `hw/` | Pass HW (hero redraw) import and fix-pack tools |
| `hw/sword_eval/`, `hw/fam_eval/` | Pass HW blind-evaluation harnesses (swords; every weapon family): units, parity, packets, rubric, aggregation. `hw/sword_eval/snapshot_diff.py` is the `--engine` of the game's `hero_hw_gates.py check` (G11). Rounds and snapshots stay in `$TF_WIP_DIR/hw/sword-v1/` |
| `hw/handoff/` | Pass HW designs and the rulings R1-R25 (`hw/handoff/README.md`) |
| `items/` | Pass IA (item art) pack tools: sheet guides, prompts and the render checks of the item card's pictures (`items/README.md`) |
| `factory/` | Pass SF, the software factory: the queue's dispatcher, workers, reviewer, integrate step, art director, intake and the review site (`factory/PLAN.md`; the game repo's `docs/agents/factory.md`) |
| `nightly/` | `nightly-verify.sh` and `nightly-install.sh` (the launchd agent `dev.terminalfantasy.verify`) |
| `specs/` | The art framework, pack READMEs and prompt templates (`specs/README.md`) |
| `research/steps/` | The scripts that measured the original's steps and this game's against them (pass S1) |
| `deprecated/` | Scripts of finished passes, not maintained (`deprecated/README.md`) |
| `rename_guard.py` | Pass RN's guard: lists every line and name of the live tools (outside `deprecated/`) that still carries the game's old name, and exits 1 on one (`python3 -I rename_guard.py`, `--selftest`) |
| `import-sources.sha256` | The checksum of every source file at the import, for the cutover check below |

## Prerequisites

- Python 3.12 with Pillow, numpy and PyYAML (`requirements.txt` pins the versions in use). The tools run as
  `python3 -I <tool>`.
- `rclone` with a remote named `gdrive` in `~/.config/rclone/rclone.conf`, confined to the Drive exchange folder.
  That file holds the Drive credential. It is not part of this repo and must never be copied into it.
- zsh (the `msr/` and `packs/` shell scripts), bash (the nightly), git, and for the nightly Node with `npm`.
- `hw/shot.mjs` needs Playwright: `npx playwright install chromium`, or `PLAYWRIGHT_MODULE` and `CHROME_PATH`.

## Configuration

`config.sh` (shell) and `tfconfig.py` (Python) define the same two variables. Set them in the environment to override.

| Variable | Default | Meaning |
|----------|---------|---------|
| `TF_GAME_REPO` | `$HOME/personal/terminal-fantasy` | The game checkout the tools read and import into |
| `TF_WIP_DIR` | `$HOME/personal/terminal-fantasy-wip` | Scratch and output root |

- `TF_GAME_REPO=<worktree> <tool>` points one command at a worktree. `msr_variants.py`, `msr_kneel_fit.py` and
  `msr_smooth.py` read `MSR_REPO` before that. The older name of the variable is gone (pass RN, 2026-12-24).
- The `msr/msr_*.sh` scripts change the checkout they work in (record, retire, approve). Point `TF_GAME_REPO` at a
  worktree of the game repo rather than at the main checkout.
- Tools that took the repo as their first argument still do: pass `"$TF_GAME_REPO"`.
- Some tools use paths relative to the current folder (`hw/*.py`, `hw/imp.sh`, `packs/town_houses_build.sh`,
  `msr/int.sh <worktree>`): run them from the game checkout being edited.
- `TF_JOBS_MANIFEST` names another job manifest than `jobs/jobs.json`. `HW_PROFILES` names the class x profile
  matrix (default `$TF_WIP_DIR/hw/p1/profiles.json`, written by `npm run hero-profiles -- --json FILE`).

Under `TF_WIP_DIR` the tools use `packs/<pipeline>/<job>/`, `renders/<pipeline>/<job>/`, `review/<pipeline>/`,
`hw/` (HW debug sheets), `logs/`, `tmp/`, `research/` and `verify/`. `python3 -I tfconfig.py` prints both values.

## The art-job pipeline

One job is one folder of inputs on the Drive and one render back.

1. **Build the pack folder**: `prompt.txt`, the reference images, usually `layout.json` (the importer's contract).
   ```sh
   . ./config.sh
   python3 -I packs/build_monster_jobs.py build "$TF_WIP_DIR/packs/msr" goblin    # writes .../msr/msr-goblin/
   ```
2. **Submit**. The job name is `[a-z0-9][a-z0-9_-]*`, never `output` or `processed`. The tool refuses a name already
   in `jobs/jobs.json` or on the Drive, uploads `prompt.txt` and each image to `gdrive:<job>/` with `rclone copyto`,
   and records `{pack, files, submitted}` in `jobs/jobs.json`. Commit that file after a submit.
   ```sh
   python3 -I jobs/gdrive_jobs.py submit msr-goblin "$TF_WIP_DIR/packs/msr/msr-goblin"
   ```
3. **The owner's ChatGPT assistant draws.** It reads `<job>/`, writes the render to the Drive's `output/<job>/` (or
   a flat `output/<job>-<id>.png`) and moves the inputs to `processed/<job>/`. This tool never deletes or moves
   anything on the Drive.
4. **Watch and fetch.**
   ```sh
   python3 -I jobs/gdrive_jobs.py status [msr-goblin]                 # queued / processed / done, per job
   python3 -I jobs/gdrive_jobs.py wait msr-goblin --every 60 --max 3600
   python3 -I jobs/gdrive_jobs.py fetch msr-goblin "$TF_WIP_DIR/renders/msr/msr-goblin"
   msr/msr_wait.sh "$TF_WIP_DIR/renders/msr" 86400 msr-goblin msr-ogre   # a batch: fetch each as it lands
   ```
5. **Import in the game repo.** The importer copies the render into `assets-src/gen/user_art/` (tracked), records
   its sha256 in a recipe, and cuts the approved sheet. From the game checkout:
   ```sh
   python3 -I assets-src/gen/monster_sheet.py record goblin "$TF_WIP_DIR/packs/msr/msr-goblin" "$TF_WIP_DIR"/renders/msr/msr-goblin/*.png
   python3 -I assets-src/gen/monster_sheet.py cut goblin --out "$TF_WIP_DIR/review/msr/goblin"
   python3 -I assets-src/gen/monster_sheet.py approve goblin
   ```
   `msr/msr_cut.sh goblin msr-goblin` and `msr/msr_approve.sh goblin` do these steps with the retire, lock, check
   and lint round them; `msr/msr_batch.sh <log> <job> ...` runs both for many jobs.

### Sub-pipelines

Importers are in the game repo under `assets-src/gen/`.

| Art | Pack builder (this repo) | Importer (game repo) |
|-----|--------------------------|----------------------|
| Heroes, pass HW | `packs/build_hero_jobs.py build <out> <class> [job ...]`, `weapons <out> <sheet>`; corrections: `hw/fixpack.py`, `hw/fixpack_v3.py <cls> <job> <notes.json>` | `hero_hw.py record`, `cut`, `approve` (`hw/imp.sh <cls> <job>` fetches, records and cuts) |
| Monsters, pass MSR | `packs/build_monster_jobs.py build <out> <sprite ...>`, `fix`, `b` | `monster_sheet.py record`, `cut`, `approve` (`msr/msr_cut.sh`, `msr_approve.sh`, `msr_batch.sh`) |
| Site packs (Classic sites, site textures) | None live: the passes are finished. Their generators are `deprecated/cs<N>_art_pack/tools/gen_jobs.py`, `deprecated/cs2_texture_pack/tools/gen_pack.py`, `deprecated/classic_pass/` | `cs<N>_art_cut.py --add PACK`, `cs2_tex_cut.py --add PACK_DIR RENDER` |
| Dungeon props | `packs/build_dungeon_packs.py <repo> <native_dir> <out>` | `dungeon_user.py` |
| World icons | `packs/build_ow_packs.py <repo> <native_dir> <ref1.png> <ref2.png> <out>` | `landmark_user.py` |
| Town props | `packs/build_prop_packs.py <repo> <native_dir> <onrac_crop.png> <gaia_crop.png> <out>` | `town_dress_user.py` |
| Town set pieces | `packs/build_setpiece_packs.py <repo> <out>` | `setpiece_user.py` |
| NPCs | `packs/build_npc_packs.py <repo> <queen_pack_dir> <out>` | `field_user.py cut`, `approve` |
| Town houses | `packs/build_house_jobs.py <repo> <town> <spec.json> <out>` (specs: `specs/town_houses/`) | `packs/import_town_houses.py <repo> <town> <prefix> <jobs_dir> <spec.json>` wires the renders into `setpiece_user.py` and `town_theme.py`; then `packs/town_houses_build.sh <town> <layout script> <w> <h>` |
| Castles | `packs/build_castle_jobs.py <repo> <out>`, `build_cornelia_keep_job.py`, `build_cornelia_kit_job.py`, `build_cornelia_overlay_job.py`; `compose_cornelia_castle.py <out.png>` and `patch_cornelia_turrets.py SRC OUT` make the tracked render | `setpiece_user.py` |
| Class battle sheets | Hand-made from `specs/class_pack/` | `hero_user.py cut`, `approve` |
| Class field packs | The game repo's `assets-src/gen/class_field_pack.py` (template: `specs/class_field_packs/_template/`) | `field_user.py cut`, `approve` |
| Airship views, bestiary one-offs | Hand-made (`specs/airship_pack/`, `specs/piranha_pack/`) | `airship_user.py write`, `monster_user.py cut`, `approve` |

The castle tools keep their job folders, each with its fetched render in `result/`, under
`$TF_WIP_DIR/packs/castles/`. The house specs expect theirs under `$TF_WIP_DIR/packs/town_houses/<town>/`.

## The nightly

`nightly/nightly-verify.sh` runs the game repo's `scripts/verify.sh` on `mainline` at 02:30 through the launchd user
agent `dev.terminalfantasy.verify`. It skips on battery, runs under `caffeinate`, holds a lock, works in its own worktree
`.claude/worktrees/nightly` of the game repo (detached at `mainline`, reset each night, own `node_modules`, `npm ci`
when `package-lock.json` changes), skips a `mainline` that is already green, retries once on exit 144, and posts a
macOS notification. It exports `TF_WIP_DIR` to `verify.sh`. Each night it also removes every untracked and ignored
file under the worktree's `assets-src`, so the checks read only what a clean checkout of `mainline` has. A
`TF_GAME_REPO` that is not a git checkout is logged to `nightly.log` and notified as RED.

Before `verify` starts, and with its lock already held, it waits up to 30 minutes (`TF_NIGHTLY_BATCH_WAIT`, seconds)
for a factory batch that is live (the `batch` record of `$TF_WIP_DIR/factory/state.json`), so that the batch's play
gate does not run beside the suite; past the bound it starts anyway and logs it. The factory's side of this (no new
run while the lock is held) is `factory/PLAN.md` section 4.

```sh
nightly/nightly-install.sh install       # write ~/Library/LaunchAgents/dev.terminalfantasy.verify.plist and load it
nightly/nightly-install.sh uninstall     # unload it and remove the plist
nightly/nightly-install.sh status        # loaded or not, the last results
nightly/nightly-install.sh run           # start it now
nightly/nightly-install.sh print-plist   # print the plist, change nothing
nightly/nightly-verify.sh --now          # a manual run without the power check
```

Reports go to `$TF_WIP_DIR/verify/`: `<date>T<time>-<sha8>/report.md` and a log per check, `latest.txt`
(every verify run under that folder), `nightly.txt` (the nightly's own runs only: what the factory's intake reads),
`last-green`, `nightly.log`, `nightly-run.log`, `launchd.out.log`, `launchd.err.log`. `install` writes the current
`TF_GAME_REPO` and `TF_WIP_DIR` into the agent's environment. The plist has no `ProcessType` and no `LowPriorityIO`
key: they kept the run on the efficiency cores (4 h instead of 1 h 20 min) and tripped two test timeouts.

## Cutover

These steps are deliberately not done yet. Do steps 2-6 in the same sitting as the merge of step 1: the merge deletes
`scripts/nightly-verify.sh` from the game repo, which is the script the currently installed launchd agent runs, so
the old nightly is dead from the merge until `install` (step 6). Every command runs from this repo's root, after
`. ./config.sh`, with `TF_GAME_REPO` on the game's main checkout.

1. Merge the game repo's branch `temp-closeout` into `mainline` (the integrator's steps of the game repo's
   `AGENTS.md`). This prints `merged` once it is done:
   ```sh
   git -C "$TF_GAME_REPO" merge-base --is-ancestor temp-closeout mainline && echo merged
   ```
2. Delete the game checkout's leftover `assets-src/gen/refs`. The folder stays ignored after the merge (the game
   repo's `.gitignore` keeps it) and nothing reads it any more, so it is left behind. A leftover clone of it in the
   nightly worktree is removed by `nightly-verify.sh`'s `-X` clean. The first command must print nothing (no tracked
   file in it):
   ```sh
   git -C "$TF_GAME_REPO" ls-files assets-src/gen/refs | head -3
   rm -rf "$TF_GAME_REPO/assets-src/gen/refs"
   ```
3. Remove the old nightly worktree, which still holds the old script's clones of the untracked render cache and of
   `gen/refs`. `nightly-verify.sh` re-creates it clean at its next run. Do this and step 4 when no run is going: the
   first command must print nothing.
   ```sh
   ls -d ~/temp/ff-game/verify/.nightly.lock.d 2> /dev/null
   git -C "$TF_GAME_REPO" worktree remove --force .claude/worktrees/nightly
   ```
4. Move the old verify state to `$TF_WIP_DIR/verify`, before installing, so the new nightly starts with its history
   and its last green commit. `-u` never overwrites a file that is newer at the destination (`latest.txt`,
   `last-green`), so the command is safe to repeat:
   ```sh
   mkdir -p "$TF_WIP_DIR/verify"
   rsync -au --exclude .nightly.lock.d ~/temp/ff-game/verify/ "$TF_WIP_DIR/verify/"
   ```
5. Re-copy `jobs.json` and the HW tools (and any other tool) if they changed since this import (2026-12-13).
   `import-sources.sha256` holds the checksum of every source file at the import, by its path under
   `~/temp/ff-game`. Both commands print nothing when nothing changed:
   ```sh
   (cd ~/temp/ff-game && shasum -a 256 -c "$OLDPWD/import-sources.sha256" | grep -v ': OK$')   # the changed sources
   diff ~/temp/ff-game/gdrive-prompts/jobs.json jobs/jobs.json
   ```
   A changed manifest: `cp ~/temp/ff-game/gdrive-prompts/jobs.json jobs/jobs.json` and commit. A changed tool: its
   copy here differs from the source by the path lines only, so look at them, copy the source again, re-apply
   those lines, and commit:
   ```sh
   diff -u ~/temp/ff-game/hw/p2/tools/fixpack.py hw/fixpack.py
   ```
   The sources map as `tools/` to `jobs/`, `packs/` and `msr/`; `hw/p2/tools/` and `hw/v3-art/` to `hw/`;
   `steps/scripts/` to `research/steps/`.
   A new HW tool or notes file made after the import is not in the checksum list: compare the folders with
   `ls ~/temp/ff-game/hw/p2/tools ~/temp/ff-game/hw/v3-art`.
6. Install the agent of this repo. It replaces the old launchd agent (same label at the time; pass RN renamed the
   label on 2026-12-24, so an agent installed before that is unloaded under its old label first). Then check it:
   ```sh
   nightly/nightly-install.sh install
   nightly/nightly-install.sh status
   ```
7. Only after the owner confirms that the nightly is green from the new place and that nothing else is needed from
   the scratch folders, delete them (the old verify state of step 4 with them), except `~/temp/ff-game/hw` and
   `~/temp/ff-game/review`: pass HW is still running and works in those two (the game repo's `docs/TODO.md`, T-4
   step 7 and T-5). The first command is the dry run: it only lists what the second one removes, and must show
   neither `hw` nor `review`. The third removes the two other scratch folders TODO names:
   ```sh
   find ~/temp/ff-game -mindepth 1 -maxdepth 1 ! -name hw ! -name review -print
   find ~/temp/ff-game -mindepth 1 -maxdepth 1 ! -name hw ! -name review -exec rm -rf {} +
   rm -rf ~/temp/heroes ~/temp/ffgame-assets
   ```
   When pass HW ends, `hw/` and `review/` (and `/tmp/hw-p2`) move under `$TF_WIP_DIR` (TODO T-5: `hw/`,
   `review/hw/`). Only then is `~/temp/ff-game` removed entirely (`rm -rf ~/temp/ff-game`).

`nightly-verify.sh` stops with a notification when `mainline`'s `scripts/verify.sh` does not read `TF_WIP_DIR`, so
an `install` before the merge does no harm and runs no checks.

## Deprecated

`deprecated/` holds the scripts of finished passes and of the Bedrock era, copied as they were. They are not
maintained, and the paths inside point at worktrees and scratch folders that no longer exist. They are kept for
reference only. See `deprecated/README.md`.
