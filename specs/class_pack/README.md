# New character class pack (ChatGPT)

Attach, in this order:
1. `class_reference_x4_labelled.png` — monk (base, row 1) and master (enhanced, row 2) in all 7 battle poses, labelled.
2. `class_reference_native_560x160.png` — the same at native size (the exact grid to reproduce: 7 x 2 cells of 80 x 80).

Paste `prompt.txt`, filling in the two class names and looks. Save the result as `$TF_WIP_DIR/renders/class_pack/<base>_<enhanced>_class_sheet.png`.

`grid_guide_x4.png` (cell borders in magenta, the feet line on row 76 in cyan) is for checking the result, not for ChatGPT (it copies guide lines).

The game builds the in-between frames (idle breath, wind-ups, cast build-up, kneel transitions) itself from these 7 key poses. A new class also needs a field (overworld) walk sheet: use the NPC pack format (`poses_reference.png` of an NPC pack, 3 x 3 cells of 48 x 96) — ask for a class field pack if needed.
