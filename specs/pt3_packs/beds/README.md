# PT3 beds art pack (plan PT3 R6, R7)

This is the ChatGPT render pack for the **pt3-beds** beds (`docs/PLAYTEST_PT3_PLAN.md`: "5 + 6", R6, R7). No AI call
was made to build this pack, and the repo was not changed. It was built with numpy and Pillow only, by
`/tmp/pt3b/pack/make_pack.py`, which reads the repo read-only. `manifest.json` records the sha256 of every source and
output.

## What it is for

The approved Gemini bed (`approved/interior/furniture.png`: `bed_top` / `bed_bottom`) is 32x58 px. Beside the 2-cell
people it reads as about 1.2 cells. R6 replaces it with an offline interim, `approved/interior/bed_long.{png,json}`
(`gen/bed_long.py`). The interim has two parts:

- `bed_long`: the approved bed with its blanket rows repeated, giving 32x88 px in a 48x96 footprint.
- `bed_long_prince`: the same bed with the prince's approved down-stand head pasted on the pillow.

The interim prince's head comes from his standing frame, with the eyes redrawn as closed lash curves (PT3-B3). This pack asks for proper art to
replace both parts later, plus two new pieces, a double bed and a sick bed. The user ruling is "art now, packs later",
so nothing waits on this pack.

## Files

- `reference.png` (548x206) and `reference_x4.png` (nearest x4): the reference sheet, at native px and 48 px per cell.
  - Each item sits in a grey 1 px frame drawn **outside** its cells. The cells inside the frame have a magenta
    background. The labels are above the frames.
  - Yellow ticks on the frame mark the 48 px cell splits.
  - The sheet shows four items:
    1. the single bed, with the interim `bed_long`;
    2. the double bed, a cyan dashed guide only (frame, headboard, two pillows, sheet turnover, footboard);
    3. the sick bed, a guide only (frame, pillow, cloth, rumpled edge, basin at the foot corner);
    4. the prince asleep, with the interim `bed_long_prince`.
  - On the right, for scale only, are the warrior's down-stand frame and the prince's down-stand frame. Each is 48x96,
    two cells tall. The prince's frame shows his design.
- `render_canvas_240x96.png` and `render_canvas_x4.png`: the exact canvas the render must fill, with the same art and
  guides in place and no lines.
- `prompt.txt`: the ChatGPT prompt. Attach `reference.png` (or `_x4`) to it.
- `manifest.json`: the source and output hashes, and the cell rectangles.

## The grid and the rules

| Item | Part name (proposed) | Cells | Native px | Canvas x |
|------|----------------------|-------|-----------|----------|
| 1 single bed | `bed_single_top` / `_bottom` | 1x2 | 48x96 | 0-47 |
| 2 double bed | `bed_double_<r>_<c>` | 2x2 | 96x96 | 48-143 |
| 3 sick bed | `bed_sick_top` / `_bottom` | 1x2 | 48x96 | 144-191 |
| 4 prince asleep | `bed_prince_top` / `_bottom` | 1x2 | 48x96 | 192-239 |

- **Canvas**: 240x96 at native size. An exact x4 (960x384) or x2 upscale with nearest-neighbour is accepted and
  scaled down. Any other size is refused unless it is a near-exact multiple (the downscale route used for the
  automaton / android hero sheets).
- **Orientation**: the head is at the top (north) and the foot rests on the footprint's bottom row (row 95), like the
  interim. Each bed blocks its whole footprint (`Room.long_bed`). The top-down 3/4 view matches the furniture sheet.
- **Spacing**: each footprint keeps at least 2 px of magenta on its left, right and top, so the pieces never touch.
  The cutter can therefore use the fixed grid and still check that each piece is one connected component inside its
  footprint. The sick bed's basin may be a second piece inside the same footprint.
- **Background and alpha**: flat #FF00FF, keyed only where it is exact magenta (`pixelize.foreground(exact_key=True)`).
  Alpha is binary, with no fringe.
- **Palette**: at most 16 colours per bed. Colours are 15-bit, with each channel expanded as
  `c8 = c5 << 3 | c5 >> 2` (`assets-src/snes_palette.py`). The light comes from the top left and the outline is dark.

## Where the render goes back

Put ChatGPT's PNG, unedited, in `$TF_WIP_DIR/packs/pt3_packs/beds/returned/`, for example `beds_v1.png`. Any notes on
picks go in `returned/notes.md`.

## How it would be imported later (no import exists yet)

The import would follow the other user-sheet importers (`gen/hero_user.py`, `gen/monster_user.py`,
`gen/field_user.py`):

1. Copy the render to `assets-src/gen/user_art/interior_beds/beds_<date>.png`.
2. Add a recipe row to a new `gen/furniture_user.yaml` with the file, its sha256, the tool ("ChatGPT (interactive)"),
   the date, the pack ref (the sha256 of this `reference.png`), and per piece its name and cell rect.
3. A `gen/furniture_user.py cut | approve | check` would:
   - verify the sha256;
   - scale an exact multiple down to native;
   - key exact magenta only and check for binary alpha;
   - check that each piece stays inside its footprint with the 2 px margins, and that it is one 8-connected piece
     (plus the basin);
   - map its at most 16 colours one-to-one onto the house palette (15-bit, darkest `PX.OUTLINE`, as `hero_user`'s
     import does). **No pixel moves.**
4. It would then write `approved/interior/beds_user.{png,json}` (`backend: user`). `check` re-imports the sheet byte
   for byte.
5. `bed_long` / `bed_long_prince` stay in place as the fallback.
6. A later pass would switch over to the new art:
   - `Room.long_bed` would place `bed_single_*`;
   - the prince patch pair (`flag: PRINCE_AWAKE`) would use `bed_prince_*`;
   - the double and sick beds would get their own `Room` helpers where the rooms want them (inns, the Elfheim
     chamber nurse, Melmond's sick houses);
   - `tests/data/longBeds.test.ts` would be widened, and the maps recompiled.
