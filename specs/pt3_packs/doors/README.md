# PT3 doors art pack (plan PT3 R1, R7; branch pt3-rooms)

The ChatGPT render pack for per-dungeon room doors (`docs/PLAYTEST_PT3_PLAN.md` R1, R7; user ruling 2026-11-30: existing
art now, a pack for later). No AI call was made and the repo was not changed. It was built with Pillow only, by
`/tmp/pt3r/pack/make_doors_pack.py`, which reads the repo's compiled maps read-only; `manifest.json` records the
source and output sha256s.

## Today's interim (what this pack replaces)
`assets-src/tools/rooms_bake.py` cuts three one-cell door frames from the approved AR dungeon props at half size:
`door_plain` (the bar gate: an unlocked door), `door_iron` (the iron door: a Mystic Key door, a gate on the cell) and
`door_open` (the portcullis' raised arch, shown while someone stands in the door). Every dungeon uses the same grey
stone frame, and side doors (in an east / west wall: the Dwarf strongroom, D-PT3R-25) use the front-facing art.

## Files
- `reference.png` (590x958) / `reference_x2.png`: one row per dungeon family (castle, temple, past, cave, earth, ice,
  sea, sky, dwarf). Left: a 3x2-cell crop of that map's wall round a real door with today's door pasted in. Right:
  the five target cells with today's interim on magenta; the cyan box on the two `side_*` cells is a guide for a door
  seen edge-on in a side wall.
- `render_canvas.png` (240x432) / `render_canvas_x4.png`: the exact canvas (5 columns x 9 rows of 48 px cells),
  interim art in place, side cells empty.
- `prompt.txt`: the ChatGPT prompt; attach `reference_x2.png` (and optionally `render_canvas_x4.png`).

## The grid
| Column | Part (proposed) | Use |
|---|---|---|
| 0 `closed` | `door_<family>` | an unlocked door, shut |
| 1 `open` | `door_<family>_open` | any door while someone stands in it |
| 2 `locked` | `door_<family>_iron` | a Mystic Key door (keyhole / bands, visibly locked) |
| 3 `side_closed` | `door_<family>_side` | a door in an east or west wall, shut |
| 4 `side_open` | `door_<family>_side_open` | the same, open |

Rows top to bottom: castle, temple, past, cave, earth, ice, sea, sky, dwarf. Canvas 240x432 native (exact x4 accepted).

## Import (later)
Cut the cells into `assets-src/gen/approved/dungeon/doors_pt3.{png,json}` (backend `user`, 15-bit palette, binary
alpha, exact-magenta key), then let `rooms_bake.DOOR_PROPS` prefer `door_<kit family>*` over the AR props and give
`RoomDef.doors[i].doorArt` a side variant for doors on a rect's east / west border. No runtime change is needed: the
field already swaps closed / open frames by `doorArt`.
