"""Classic pass tranche B (EARTH): the prop packs of the Cavern of Earth, the Giant's Tunnel and Sarda's cave.
Read by gen_jobs.py. A piece: (name, w_cells, h_cells, kind, state, flag, description).
"""
from __future__ import annotations

from pathlib import Path

HOME = Path.home()
REPO = HOME / "personal/ff-game/.claude/worktrees/classic-b"
GEN = REPO / "assets-src/gen"
UA = GEN / "user_art"

PAL = ("warm ochre, tan and umber cave rock, bone white and grey grave linen, a little dark old timber and dull iron; "
       "deeper down, dark maroon-brown rock veined with glowing amber and gold crystal")

TITLE = ("the Cavern of Earth (a natural cave of ochre rock under grey badlands; its upper galleries a vampire's crypt "
         "of burial niches, its depths a dark maroon rock shot through with glowing amber crystal, where an undead "
         "king sits on a throne beside the dimmed Earth crystal)")

PROP_JOBS = [
    {"job": "cl-earth-props", "title": TITLE, "site": "cavern-of-earth", "palette": PAL,
     "refs": ["earth_tex", "ice_props", "cs3_earth"],
     "pieces": [
         ("stair_down", 2, 2, "floor", "", "", "A stairway cut down into the ochre rock floor, seen from directly "
          "above: a dark rectangular opening with rough-hewn steps of tan stone going DOWN toward the TOP of the image "
          "(away from the viewer, northward), a low rim of broken ochre rock round it. Magenta round it."),
         ("stair_up", 2, 2, "wall", "", "", "A stairway cut UP into a rough ochre rock cave wall, seen from the "
          "front: worn tan stone steps climbing away from the viewer into a dark opening in the wall, a weathered "
          "timber post at each side; the bottom step meets the floor. It fills its box edge to edge at the top and "
          "sides (laid over the wall face)."),
         ("deep_stair_down", 2, 2, "floor", "", "", "The same kind of stairway cut down into the floor, seen from "
          "directly above, but in DARK MAROON-BROWN rock: steps going DOWN toward the TOP of the image, small glowing "
          "amber crystal shards in the broken rim. Magenta round it."),
         ("deep_stair_up", 2, 2, "wall", "", "", "The same kind of stairway cut UP into a wall, seen from the front, "
          "in DARK MAROON-BROWN rock veined with glowing amber crystal: steps climbing into a dark opening, the bottom "
          "step meeting the floor. It fills its box edge to edge at the top and sides (laid over the wall face)."),
         ("burial_niche", 1, 2, "wall", "", "", "A burial niche cut into a cave wall, seen from the front: a rounded "
          "arch of carved ochre stone round a dark recess, a body wrapped in grey grave linen lying in it, a skull "
          "showing, a little cobweb. ONLY the carved arch and what lies in it: magenta round the arch (laid over the "
          "game's own wall face)."),
         ("bone_paving", 1, 1, "floor", "", "", "A scatter of old skulls and long bones pressed flat into the floor "
          "like cobbles, seen from directly above, worn smooth by feet; an irregular patch that fills most of the "
          "box, magenta round it (laid on the floor; walked over)."),
         ("ward_circle", 2, 2, "floor", "", "", "A ward circle set flat into a dark rock floor, seen from directly "
          "above: a ring of amber crystal studs round a disc of faint violet runes, glowing softly, as if it hums; a "
          "round edge, magenta round it (laid on the floor; walked onto)."),
         ("ore_vein", 1, 2, "wall", "", "", "A seam of ore breaking out of a cave wall, seen from the front: a "
          "jagged cluster of copper-green and gold ore nuggets jutting from the rock, pick marks round it, an old "
          "miner's pick stuck in among them. ONLY the ore and the pick: magenta round them (laid over the game's own "
          "wall face)."),
         ("timber_shoring", 1, 2, "wall", "", "", "A miner's timber shoring against a cave wall, seen from the "
          "front: two upright posts of old dark timber and a crossbeam with iron spikes, a coil of rope hanging from "
          "it. ONLY the timber and the rope: magenta round and between them (laid over the game's own wall face)."),
         ("rot_seep", 1, 1, "floor", "", "", "A small seep of sickly grey-green rot oozing out of a crack in the "
          "ochre floor, seen from above, a few dead pale roots round it; an irregular patch, magenta round it (laid "
          "on the floor)."),
     ]},
    {"job": "cl-earth-pairs", "title": TITLE, "site": "cavern-of-earth", "palette": PAL,
     "refs": ["earth_tex", "ice_props", "cs3_earth"],
     "pieces": [
         ("seal_plug", 1, 2, "standing", "off", "EARTH_SEAL_BROKEN", "A narrow doorway in the rock stopped by a plug "
          "of FUSED STONE, smooth and glassy like black obsidian veined with dull gold, filling the whole box from its "
          "bottom row up, the sages' runes carved across it in faint gold."),
         ("seal_broken", 1, 2, "standing", "on", "EARTH_SEAL_BROKEN", "The same doorway after the plug has been "
          "broken: the glassy black stone split and fallen away to both sides as a few shards at the edges, the "
          "middle open and clear (a dark way through), the gold runes dead."),
         ("bier_ruby", 2, 1, "lying", "off", "VAMPIRE_DEFEATED", "A raised bier of carved dark stone with a crimson "
          "velvet pall, a red-lined black cape thrown over one end, and at its head, on a little cushion, a red "
          "gemstone glowing warm like a coal; guttering candles on the corners."),
         ("bier_empty", 2, 1, "lying", "on", "VAMPIRE_DEFEATED", "The same bier, the red gemstone and its glow gone "
          "(the empty cushion), the cape fallen into grey ash, the candles out."),
         ("altar_dull", 2, 2, "standing", "off", "EARTH_CRYSTAL_LIT", "An altar of dark maroon stone carved with "
          "earth runes; set in a stone claw on top, a great crystal the size of a head, DULL GREY, clouded and "
          "lifeless, no glow at all."),
         ("altar_lit", 2, 2, "standing", "on", "EARTH_CRYSTAL_LIT", "The same altar, the great crystal now blazing "
          "clear amber-gold with light, a soft golden glow on the stone round it."),
         ("crystal_throne", 2, 2, "standing", "", "", "A throne cut from dark maroon rock and great shards of amber "
          "crystal, its back rising in jagged crystal spikes, a crust of pale frost on its arms and seat, old bones "
          "at its foot."),
         ("dais_steps", 1, 1, "floor", "", "", "Three low steps of dark maroon stone studded with small amber "
          "crystals, seen from directly above, climbing northward (toward the top of the image); an irregular edge, "
          "magenta round it (laid on the floor; walked over)."),
         ("giant_wedged", 2, 1, "lying", "", "", "A huge grey-skinned hill giant lying on his belly, wedged tight "
          "into a narrow rock tunnel, seen from above at a 3/4 angle: his big bald head on the RIGHT, chin on his "
          "great fists, a ragged hide tunic, his shoulders filling the whole height of the box, looking hungry and "
          "sullen."),
         ("giant_asleep", 2, 1, "lying", "", "", "The same grey-skinned hill giant curled up on his side, fast "
          "asleep and snoring, a faint red glow on his lips, his head on the LEFT."),
     ]},
]

