"""The Ice Cavern rework (branch ice-cavern, playtest fix 4): the prop tranches and the matched texture set of the
Ice Cavern (ice-cavern-b1 .. -b3, FIRE's main-quest dungeon). Read by gen_jobs.py.

A piece: (name, w_cells, h_cells, kind, state, flag, description); kinds icon / floor / wall / standing / lying /
overlay; an "on" piece follows its "off" piece. Tranches hold at most 10 pieces.
"""
from __future__ import annotations

from pathlib import Path

HOME = Path.home()
REPO = HOME / "personal/ff-game/.claude/worktrees/ice-cavern"
UA = REPO / "assets-src/gen/user_art"

PAL = ("deep cave blues and violets, clear pale-blue and cyan ice, frost white, dark blue-grey rock, a little warm "
       "brown wood and rope and dull iron for the ice-cutters' tools")

PROP_JOBS = [
    {"job": "ice-cavern-props", "title": "the Ice Cavern (a natural cavern of blue ice in dark rock under a frozen "
     "hollow, once quarried by a guild of ice-cutters; meltwater freezes and thaws over a hot seam far below)",
     "site": "ice-cavern", "palette": PAL,
     "refs": ["cs6_hrimfell_props", "cs4_frost", "tex_frost"],
     "pieces": [
         ("thin_ice", 1, 1, "floor", "", "", "A patch of dangerously THIN ice seen from directly above, lying on a "
          "floor of thick pale-blue sheet ice: a roughly round patch, darker and glassier than the sheet ice, crazed "
          "with a web of white cracks like a broken plate, with black-blue water clearly showing through the widest "
          "cracks and one small hole in the middle. It must read at once as a place you will fall through. An "
          "irregular round edge that fills most of the box, magenta round it."),
         ("thin_ice_b", 1, 1, "floor", "", "", "Another patch of the same thin crazed ice as the other thin-ice pieces (same colours), a different "
          "crack pattern, a sagging plate at one side and dark water in a crescent-shaped gap. Irregular round edge, "
          "magenta round it."),
         ("thin_ice_wide", 2, 2, "floor", "", "", "A wide patch of dangerously THIN crazed ice (darker and glassier than thick sheet ice, a web of white cracks, black-blue water showing through) covering most of a 2 x 2 "
          "cell area: long white cracks, several broken plates tilted into black-blue water, a ragged hole near the "
          "middle. Irregular edge, magenta round it."),
         ("ice_column", 1, 2, "standing", "", "", "A natural column of clear blue cave ice rising from the floor: "
          "a thick twisted pillar, frosted white at its foot, icicles at its top, light catching its left side."),
         ("watcher_column", 1, 2, "standing", "", "", "An ice column like the plain ice column on this sheet, with a human figure frozen deep "
          "inside the ice: a pale robed man standing with his arms raised as if to shield his eyes, his own eyes open, "
          "seen dimly through the blue ice."),
         ("frozen_fall", 2, 2, "wall", "", "", "A frozen waterfall on a cave wall, seen from the front: a broad "
          "curtain of white and pale-blue ice frozen in mid-fall, ripples stopped, long icicles at its foot; behind "
          "the ice, faint, a pale round shape like a watching eye. It fills its box edge to edge at the top and sides "
          "(laid over the wall face)."),
         ("icicles", 1, 2, "wall", "", "", "A curtain of long icicles and frost hanging down a dark rock wall, seen "
          "from the front; it fills its box edge to edge (laid over the wall face)."),
         ("cutter_sledge", 2, 1, "lying", "", "", "An ice-cutters' wooden sledge on the cave floor loaded with three "
          "clear cut blocks of ice, a coiled rope and an iron ice saw."),
         ("ice_blocks", 1, 1, "standing", "", "", "A neat stack of square cut blocks of clear blue ice, an ice pick "
          "stuck in the top block."),
         ("pick_rack", 1, 2, "wall", "", "", "A wooden rack fixed to an icy rock wall, seen from the front, holding "
          "ice picks, a long two-man ice saw and iron tongs; frost on the wood. It fills its box edge to edge at the "
          "top and sides (laid over the wall face)."),
     ]},
    {"job": "ice-cavern-pairs", "title": "the Ice Cavern (a natural cavern of blue ice in dark rock, once quarried by "
     "ice-cutters; a floating stone lies in its deepest vault, guarded by a great eye)",
     "site": "ice-cavern", "palette": PAL,
     "refs": ["cs6_hrimfell_pairs", "cs4_frost", "tex_frost"],
     "pieces": [
         ("plinth_stone", 1, 2, "standing", "off", "EVIL_EYE_DEFEATED", "A short plinth of dark carved stone rimed "
          "with frost, standing on the floor; a grey stone the size of a fist floats a little above its top, turning, "
          "with a faint pale-violet glow under it."),
         ("plinth_empty", 1, 2, "standing", "on", "EVIL_EYE_DEFEATED", "The same plinth with nothing above it: the "
          "stone is gone, the glow is gone, only frost on the top."),
         ("ice_shelf", 2, 2, "wall", "", "", "A shelf of OLD GREY ice set into a blue ice cave wall, seen from the "
          "front: a smooth, dull, slightly greyer slab two cells wide filling the lower part of the box, plainly "
          "different from the clear blue ice round it, with old chisel marks along its edge, as if it seals a "
          "doorway. It fills its box edge to edge (laid over the wall face)."),
         ("ice_stair_down", 2, 2, "floor", "", "", "A stairway cut down into the ice floor, seen from directly above: "
          "a dark rectangular opening with steps of blue ice going DOWN toward the TOP of the image (away from the "
          "viewer, northward), frost on the steps, a low rim of cut ice round it. Magenta round it."),
         ("ice_stair_up", 2, 2, "wall", "", "", "A stairway cut UP into a blue ice cave wall, seen from the front: "
          "steps of ice climbing away from the viewer into a dark opening in the wall, rope handrail pegs at its "
          "sides; the bottom step meets the floor. It fills its box edge to edge at the top and sides (laid over the "
          "wall face)."),
         ("fallen_plates", 1, 1, "lying", "", "", "A low heap of broken plates of thin ice and frozen slush on the "
          "floor, where something fell through from the ice above."),
         ("snow_drift", 1, 1, "lying", "", "", "A low mound of drifted white snow, wind-carved, blue in its shadows."),
         ("frozen_bones", 2, 1, "lying", "", "", "The bones of a long-dead ice-cutter half sunk in the ice, a rusted "
          "pick beside the skull, frost over everything."),
         ("cutter_bucket", 1, 1, "standing", "", "", "An old wooden bucket turned upside down to sit on, a small iron "
          "lantern with a warm yellow flame standing beside it."),
         ("cutter_lamp", 1, 2, "standing", "", "", "An ice-cutters' lamp post: a tall pick handle driven into the "
          "ice with an iron lantern hanging from its top, a warm yellow flame inside."),
     ]},
    {"job": "ice-cavern-props-fix1", "title": "the Ice Cavern (a natural cavern of blue ice in dark rock, once quarried by "
     "ice-cutters): three wall pieces redrawn ON A TRANSPARENT (MAGENTA) BACKGROUND, with no wall drawn behind them",
     "site": "ice-cavern", "palette": PAL,
     "refs": ["cs6_hrimfell_props", "cs4_frost", "tex_frost"],
     "pieces": [
         ("frozen_fall", 2, 2, "wall", "", "", "A frozen waterfall, seen from the front: a broad curtain of white and "
          "pale-blue ice frozen in mid-fall, ripples stopped, long icicles at its foot; behind the ice, faint, a pale "
          "round shape like a watching eye. ONLY the ice itself: NO rock wall, no background, no frame round it; "
          "solid magenta everywhere outside the ice, its edges ragged and natural (it is laid over the game's own "
          "wall face, which must show round it)."),
         ("icicles", 1, 2, "wall", "", "", "A cluster of long icicles and a crust of frost hanging from the top edge, "
          "seen from the front: ONLY the ice, NO rock wall behind it, solid magenta between and round the icicles "
          "(laid over the game's own wall face, which must show between them)."),
         ("pick_rack", 1, 2, "wall", "", "", "A wooden rack holding two ice picks, a long two-man ice saw and iron "
          "tongs, seen from the front, a little frost on the wood: ONLY the rack and its tools, NO rock wall behind "
          "it, solid magenta round and between them (laid over the game's own wall face)."),
     ]},
]

