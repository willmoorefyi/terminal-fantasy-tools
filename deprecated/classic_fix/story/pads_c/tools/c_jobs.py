"""cfb-story (classic playtest fix, CS-L344): Gurgu B5's exit pad, shown once the fire crystal is lit."""
from __future__ import annotations
from pathlib import Path
HOME = Path.home()
REPO = HOME / "personal/ff-game/.claude/worktrees/cfb-story"
UA = REPO / "assets-src/gen/user_art"
GURGU = ("Gurgu Volcano (a volcano hollowed out long ago by a sun cult that tried to bottle the fire: black basalt, "
         "hexagonal basalt columns, rivers of lava, grey ash falling like snow)")
GPAL = ("near-black and plum-grey basalt, dull red and orange lava glow, grey-white ash, a little old gold and red "
        "paint from the sun cult, dark bronze and iron")
PROP_JOBS = [
    {"job": "cl-c-gurgu-props3", "title": GURGU, "site": "gurgu", "palette": GPAL, "refs": ["tex_volcano", "gurgu"],
     "pieces": [
         ("exit_pad", 1, 1, "floor", "", "", "A round teleport pad set flush into the black basalt floor, seen from "
          "directly above: a ring of dressed black basalt inlaid with old gold, a sun disc carved at its centre, the "
          "sun's rays and a circle of small glyphs glowing bright gold and orange as if lit from beneath by molten "
          "light. Flat on the floor, round, about as wide as its cell; magenta all round it."),
     ]},
]
NOTES = {"cl-c-gurgu-props3": "The pad is the sun cult's work, a magic circle flat on the floor, glowing warm gold: it "
         "appears once the fire crystal is lit and carries the party out of the volcano."}
REFS = {
    "tex_volcano": (UA / "clvolcanotex/cl-tex-volcano.png", None),
    "gurgu": (REPO / "assets-src/gen/approved/town/gurgu_props.png", None),
}
TEX: list = []
