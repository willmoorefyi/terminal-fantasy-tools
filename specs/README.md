# specs

How art is requested: the framework, the pack READMEs and the prompt templates. Copied from the scratch folder on
2026-12-13; the paths inside were changed to `$TF_WIP_DIR/...`, nothing else.

| Path | What |
|------|------|
| `atb_art_framework.md` | The ATB battle art framework (rev 2): every state a battler can be in and the frames each state needs |
| `class_pack/` | Battle class sheets: `README.md`, the generic `prompt.txt`, one filled prompt per class pair, `batch_02/` |
| `class_field_packs/_template/` | Field walk-sheet packs: how to add a class, the prompt template (the builder is the game repo's `assets-src/gen/class_field_pack.py`) |
| `msr/retired_rows.md` | Pass MSR: the retired-art table rows `msr/msr_approve.sh` collected (new rows go to `$TF_WIP_DIR/review/msr/retired_rows.md`) |
| `ow_packs/`, `prop_packs/`, `npc_packs/`, `dungeon_packs/`, `setpiece_packs/` | The README of each pack family built by `packs/build_*_packs.py` (`ow_packs/PLAN.md`: the import plan) |
| `airship_pack/`, `pt3_packs/`, `piranha_pack/` | Hand-made packs: README and prompt (their one-off builders ran from `/tmp` and were not kept) |
| `town_houses/<town>/spec*.json` | The house specs `packs/build_house_jobs.py` and `packs/import_town_houses.py` read; `anchor` and `format_ref` start with `$TF_WIP_DIR` (expanded by `tfconfig.expand`) |