NOTES = {
    "ice-cavern-props-fix1": "Fix job: the first render drew a block of dark rock wall behind each of these three "
    "wall pieces, so in the game they look like square tiles stuck on the cave wall. Redraw them with NOTHING behind "
    "them: every pixel that is not ice, wood or iron is pure magenta #FF00FF.",
    "ice-cavern-props": "The three thin-ice pieces are holes of thin ice in a floor of thick sheet ice: they must look clearly "
    "dangerous and see-through (dark water below), never like stones or rubble. Every piece is natural cave ice and "
    "rock, or the ice-cutters' old wooden and iron tools.",
    "ice-cavern-pairs": "The plinth OFF / ON pair is one drawing that changes only as described (the floating stone "
    "and its glow gone). The two stairs are cut from the same blue ice as the cave.",
}


def _f(path: Path, glob: str) -> Path:
    return next(iter(sorted(path.glob(glob))))


REFS = {
    "cs6_hrimfell_pairs": (_f(UA / "cs6", "cs6-hrimfell-pairs-fix1-*.png"), None),
    "cs6_hrimfell_props": (_f(UA / "cs6", "cs6-hrimfell-props-*.png"), None),
    "cs4_frost": (_f(UA / "cs4", "cs4-frost-*.png"), None),
    "tex_frost": (UA / "cs4tex/cs4-tex-frost.png", None),
    "tex_hrimfell": (UA / "cs6tex/cs6-tex-hrimfell.png", None),
}

