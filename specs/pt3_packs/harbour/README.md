# PT3 harbour art pack (plan PT3 R7)

The ChatGPT render pack for the **pt3-world** harbours (`docs/PLAYTEST_PT3_PLAN.md`: "Harbours" and R4, R7). No AI call
was made to build this pack, and the repo was not changed.

## What it is for

R4 gives each of the 6 docks a harbour stamp (`worldgen/harbour.py`). Each harbour has a small bay carved into the coast
(3-5 cells wide, 4-6 deep), a cobble quay round the bay's head, a 1-wide plank pier of 2-3 cells, `dock_post` decos,
a lantern post, and a moored `fishing_boat` where 3x2 cells fit. The 6 docks:

| Dock | Cell (compiled world) | Basin | Today |
|------|-----------------------|-------|-------|
| `a1_pravoka` | (205, 146) | aldi | 2-cell plank quay, 2 posts |
| `elf_port` | (132, 205) | aldi | 1 post |
| `ert_dwarf` | (99, 115) | aldi | 1 post |
| `ert_melmond` | (75, 163) | ocean | nothing |
| `fir_crescent` | (220, 212) | ocean | nothing |
| `fir_ice` | (209, 110) | ocean | nothing (Frost Shore) |

R4 ships with **existing art only**: `ar_cobble`, the planks, `dock_post`, `fishing_boat` and `lighthouse` (user ruling:
art now, packs later). This pack asks for the pieces those stamps lack: quay edge stones with straight, outer and inner
corners, pier start, middle and end, bollards, crates, barrels, nets, a harbour lamp, a small crane, and optionally a
warehouse. With them, a later pass can dress the harbours properly.

## Files

- `reference.png`: the existing harbour-related art, each piece labelled with its name, native px size and cell size,
  shown at native size and x2 (x4 for `dock_post`), with cell lines every 48 native px:
  1. landmarks: `dock_post` (1x1), `fishing_boat` (3x2), `brig` (4x3), `lighthouse` (2x3), shown on the #FF00FF key;
  2. ground: `ar_cobble`, `cobble`, `bridge_h` (planks), `ar_wood_floor`, `shallows`, `ar_ocean`, `water_calm_shallow`,
     `beach` (2x2-cell crops);
  3. town props for style: `crate`, `barrel`, `ar_barrels`, `lamp_top`/`lamp_bottom`, `onr_lantern`, `onr_netrack`,
     `fence_post`, `signpost`;
  4. two crops of the compiled world: Pravoka's quay (cells 200-210 x 141-150) and `elf_port` (127-137 x 200-209).
  The cells come from the approved sheets through `assets-src/tools/kit.py` (`load_kits(["overworld", "town"])`) and the
  crops from `build_map.py --preview overworld ...`, both read-only (the script stays outside the repo, at
  `/tmp/pt3w/pack/make_sheet.py`).
- `prompt.txt`: the ChatGPT image prompt. Attach `reference.png` to it.

## Delivery format expected back

Put the render(s) in `$TF_WIP_DIR/packs/pt3_packs/harbour/renders/`, keeping the file ChatGPT gives (PNG), e.g.
`harbour_v1.png`, unedited. Any notes on picks go in `renders/notes.md`.

- **Grid**: 48 x 48 native px per cell. An exact x2 upscale (96 px per cell, nearest) is accepted and scaled down at
  import. Any other scale needs a resize, which the import refuses unless it is near-exact (the downscale route used
  for the automaton / android hero sheets).
- **Background**: flat #FF00FF. Only exact magenta is keyed (`pixelize.foreground(exact_key=True)`, as for the
  user-rendered monster and hero sheets). The art has no magenta.
- **Alpha**: binary. There must be no soft fringe, because the key is exact.
- **Palette**: at most 16 colours per piece. At import they are mapped onto the house 15-bit palette: each channel
  is 5 bits, expanded as `c8 = c5 << 3 | c5 >> 2` (`assets-src/snes_palette.py`). The light comes from the top left.
- **Layout**: the rows and order of `prompt.txt`, with at least one empty cell between pieces, so the cutter can find
  each piece as an 8-connected group of cells.
- **Tiling**: the quay edges and the middle pier segment must tile with their neighbours, and each quay tile's water
  part must meet `shallows`.

## How it would be imported later (no import exists yet)

The import would work like the other user-rendered sheets (`gen/monster_user.py`, `gen/hero_user.py`,
`gen/npc_field_cut.py`):

1. A recipe file (e.g. `assets-src/gen/harbour_user.yaml`) records the render's file, its sha256, the date and tool, and
   for each piece its name, cell rectangle and any per-piece palette reserve.
2. A new `assets-src/gen/harbour_user.py cut | approve | check` would copy the render to
   `assets-src/gen/user_art/harbour/`. It would key the exact magenta, check binary alpha and the 48 px grid, map the
   colours one-to-one onto the house palette (no pixel moved), and write
   `assets-src/gen/approved/overworld/harbour_pt3.{png,json}`. The cells would be named like the landmark sheets, e.g.
   `quay_edge_s`, `quay_outer_se`, `pier_mid_v`, `bollard_iron`, `harbour_lamp_icon_0_0`. The json would say
   `backend: user`, and `check` would re-import byte for byte.
3. `kit.py` would add the sheet next to `LANDMARK_SHEETS` / `AR_SHEET`, so every kit loads it. The quay tiles would go
   in as `art_ground` patch textures or 1x1 decos (`collide: alpha`).
4. `worldgen/harbour.py` would place the new names instead of the existing stand-ins (`ar_cobble`, the planks,
   `dock_post`). Then the world is recompiled, and the R4 gates and tests run again (`docks`, `dock_towns`,
   `harbours.test.ts`, the exemption cap).

Pieces the user does not pick stay unused. The existing stand-ins remain the fallback while the sheet is missing.
