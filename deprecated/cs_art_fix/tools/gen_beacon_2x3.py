"""Scratch: the cs-art-beacon-2x3 pack (the beacon tower at the lighthouse's 2x3 footprint). Not part of the repo."""
from __future__ import annotations
import sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path.home() / "temp/ff-game/cs_art_fix/tools"))
import gen_packs as G  # noqa: E402

WT = Path.home() / "personal/ff-game/.claude/worktrees/beacon-2x3"
job = sys.argv[1] if len(sys.argv) > 1 else "cs-art-beacon-2x3"
c = 192
boxes = [{"n": 1, "piece": "beacon_tower", "cells": [2, 3], "box": [192, 208, 2 * c, 3 * c], "door": [[0, 2]],
          "label": "1 beacon tower, unlit (OFF)\n2 x 3 cells; door = yellow frame"},
         {"n": 2, "piece": "beacon_tower_lit", "cells": [2, 3], "box": [960, 208, 2 * c, 3 * c], "door": [[0, 2]],
          "pair_of": 1, "label": "2 beacon tower, lit (ON)\nthe same tower, only the fire added"}]
lm = Image.open(WT / "assets-src/gen/approved/overworld/landmarks_lm4.png").convert("RGBA").crop((432, 288, 528, 432))
lmb = Image.new("RGB", lm.size, (255, 0, 255)); lmb.paste(lm, (0, 0), lm)
old = Image.open(WT / "assets-src/gen/approved/town/cs2_sites.png").convert("RGBA").crop((240, 0, 288, 96))
oldb = Image.new("RGB", old.size, (255, 0, 255)); oldb.paste(old, (0, 0), old)
world = Image.open(Path.home() / "temp/ff-game/cs_art_fix/beacon_2x3/before_world_preview.png").convert("RGB")
cur = G.board([(oldb, "the beacon tower now: 1 x 2 cells,\nfar too small (redraw it bigger,\ndo not copy)"),
               (lmb, "Pravoka's lighthouse: 2 x 3 cells,\nthe SAME footprint the new\ntower must fill")],
              "2: the tower now, and the lighthouse whose size it must match")
wld = G.board([(world, "the world map round Pravoka: the town (top middle), its pier, the lighthouse (right),\n"
                       "the small beacon tower today (bottom left, beside the sign and the boulder);\n"
                       "the new tower replaces it on the grass between the rock scarp and the forest")],
              "3: where it stands")
G.sprite_job(
    job, "the beacon tower redrawn at 2 x 3 cells (OFF / ON), the lighthouse's footprint", c, boxes,
    "A world-map landmark icon for an FF1 homage RPG: Pravoka's old beacon tower, a signal tower on the shore near "
    "the port town. It is drawn too small today; draw it again at 2 x 3 cells, exactly the footprint of the town's "
    "lighthouse, so the two read as landmarks of equal weight across the harbour. One world cell is 48 x 48 game px; "
    "here every cell is shown 4x (192 x 192 px), so draw with every art pixel a clean 4 x 4 block (each box is "
    "96 x 144 game px). The yellow frame marks the cell the player walks into (the door must be in that cell); do "
    "not draw the frame.",
    ["1. beacon_tower (2 x 3 cells: 96 x 144 game px, OFF, unlit): a squat, sturdy square signal tower of dark "
     "tarred grey stone (dark slate greys with a cool blue-grey light side on the left, near-black mortar lines), "
     "plainer and heavier than the red-and-white lighthouse: no stripes, no glass lamp room. It fills the box: "
     "about 70-84 game px wide at its base and the full 144 px tall, the body slightly tapering. A flat roof with "
     "chunky crenellations (merlons) along its top edge, and on the roof a black iron brazier cage (a bowl of "
     "iron bars on short legs, cold and empty, a little dark soot) standing up from the middle of the roof. One "
     "narrow vertical slit window high in the wall. At the foot an arched wooden door with iron bands, drawn in the "
     "bottom-left cell (the yellow frame), placed toward that cell's right edge so it sits near the tower's middle. "
     "A heap of grey shore rocks round the base, as the attached lighthouse and watchtower stand on rocks. Keep the "
     "brazier and the roof's crenellations in the top cell row (the top 48 game px).",
     "2. beacon_tower_lit (ON; the same 2 x 3 cells): EXACTLY the same tower as box 1, pixel for pixel, so the two "
     "frames line up perfectly. Change only the brazier: a big bright orange-yellow fire burning in the iron cage, "
     "flat flame shapes (yellow core, orange, a red tip) rising above the cage, and a warm orange light on the cage "
     "bars and on the roof's merlons beside it. Every change stays inside the top cell row (the top 48 game px); "
     "the walls, window, door and rocks below are identical to box 1."],
    [("2_current.png", cur),
     ("3_style_reference.png", Image.open(Path.home() / "temp/ff-game/cs_art_fix/packs/cs-art-icons/3_style_reference.png")),
     ("4_world.png", wld)],
    tail=["", "Draw box 1 first, then copy it into box 2 and change only the fire. Use the same colours, outline "
          "weight and pixel scale as the attached icons (3_style_reference.png): bold chunky shapes, a heavy dark "
          "outline, very little fine detail."])
print("ok", job)
