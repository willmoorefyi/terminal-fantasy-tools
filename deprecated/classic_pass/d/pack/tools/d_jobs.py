"""Classic pass tranche D (branch classic-d, 2026-12-11): the prop packs of the Waterfall Cave (wfc), the Sea Shrine
(ssh) and the Mirage Tower (mrg). Read by gen_jobs.py.

A piece: (name, w_cells, h_cells, kind, state, flag, description); kinds floor / wall / standing / lying; an "on"
piece follows its "off" piece. Each job holds at most 10 pieces.
"""
from __future__ import annotations

from pathlib import Path

HOME = Path.home()
REPO = HOME / "personal/ff-game/.claude/worktrees/classic-d"
UA = REPO / "assets-src/gen/user_art"

WFC = ("wet blue-grey cave rock, deep teal shadows, bright moss and fern greens, white and pale-blue falling water and "
       "foam, a little old brass and verdigris for the automaton's things")
SSH = ("weathered sea-green temple stone with barnacles, cream and coral-pink shell mosaics, deep teal sea water, kelp "
       "greens, a little tarnished bronze and drowned gold")
MRG = ("bleached sun-gold sandstone, warm browns, turquoise and deep-blue glazed tiles, polished bronze, a little "
       "faded blue cloth; deep brown-black for voids")

STAIR_UP = ("A stairway cut UP into the {wall}, seen from the front: steps climbing away from the viewer into a dark "
            "opening in the wall, the bottom step meeting the floor along the box's bottom edge. It fills its box edge "
            "to edge at the top and sides (laid over the wall face).")
STAIR_DOWN = ("A stairway cut DOWN into the {floor}, seen from directly above: you step onto it from its TOP edge, and "
              "the steps go down toward the BOTTOM of the image into darkness. A low kerb of the same stone on its left, "
              "right and bottom sides; the top edge is open, level with the floor. Magenta round it.")

