"""Scratch: the cs-art-grotto-raft pack (the grotto's mooring chain OFF / ON and the keepers' raft). Not in the repo."""
from __future__ import annotations
import sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path.home() / "temp/ff-game/cs_art_fix/tools"))
import gen_packs as G  # noqa: E402

WT = Path.home() / "personal/ff-game/.claude/worktrees/beacon-2x3"
job = sys.argv[1] if len(sys.argv) > 1 else "cs-art-grotto-raft"
c = 192
boxes = [{"n": 1, "piece": "grotto_chain", "cells": [1, 1], "box": [192, 352, c, c],
          "label": "1 mooring windlass, chain slack (OFF)\n1x1 floor prop"},
         {"n": 2, "piece": "grotto_chain_taut", "cells": [1, 1], "box": [576, 352, c, c], "pair_of": 1,
          "label": "2 the same, chain taut (ON)"},
         {"n": 3, "piece": "grotto_raft", "cells": [2, 2], "box": [960, 256, 2 * c, 2 * c],
          "label": "3 keepers' raft, 2x2\n(seen from above)"}]
grotto = Image.open("/tmp/beacon/grotto_clean.png").convert("RGB")
place = G.board([(grotto, "the grotto under the tower: the rock ledge (top), the black water, the islet with the "
                          "smugglers' cave mouth.\nThe windlass (1, 2) stands on the islet's north edge; the raft (3) "
                          "lies drawn up on the islet beside it,\nand once hauled it floats across the narrow water "
                          "between islet and ledge (a 2 x 2 gap) as a crossing")],
                "2: where the pieces stand (the sea-cave set)")
sheet = Image.open(WT / "assets-src/gen/approved/town/cs2_textures.png").convert("RGB")
sty = Image.open(Path.home() / "temp/ff-game/cs_art_fix/packs/cs-art-icons/3_style_reference.png").convert("RGB")
G.sprite_job(
    job, "the grotto's mooring windlass (chain slack / taut) and the keepers' raft", c, boxes,
    "Three small props for an FF1 homage RPG, in a dark sea cave under an old signal tower (cool slate and brown "
    "rock, deep teal-green water, weathered wood and black iron, lit by torches). Each box is shown 4x: one game "
    "cell (48 x 48 game px) is 192 x 192 px in the guide, so draw with every art pixel a clean 4 x 4 block, never "
    "finer detail.",
    ["1. grotto_chain (1 x 1 cell, OFF): the keepers' old mooring windlass on a rock bank, seen from above at 3/4: "
     "a short squat iron post or small wooden drum winch on a stone footing, with a crank handle on its side, and a "
     "heavy black iron chain lying SLACK: a loose loop of chain coiled on the rock at its foot, trailing off the "
     "right edge of the cell (to the beached raft beside it). Dark weathered wood, black iron with a cool grey highlight, a little rust. Fill "
     "about 75 % of the cell, sitting on the bottom of the cell.",
     "2. grotto_chain_taut (1 x 1 cell, ON): EXACTLY the same windlass as box 1, pixel for pixel, so the two frames "
     "line up perfectly. Change only the chain: now wound up on the drum (a thick band of chain round it) and one "
     "TAUT straight run of chain leaving the drum and running off the cell's top-left edge, pulled tight; the loose "
     "coil on the rock is gone (show the bare rock there, the same rock colours as box 1). Everything else (post, "
     "drum, crank, footing) identical to box 1.",
     "3. grotto_raft (2 x 2 cells: 96 x 96 game px): a sturdy square keepers' raft of six or seven thick weathered "
     "logs lying side by side, the logs running top to bottom (north to south), lashed by two dark rope bindings "
     "across them, and a big iron ring with a short length of chain fixed at its top edge. Seen straight from "
     "above at 3/4. The raft fills the box almost edge to edge (about 92 x 92 game px), its outer edge a ragged "
     "line of log ends; no water, no rock and no shadow drawn round it (it is laid both on rock and on water in the "
     "game). Weathered grey-brown wood with a light top-left side, dark gaps between the logs (dark brown, never "
     "magenta)."],
    [("2_place.png", place), ("3_style_reference.png", sty)],
    tail=["", "Draw box 1 first, then copy it into box 2 and change only the chain. Use the same colours, outline "
          "weight and pixel scale as the attached style reference: bold chunky shapes, a heavy dark outline, very "
          "little fine detail; the colours of the sea cave in 2_place.png."])
print("ok", job)
