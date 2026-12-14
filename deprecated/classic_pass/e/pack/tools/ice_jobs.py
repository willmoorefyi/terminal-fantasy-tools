"""Classic pass tranche E (branch classic-e): the prop sheets of the Sky Castle (`sky_tech`) and of the two Temples of
Fiends (`fiend_ruin`, the present ruin; `fiend_past`, the temple whole, 2000 years before). Read by gen_jobs.py (it
imports this module under the old name).

A piece: (name, w_cells, h_cells, kind, state, flag, description); kinds floor / wall / standing / lying; an "on" piece
follows its "off" piece. Tranches hold at most 10 pieces.
"""
from __future__ import annotations

from pathlib import Path

HOME = Path.home()
REPO = HOME / "personal/ff-game/.claude/worktrees/classic-e"
UA = REPO / "assets-src/gen/user_art"

SKY_PAL = ("cool steel grey and slate blue metal plates with rivets, pale cream marble with grey veins, glowing cyan "
           "and teal light in thin lines and lenses, a little dull brass; light from the top left")
FIEND_PAL = ("violet-grey and purple dressed stone with thin gold inlay lines, deep red and gold mosaic, warm "
             "orange fire light; for the ruined pieces the same stone darker, cracked and grey with green moss")

PROP_JOBS = [
    {"job": "cl-e-sky-props", "title": "the Sky Castle (a floating castle of ancient technology high above the "
     "clouds: riveted steel plate walls with cyan light seams, pale marble walks, engine halls of furnaces and "
     "pistons, an archive of star charts, its stewards brass robots)",
     "site": "sky-castle", "palette": SKY_PAL,
     "refs": ["tex_sky", "cs7_vault_props"],
     "pieces": [
         ("warp_pad", 1, 1, "floor", "", "", "A round teleport pad set into a steel floor, seen from directly above: "
          "a ring of riveted steel round a disc of glowing cyan glass with a pale six-pointed rune of light in its "
          "middle and four small cyan lenses on the ring. Round, filling most of the box, magenta round it."),
         ("stair_down", 2, 2, "floor", "", "", "A stairway going DOWN into a steel floor, seen from directly above: "
          "a dark rectangular opening edged with a riveted steel kerb and cyan light strips, steel steps going down "
          "toward the TOP of the image (northward, away from the viewer), darker as they go. Magenta round it."),
         ("stair_up", 2, 2, "wall", "", "", "A stairway climbing UP into a steel-plate wall, seen from the front: "
          "pale marble steps rising away from the viewer into a dark doorway framed in riveted steel with a cyan "
          "light strip over it; the bottom step meets the floor. It fills its box edge to edge at the top and sides "
          "(laid over the wall face)."),
         ("piston", 1, 2, "standing", "", "", "A tall engine piston of dark steel and brass standing on the floor: a "
          "thick cylinder on a riveted base, a polished rod rising out of its top into a brass crosshead, a small "
          "cyan gauge lens on its side."),
         ("furnace", 2, 2, "standing", "", "", "An engine furnace of riveted dark steel standing on the floor: a "
          "squat box with a round iron door glowing orange-red through its grille, a brass pipe rising from its "
          "top and bending away, a heap of black coal at its foot."),
         ("chart_table", 2, 1, "lying", "", "", "A long low table of pale marble seen from above, a star chart "
          "spread on it: dots of stars joined by fine brass wire lines, a brass compass and two scroll weights on "
          "the paper."),
         ("archive_shelf", 1, 2, "standing", "", "", "A tall archive cabinet of steel and pale marble standing on the "
          "floor: shelves of rolled star charts and thin metal tablets, a small cyan lens glowing at its top."),
         ("crystal_dim", 2, 2, "standing", "off", "WIND_CRYSTAL_LIT", "The wind crystal's altar: a low stepped altar "
          "of pale marble and steel two cells wide, and on it a tall pointed crystal, dull grey-green and cloudy, "
          "unlit, standing still on its point."),
         ("crystal_lit", 2, 2, "standing", "on", "WIND_CRYSTAL_LIT", "The very same altar and crystal, now lit: the "
          "crystal clear bright green-white and glowing, small curls of pale wind round it."),
         ("mooring_post", 1, 1, "standing", "", "", "An empty sky-ship mooring post at the edge of a berth: a short "
          "steel bollard with a brass ring and a frayed rope end hanging from it."),
     ]},
    {"job": "cl-e-fiend-props", "title": "the Temple of Fiends (an old evil temple of violet-grey stone with gold "
     "inlay and red-and-gold eye mosaics; the same temple appears in two states: a mossy, cracked ruin in the "
     "present, and whole and unworn two thousand years in the past)",
     "site": "fiend-temple", "palette": FIEND_PAL,
     "refs": ["tex_fiend_past", "tex_fiend_ruin"],
     "pieces": [
         ("stair_down", 2, 2, "floor", "", "", "A stairway going DOWN into a floor of violet-grey flagstones with gold "
          "inlay, seen from directly above: a dark rectangular opening with a carved stone kerb, stone steps going "
          "down toward the TOP of the image (northward, away from the viewer), darker as they go. Magenta round it."),
         ("stair_up", 2, 2, "wall", "", "", "A stairway climbing UP into a violet-grey carved temple wall, seen from "
          "the front: stone steps rising away from the viewer into a dark arched doorway with a gold-inlaid frame "
          "and a small carved fiend face at its keystone; the bottom step meets the floor. It fills its box edge to "
          "edge at the top and sides (laid over the wall face)."),
         ("time_ring", 1, 1, "floor", "", "", "A ring worn into the temple floor, seen from above: a circle of "
          "pale-gold inlaid stone with tiny engraved hour marks round it, a faint blue-white glow rising inside "
          "the ring. Round, magenta round it."),
         ("ward_closed", 1, 1, "standing", "off", "PST_WARD_HUB", "A ward of pale light filling a doorway, seen from "
          "the front: a tall flat curtain of shimmering pale blue-white light with faint glyphs floating in it, "
          "standing on a low gold-inlaid threshold stone that fills the bottom of the box."),
         ("ward_open", 1, 1, "standing", "on", "PST_WARD_HUB", "The very same threshold stone with the ward gone: "
          "only the low gold-inlaid threshold, no light, no glyphs."),
         ("carved_eye", 1, 1, "wall", "", "", "A great eye carved deep into a violet-grey temple wall, seen from the "
          "front: an almond-shaped eye with carved lids and lashes, its pupil a polished round black stone, a thin "
          "gold line round the carving; ONLY the carving, magenta round it (laid over the game's own wall face)."),
         ("painted_shadow", 2, 1, "wall", "", "", "A shadow painted on a wall, seen from the front: a dark violet-black "
          "crowned shape with many thin reaching arms, wet paint running down in four thin streaks; ONLY the paint, "
          "magenta round it (laid over the game's own wall face)."),
         ("fiend_plinth", 1, 2, "standing", "", "", "An empty stone plinth of violet-grey stone with gold inlay and "
          "a carved fiend's face on its front: a tall square pedestal whose top is bare, the marks of a statue's "
          "feet worn into it."),
         ("broken_statue", 1, 2, "standing", "", "", "A ruined fiend statue of cracked grey stone with green moss: "
          "a squat horned demon on a block, its head and one wing broken off, chips of stone at its foot."),
         ("fallen_column", 2, 1, "lying", "", "", "A fallen temple column of cracked grey stone with green moss "
          "lying on its side along the floor, broken into three drums, its fluted capital at one end."),
     ]},
    {"job": "cl-e-fiend-props-fix1", "title": "the Temple of Fiends (an old evil temple of violet-grey stone with "
     "gold inlay; this is a redraw of ONE piece of an earlier sheet whose thin lines were too fine to read)",
     "site": "fiend-temple", "palette": FIEND_PAL,
     "refs": ["tex_fiend_past", "tex_fiend_ruin"],
     "pieces": [
         ("painted_shadow", 2, 1, "wall", "", "", "A shadow painted on a stone wall, seen from the front: one BOLD, "
          "SOLID silhouette of a crowned figure with six long reaching arms spread out to both sides, every arm and "
          "the crown at least 6 pixels thick in the guide (2 game pixels), filled solid near-black violet (#2A1830) "
          "with a 1-px lighter violet rim, and four thick drips of wet paint running down from its body. No thin "
          "hair lines, no scattered dots or specks. ONLY the paint, magenta round it (laid over the game's own wall "
          "face)."),
     ]},
]

NOTES = {
    "cl-e-fiend-props-fix1": "The first render's shadow was drawn in hairlines and specks that vanish at the game's "
    "size: draw it as one bold, solid, readable shape.",
    "cl-e-sky-props": "The wind crystal OFF / ON pair is one drawing that changes only as described (the crystal dull "
    "and cloudy, then glowing). The two stairs are cut from the castle's steel and marble.",
    "cl-e-fiend-props": "The ward OFF / ON pair is one drawing that changes only as described (the curtain of light "
    "gone). The stairs, ring, ward, eye, shadow and plinth belong to the temple whole (crisp stone, bright gold "
    "inlay); the broken statue and the fallen column to its ruin (cracked, mossy, greyer).",
}


def _f(path: Path, glob: str) -> Path:
    return next(iter(sorted(path.glob(glob))))


REFS = {
    "tex_sky": (UA / "clskytex/cl-tex-sky-tech-fix1.png", None),
    "tex_fiend_past": (UA / "clfiendtex/cl-tex-fiend-past.png", None),
    "tex_fiend_ruin": (UA / "clfiendtex/cl-tex-fiend-ruin.png", None),
    "cs7_vault_props": (_f(UA / "cs7", "cs7-vault-props-*.png"), None),
}

TEX: list = []