PROP_JOBS = [
    {"job": "cld-waterfall-props", "site": "waterfall-cave",
     "title": "the Waterfall Cave (a wet sanctum of dark rock and moss hidden behind a great waterfall, where an "
              "ancient brass automaton has kept watch over a humming cube for centuries)",
     "palette": WFC, "refs": ["tex_waterfall", "ice_props", "cs3_earth"],
     "pieces": [
         ("falls", 2, 2, "wall", "", "", "A waterfall pouring down a cave wall, seen from the front: a broad ribbon of "
          "white and pale-blue falling water with long vertical streaks, filling the box from its top edge to its "
          "bottom edge and most of its width, ragged at its sides, a burst of white foam and spray at its foot. ONLY "
          "the water and its spray: NO rock behind it, solid magenta at its sides (it is laid over the game's own wall "
          "face, which must show round it)."),
         ("falls_thin", 1, 2, "wall", "", "", "A thin trickle of falling water down a cave wall, seen from the front: "
          "two or three narrow white-blue threads from the top edge to the bottom edge, splashing at the foot. ONLY "
          "the water: solid magenta round and between the threads."),
         ("footbridge", 2, 2, "floor", "", "", "A short footbridge of dark wet wooden planks seen from directly above, "
          "crossing from the LEFT edge to the RIGHT edge of the box: the planks laid top to bottom, side by side, a "
          "rope rail with posts along its top and bottom edges, a little moss. It fills the box from left to right."),
         ("workbench", 2, 1, "lying", "", "", "An old automaton-maker's workbench of dark wood with brass fittings: "
          "brass gears, springs, a lens on an arm, small tools and a coil of copper wire on its top."),
         ("automaton_statue", 1, 2, "standing", "", "", "A worn statue of grey stone on a square plinth: a stocky "
          "automaton figure with a round head and lamp-eyes, holding up a lantern in one hand; the stone smoothed and "
          "streaked green by centuries of spray."),
         ("dripstone", 1, 2, "standing", "", "", "A wet limestone column rising from the cave floor, glistening, "
          "streaked with moss, water beading down it, a small puddle ring at its foot drawn as part of it."),
         ("fern_wall", 1, 2, "wall", "", "", "A clump of bright ferns and hanging moss growing down a wet cave wall, seen "
          "from the front, a thin trickle of water through it. ONLY the plants and water: solid magenta round them."),
         ("gear_heap", 1, 1, "lying", "", "", "A low heap of corroded brass gears, cogs and springs, green with "
          "verdigris."),
         ("clay_jar", 1, 1, "standing", "", "", "A tall clay water jar with a narrow neck, mossy at its foot, a dark "
          "wet stain down one side."),
         ("brass_lamp", 1, 2, "standing", "", "", "An old brass lamp post: a slim brass pole with a round glass lamp "
          "at its top glowing a warm yellow, its base fixed to the rock with bolts."),
     ]},
    {"job": "cld-shrine-props", "site": "sea-shrine",
     "title": "the Sea Shrine (a sunken temple of the sea folk in a drowned cave under the bay: sea-green stone, shell "
              "mosaics and coral, flooded halls, a drowned library and the throne of a drowned king)",
     "palette": SSH, "refs": ["tex_shrine", "cs6_lagoon", "ice_props"],
     "pieces": [
         ("stair_up", 2, 2, "wall", "", "", STAIR_UP.format(wall="sea-green temple wall, a shell frieze over its "
                                                                  "arch")),
         ("stair_down", 2, 2, "floor", "", "", STAIR_DOWN.format(floor="sea-green flagstone floor")),
         ("coral_pillar", 1, 2, "standing", "", "", "A temple column of sea-green stone with a scallop-shell capital, "
          "crusted with pink coral and barnacles at its foot."),
         ("broken_pillar", 1, 2, "standing", "", "", "The same sea-green temple column snapped off halfway up, its "
          "broken top jagged, coral and kelp on the stump."),
         ("drowned_shelf", 1, 2, "standing", "", "", "A tall bookshelf of swollen, sea-stained wood: waterlogged books "
          "leaning on its shelves, a few shells and a strand of kelp, one book fallen open at its foot."),
         ("font", 2, 1, "lying", "", "", "A wide stone font shaped like an open scallop shell on a low carved base, "
          "holding still sea water."),
         ("shell_brazier", 1, 1, "standing", "", "", "A bronze brazier on three legs, its bowl shaped like a scallop "
          "shell, burning with a cold blue-green flame."),
         ("coral_throne", 2, 2, "standing", "", "", "A throne of sea-green stone and pink coral with a tall back "
          "shaped like a fan of shell, kelp draped over its arms, two steps before it."),
         ("mermaid_statue", 1, 2, "standing", "", "", "A statue of a mermaid queen of weathered green stone on a "
          "plinth, holding a trident, her tail curled round the plinth."),
         ("pearl_hoard", 1, 1, "lying", "", "", "A heap of drowned gold coins, pearls and shells."),
     ]},
    {"job": "cld-shrine-pairs", "site": "sea-shrine",
     "title": "the Sea Shrine (a sunken temple of the sea folk in a drowned cave under the bay: sea-green stone, shell "
              "mosaics and coral; the water crystal sleeps in a socket behind the drowned king's throne)",
     "palette": SSH, "refs": ["tex_shrine", "cs6_lagoon", "ice_props"],
     "pieces": [
         ("crystal_dark", 1, 2, "wall", "off", "WATER_CRYSTAL_LIT", "A carved socket in a sea-green temple wall, seen "
          "from the front, shaped like an open shell, holding a large crystal the colour of deep water, dark and "
          "unlit. ONLY the socket and the crystal: solid magenta round them."),
         ("crystal_lit", 1, 2, "wall", "on", "WATER_CRYSTAL_LIT", "The same socket and crystal, now burning a clear "
          "bright sea-blue, light rays round it."),
         ("lectern", 1, 1, "standing", "", "", "A stone reading stand shaped like a shell, an open waterlogged book on "
          "it, its ink running."),
         ("map_table", 2, 1, "lying", "", "", "A drowned chart table of dark wood, a sea-stained map of a city spread "
          "across it, a brass divider and a shell holding it down."),
         ("fallen_column", 2, 1, "lying", "", "", "A sea-green temple column lying toppled on the floor in two pieces, "
          "coral and barnacles grown over it."),
         ("kelp_wall", 1, 2, "wall", "", "", "Long strands of green kelp hanging down from the top edge, seen from the "
          "front. ONLY the kelp: solid magenta round and between the strands."),
         ("sea_globe", 1, 1, "standing", "", "", "A bronze globe of the sea on a stand, green with verdigris, a small "
          "crab on its base."),
         ("barnacle_barrel", 1, 1, "standing", "", "", "An old barrel crusted with barnacles and weed, its staves "
          "sprung."),
         ("copyist_desk", 1, 1, "standing", "", "", "A small sea-stained writing desk with an ink pot, a quill and a "
          "half-copied page of strange letters."),
         ("drowned_bones", 1, 1, "lying", "", "", "A drowned man's bones and skull half buried in shells and pink "
          "coral."),
     ]},
    {"job": "cld-mirage-props", "site": "mirage-tower",
     "title": "the Mirage Tower (a tower of sun-gold sandstone, bronze and turquoise tile raised in one night in the "
              "desert by the sky folk; an open shaft runs up through its middle)",
     "palette": MRG, "refs": ["tex_mirage", "cs6_oasis", "ice_props"],
     "pieces": [
         ("stair_up", 2, 2, "wall", "", "", STAIR_UP.format(wall="sandstone wall, a band of turquoise tile over its "
                                                                  "arch")),
         ("stair_down", 2, 2, "floor", "", "", STAIR_DOWN.format(floor="sandstone floor")),
         ("sky_statue", 1, 2, "standing", "", "", "A sandstone statue on a square plinth of a robed sky-folk figure "
          "looking upward, both arms raised to the sky, a bronze circlet on its head."),
         ("banner", 1, 2, "wall", "", "", "A long banner of faded deep-blue cloth hanging from a bronze rod, a bronze "
          "sun-wheel sewn on it, a fringe at its foot. ONLY the banner: solid magenta round it."),
         ("orrery", 1, 1, "standing", "", "", "A small bronze orrery on a stand: rings and planets of polished bronze "
          "round a turquoise sun."),
         ("fallen_column", 2, 1, "lying", "", "", "A sandstone column lying toppled on the floor in two pieces, sand "
          "drifted against it."),
         ("pillar", 1, 2, "standing", "", "", "A sandstone column banded with bronze rings and a ring of turquoise "
          "tiles, a square capital."),
         ("cracked_span", 1, 1, "floor", "", "", "A cracked, sagging square plate of bronze inlay in a sandstone floor, "
          "seen from directly above: split by deep cracks, one corner fallen away so black emptiness shows through. It "
          "must read at once as a floor that will give way. It fills most of the box, magenta round it."),
         ("sand_crate", 1, 1, "standing", "", "", "A wooden crate bound with bronze bands, sand spilling from a broken "
          "slat."),
         ("windlass", 2, 1, "lying", "", "", "A great bronze windlass: a drum wound with heavy chain on a sandstone "
          "frame, with a crank handle."),
     ]},
    {"job": "cld-mirage-pairs", "site": "mirage-tower",
     "title": "the Mirage Tower (a tower of sun-gold sandstone, bronze and turquoise tile raised by the sky folk; at its "
              "top a console of bronze dials wakes when the cube is set in it, and a bronze ring in the floor lifts "
              "the travellers to the castle in the sky)",
     "palette": MRG, "refs": ["tex_mirage", "cs6_oasis", "ice_props"],
     "pieces": [
         ("console_off", 1, 1, "standing", "off", "SKY_FORTRESS_OPEN", "A waist-high console of polished bronze, its "
          "top covered in small round dials, every needle lying flat, an empty square socket in its middle."),
         ("console_on", 1, 1, "standing", "on", "SKY_FORTRESS_OPEN", "The same console with a grey cube seated in the "
          "socket, every needle pointing straight up, the dials glowing pale blue."),
         ("ring_dark", 2, 2, "floor", "off", "SKY_FORTRESS_OPEN", "A wide ring of bronze set flush into a sandstone "
          "floor, seen from directly above, engraved with signs, cold and dark. Only the ring: magenta inside and "
          "round it."),
         ("ring_lit", 2, 2, "floor", "on", "SKY_FORTRESS_OPEN", "The same ring, now glowing a bright white-blue, its "
          "engraved signs alight."),
         ("lectern", 1, 1, "standing", "", "", "A bronze reading stand with a slanted top holding an open book of thin "
          "bronze leaves."),
         ("bronze_lamp", 1, 2, "standing", "", "", "A tall bronze lamp post with a turquoise glass lamp burning a warm "
          "yellow light."),
         ("sand_drift", 1, 1, "lying", "", "", "A low drift of fine golden sand blown in across the floor."),
         ("masonry_heap", 2, 1, "lying", "", "", "A heap of fallen sandstone blocks and broken bronze inlay, as if part "
          "of the floor above came down."),
     ]},
]