NOTES = {
    "cl-earth-props": "Every piece is natural cave rock, or old crypt and mining work. The two upper stairs are in "
    "the warm ochre rock of the upper cave; the two 'deep' stairs and the ward circle are in the dark maroon rock "
    "of the depths with its glowing amber crystal.",
    "cl-earth-pairs": "Each OFF / ON pair is one drawing that changes only as described. The seal, the bier, the "
    "altar and the throne belong to the dark crypt and the crystal depths; the two giant pieces are one creature.",
}

SAGE_PAL = ("cool grey-brown sea-cave rock, pale sand, bleached driftwood and old parchment, a little dark ink and sea-green "
            "weed; a soft white light")
SAGE_TITLE = ("Sarda's cave (a hermit sage's sea cave above the surf of a lonely coast: half library, half tide pool; "
              "driftwood shelves of books his two pupils copy, a white orb he reads by)")
PROP_JOBS.append(
    {"job": "cl-sage-props", "title": SAGE_TITLE, "site": "sarda-cave", "palette": SAGE_PAL,
     "refs": ["dwell_tex", "ice_props", "cs3_earth"],
     "pieces": [
         ("drift_shelf", 1, 2, "standing", "", "", "A tall bookshelf built of bleached driftwood planks lashed with "
          "rope, packed with old leather books and rolled scrolls, a few sea shells and a crab claw on the top shelf."),
         ("sage_lectern", 1, 1, "standing", "", "", "A reading lectern of driftwood with a great open book on it, "
          "the pages covered in small dark script and star diagrams, a feather quill laid across."),
         ("reading_orb", 1, 2, "standing", "", "", "A round orb of milk-white crystal glowing softly with a pale "
          "white light, set on a slim carved stand of grey stone, a little halo of light round it."),
         ("copy_desk", 2, 1, "standing", "", "", "A low writing desk of driftwood, two ink pots, a stack of blank "
          "parchment and a half-copied page held flat with pebbles, a three-legged stool tucked under it."),
         ("tide_pool", 2, 1, "lying", "", "", "A shallow rock pool of clear sea water in the cave floor, seen from "
          "above at a 3/4 angle, sea-green weed, a starfish and pale shells in it, a rim of wet grey rock round it."),
         ("sea_window", 1, 2, "wall", "", "", "A rough opening worn through a grey cave wall, seen from the front: "
          "bright pale blue sea and sky beyond it, a wisp of spray. ONLY the opening and its broken rim: magenta "
          "round it (laid over the game's own wall face)."),
         ("star_chart", 1, 2, "wall", "", "", "A chart of the stars painted on a stretched hide, pinned to a cave "
          "wall with bone pegs, seen from the front. ONLY the hide and its pegs: magenta round it (laid over the "
          "game's own wall face)."),
         ("book_pile", 1, 1, "floor", "", "", "A small heap of old books and loose pages on the floor, one open, a "
          "candle stub on top; an irregular edge, magenta round it (laid on the floor)."),
     ]})