TEX = [
    {"job": "ice-cavern-tex", "id": "ice_cave", "title": "the Ice Cavern (a NATURAL cavern of blue ice inside dark "
     "rock, deep under a frozen hollow: no built walls, no flagstones, no masonry anywhere)",
     "maps": "ice-cavern-b1 .. -b3", "g2_char": "+",
     "palette": "Deep cave blue and blue-violet, clear pale-blue and cyan ice, frost white, dark blue-grey rock",
     "ceiling": "the cavern's solid rock and ice seen from directly above: dark blue-grey rock heavily glazed with "
                "blue ice and white frost, a few long icicle tips and frozen cracks, clearly darker than the floor, "
                "impassable",
     "face": "a natural cave wall of rough dark rock under a thick coat of clear blue ice, seen from the front: "
             "frozen ribs and bulges of ice running down it, a ledge of frost every 24 px, a big frozen drip column "
             "every 48 px (the repeat), deep blue shadows. The cap is the icy rock overhang with short icicles, "
             "continuing the ceiling; the foot is a skirt of frost and packed rime against the floor",
     "floor": "the cave floor: dark blue-grey rock under a crust of white rime and frost, rough and firm to walk on, "
              "a few frozen pebbles",
     "g2": "the sheet ice", "g2_desc": "a floor of thick, smooth, glassy sheet ice, pale blue with white streaks and "
     "air bubbles frozen inside and a few sharp highlights; clearly ice, plainly different from the rimed rock, in "
     "the same light",
     "water": "dark blue-green meltwater in a cave pool, very cold, with thin floating plates of ice and pale glints; "
              "no waves",
     "rubble": "a heap of broken ice chunks, a frozen rock with frost, a dropped ice-cutter's iron pick in rime",
     "edges": {"kerb": False, "soft": True, "foam": "glint"}, "refs": ["tex_frost", "tex_hrimfell"]},
]