NOTES = {
    "cld-waterfall-props": "Every piece is natural wet cave rock and plants, falling water, or the old automaton's "
    "brass things. The two falls are ONLY water, drawn over magenta, never on a rock backdrop.",
    "cld-shrine-props": "Everything is the sea folk's temple: sea-green stone, shells, coral, kelp and bronze. The two "
    "stairs are cut from the same green stone as the temple.",
    "cld-shrine-pairs": "The crystal OFF / ON pair is one drawing that changes only as described (the crystal lit). "
    "The wall pieces are drawn over magenta with no wall behind them.",
    "cld-mirage-props": "Everything is the sky folk's tower: sandstone, bronze and turquoise tile. The two stairs are "
    "cut from the same sandstone as the tower.",
    "cld-mirage-pairs": "Both OFF / ON pairs are one drawing each that changes only as described (the dials and the "
    "ring lit).",
}


def _f(path: Path, glob: str) -> Path:
    return next(iter(sorted(path.glob(glob))))


REFS = {
    "tex_waterfall": (UA / "clwaterfalltex/cl-tex-waterfall-cave.png", (0, 0, 1536, 700)),
    "tex_shrine": (UA / "clshrinetex/cl-tex-sea-shrine.png", (0, 0, 1536, 700)),
    "tex_mirage": (UA / "clmiragetex/cl-tex-mirage.png", (0, 0, 1536, 700)),
    "cs6_lagoon": (_f(UA / "cs6", "cs6-lagoon-*.png"), None),
    "cs6_oasis": (_f(UA / "cs6", "cs6-oasis-props-*.png"), None),
    "ice_props": (_f(UA / "icecave", "ice-cavern-pairs-*.png"), None),
    "cs3_earth": (_f(UA / "cs3", "cs3-earth-props-fix1-*.png"), None),
}
TEX: list = []
