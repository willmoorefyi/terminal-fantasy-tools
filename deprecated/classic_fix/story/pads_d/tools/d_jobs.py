"""cfb-story (classic playtest fix, CS-L344): the Sea Shrine B5's exit pad, shown once the water crystal is lit."""
from __future__ import annotations
from pathlib import Path
HOME = Path.home()
REPO = HOME / "personal/ff-game/.claude/worktrees/cfb-story"
UA = REPO / "assets-src/gen/user_art"
SSH = ("weathered sea-green temple stone with barnacles, cream and coral-pink shell mosaics, deep teal sea water, kelp "
       "greens, a little tarnished bronze and drowned gold")
PROP_JOBS = [
    {"job": "cld-shrine-pad", "site": "sea-shrine",
     "title": "the Sea Shrine (a sunken temple of the sea folk in a drowned cave under the bay: sea-green stone, shell "
              "mosaics and coral, flooded halls, the throne of a drowned king)",
     "palette": SSH, "refs": ["tex_shrine", "ssh"],
     "pieces": [
         ("exit_pad", 1, 1, "floor", "", "", "A round teleport pad set flush into the temple's shell-mosaic floor, "
          "seen from directly above: a ring of sea-green stone edged with small cream shells and tarnished bronze, "
          "a scallop-shell emblem at its centre, and a circle of wave glyphs glowing bright sea-blue and white as if "
          "lit from beneath. Flat on the floor, round, about as wide as its cell; magenta all round it."),
     ]},
]
NOTES = {"cld-shrine-pad": "The pad is the sea folk's work, a magic circle flat on the floor, glowing sea-blue: it "
         "appears once the water crystal is lit and carries the party back up to the surface."}
REFS = {
    "tex_shrine": (UA / "clshrinetex/cl-tex-sea-shrine.png", (0, 0, 1536, 700)),
    "ssh": (REPO / "assets-src/gen/approved/town/ssh_props.png", None),
}
TEX: list = []