NOTES["cl-sage-props"] = ("Every piece belongs to one old hermit's study in a sea cave: driftwood, rope, parchment, "
                          "shells; nothing grand or royal.")


def _f(path: Path, glob: str) -> Path:
    return next(iter(sorted(path.glob(glob))))


REFS = {
    "dwell_tex": (GEN / "approved/town/cl_dwelling_textures.png", None),
    "earth_tex": (GEN / "approved/town/cl_earth_textures.png", None),
    "ice_props": (GEN / "approved/town/ice_props.png", None),
    "cs3_earth": (_f(UA / "cs3", "cs3-earth-props-fix1-*.png"), None),
}

TEX: list = []

# fix1 (2026-12-11): the ward circle's runes came back in the background magenta itself, so the cutter keyed the whole
# disc away; redrawn with no pink, violet or magenta anywhere.
PROP_JOBS.append(
    {"job": "cl-earth-props-fix1", "title": TITLE, "site": "cavern-of-earth", "palette": PAL,
     "refs": ["earth_tex", "ice_props", "cs3_earth"],
     "pieces": [
         ("ward_circle", 2, 2, "floor", "", "", "A ward circle set flat into a dark maroon-brown rock floor, seen "
          "from directly above: a ring of glowing amber crystal studs round a disc of dark grey-brown stone carved "
          "with runes that glow PALE GOLD and soft CYAN. Absolutely NO pink, violet, purple or magenta anywhere in "
          "the drawing (magenta is the background key). A round edge, magenta only round it (laid on the floor)."),
     ]})
NOTES["cl-earth-props-fix1"] = ("A redraw of one piece: the ward circle. Its runes must never be pink, violet or "
                                "magenta: draw them pale gold and cyan on dark stone.")
