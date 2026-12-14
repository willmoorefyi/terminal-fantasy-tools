"""Scratch generator for ~/temp/ff-game/cs3_art_pack (CS-3 EARTH art pack; design only, not part of the repo).

  python3 -I ~/temp/ff-game/cs3_art_pack/tools/gen_jobs.py

Writes jobs/<job>/{prompt.txt, 1_layout_guide.png, 2_mockup.png?, 3_style_reference.png, layout.json, README.md}
for the five prop jobs and the five texture-set jobs, and the root jobs.json index. Nothing is submitted: the
coordinator runs `python3 -I ~/temp/ff-game/tools/gdrive_jobs.py submit <job> <jobs/<job>>` after the user approves
the design sheets (~/temp/ff-game/cs3/design/).
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HOME = Path.home()
OUT = HOME / "temp/ff-game/cs3_art_pack"
JOBS = OUT / "jobs"
REPO = HOME / "personal/ff-game/.claude/worktrees/cs-2-fix2"
MAG = (255, 0, 255)
W, H = 1536, 1024
NATIVE = 48
FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
FONTB = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


def font(n, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, n)


def tag(d, x, y, text, f, fg=(0, 0, 0), bg=(255, 255, 255)):
    bb = d.textbbox((0, 0), text, font=f)
    d.rectangle([x, y, x + bb[2] - bb[0] + 6, y + bb[3] - bb[1] + 6], fill=bg)
    d.text((x + 3 - bb[0], y + 3 - bb[1]), text, font=f, fill=fg)


# ───────────────────────── the prop jobs ─────────────────────────
# piece: (name, w_cells, h_cells, kind, state, flag, description). state: "off" / "on" / "" (pairs are consecutive:
# an "off" piece is followed by its "on" piece(s)). kind: icon (world/town art), floor, wall (on a wall face, seen from
# the front), standing (stands up: walk-behind upper rows), lying (lies on the floor: blocks every cell), overlay.
STYLE = ("Pixel art game assets, SNES 16-bit JRPG style (like Final Fantasy VI), top-down 3/4 field view. Flat colour "
         "ramps of 3-6 steps, no gradients, no blur, no anti-aliasing, hard 1-px dark outlines, light from the top left. "
         "Draw true hand-made pixel art: deliberate hand-placed pixels, a small limited palette per piece, clean "
         "readable shapes and clusters, like a SNES sprite artist would draw it. It must NOT look like a pixelated "
         "photo, a downscaled 3D render or a filtered painting.")

PROP_JOBS = [
    {"job": "cs3-deepmine-pairs", "title": "Duergar Deepmine: the world mouth and the flag-driven props (OFF / ON pairs)",
     "site": "cs09", "palette": "a dwarven silver mine: dark brown-grey rock, old oak timber, iron, a little silver; "
     "the powder kegs dull red-brown; warm lamp light",
     "refs": ["dwarf_board", "dpu_carts", "cs1_levers"],
     "pieces": [
         ("deepmine_mouth_boarded", 2, 2, "icon", "off", "CANAL_OPEN",
          "A WORLD-MAP icon in the style of the attached landmark icons (seen from above at world scale, drawn over "
          "grey-brown mountain rock): a timber-framed mine adit cut into a rock face, two posts and a cap beam, rails "
          "running out of it onto a small spoil heap. Its mouth is boarded across with three planks and a painted "
          "dwarf rune. The bottom row is the way in; the top row is cliff."),
         ("deepmine_mouth_open", 2, 2, "icon", "on", "CANAL_OPEN",
          "The same icon with the planks gone: the dark mouth open, one plank lying on the spoil heap, a lamp hung "
          "on the left post."),
         ("powder_cache_full", 2, 2, "standing", "off", "CS09_CHARGES",
          "A powder magazine rack against a wall: a timber rack with four small red-brown powder kegs under oiled "
          "canvas, and on an iron hook at the right a leather satchel of made-up charges (fuse cords hanging)."),
         ("powder_cache_taken", 2, 2, "standing", "on", "CS09_CHARGES",
          "The same rack and kegs; the hook is empty (the satchel is gone)."),
         ("cavein_whole", 2, 2, "lying", "off", "CS09_BLAST_*",
          "A rock fall choking a tunnel two cells wide, from wall to wall: a heap of broken grey-brown rock and a "
          "snapped timber prop. Three drill holes are bored in its face, each ringed in red paint. It must clearly "
          "block the way."),
         ("cavein_blasted", 2, 2, "floor", "on", "CS09_BLAST_*",
          "The same tunnel floor after the blast: the way clear. Only a fan of black soot on the floor, pointing "
          "away from where the fall was, and a few pebbles at the two side edges. Most of the box stays empty "
          "magenta (the floor texture shows through); nothing in the middle where the party walks."),
         ("points_right", 1, 1, "floor", "off", "CS09_POINTS",
          "A rail junction seen from above on a mine floor: one track comes in from the north and splits into two "
          "(one bends to the west edge, one runs on to the south edge). The moving blades are set for the SOUTH "
          "(straight) line."),
         ("points_left", 1, 1, "floor", "on", "CS09_POINTS",
          "The same junction with the blades thrown over for the WEST (curving) line."),
         ("points_lever_right", 1, 2, "standing", "off", "CS09_POINTS",
          "A tall iron points lever in a timber frame on the floor beside a track, its handle leaning to the right, "
          "a small painted plate on the frame."),
         ("points_lever_left", 1, 2, "standing", "on", "CS09_POINTS",
          "The same lever thrown to the left."),
     ]},
    {"job": "cs3-deepmine-rails", "title": "Duergar Deepmine: rails, carts and mine props",
     "site": "cs09", "palette": "dark brown-grey rock floor, old oak sleepers, dull iron rails with a lighter top edge; "
     "the void under the trestle pure near-black; the living clay a wet yellow ochre",
     "refs": ["dpu_carts", "dwarf_board", "cs2_gloam"],
     "mockup": "rails",
     "pieces": [
         ("rail_ew", 1, 1, "floor", "", "", "A straight mine track running east-west across the cell: two iron rails on "
          "oak sleepers laid on the floor. It joins itself left to right with no seam (the sleepers keep their spacing)."),
         ("rail_ns", 1, 1, "floor", "", "", "The same track running north-south. It joins itself top to bottom."),
         ("rail_curve_se", 1, 1, "floor", "", "", "A curve joining the cell's east edge to its south edge."),
         ("rail_curve_sw", 1, 1, "floor", "", "", "A curve joining the west edge to the south edge."),
         ("rail_curve_ne", 1, 1, "floor", "", "", "A curve joining the north edge to the east edge."),
         ("rail_curve_nw", 1, 1, "floor", "", "", "A curve joining the north edge to the west edge."),
         ("buffer_e", 1, 1, "floor", "", "", "The east end of an east-west line: a timber and iron buffer stop at the "
          "cell's east side, a spent empty ore cart resting against it."),
         ("buffer_w", 1, 1, "floor", "", "", "The same at the west end of a line."),
         ("buffer_n", 1, 1, "floor", "", "", "The north end of a north-south line, a spent cart against it."),
         ("buffer_s", 1, 1, "floor", "", "", "The south end of a north-south line, a spent cart against it."),
         ("incline_mouth", 2, 2, "wall", "", "", "In a rock wall face: the mouth of a steep incline tunnel. A pair of "
          "rails runs north into it and drops away down a dark slope; a black-and-yellow chevron board over the mouth "
          "warns of the drop."),
         ("trestle_ew", 1, 1, "floor", "", "", "Rails on sleepers on a narrow timber trestle crossing a black chasm "
          "east-west: no deck, only the sleepers and the two rails over darkness, timber cross-braces below. Joins "
          "itself left to right."),
         ("trestle_ns", 1, 1, "floor", "", "", "The same trestle running north-south. Joins itself top to bottom."),
         ("cart_parked_ew", 1, 1, "floor", "", "", "An empty wooden ore cart with iron bands standing on east-west "
          "rails, its brake handle up."),
         ("cart_parked_ns", 1, 1, "floor", "", "", "The same cart standing on north-south rails."),
         ("cart_ride_ew_back", 1, 1, "overlay", "", "", "The east-west cart as the RIDING cart, back layer: its floor, "
          "back and far side only (a hero is drawn standing inside it, over this layer)."),
         ("cart_ride_ew_front", 1, 1, "overlay", "", "", "The same cart's FRONT layer: its near side, front rim and "
          "wheels only, in exactly the same place as the 'cart ride ew back' piece, so the two layers make the whole cart (it is drawn over "
          "the hero's legs)."),
         ("cart_ride_ns_back", 1, 1, "overlay", "", "", "The north-south riding cart, back layer (as the east-west back layer)."),
         ("cart_ride_ns_front", 1, 1, "overlay", "", "", "The north-south riding cart, front layer (as the east-west front layer)."),
         ("rail_signboard", 1, 2, "standing", "", "", "A painted dwarf signboard on a post by a track, an arrow and a few "
          "painted marks (no letters)."),
         ("ladderway_trapdoor", 1, 1, "floor", "", "", "A heavy plank trapdoor set flush in a mine floor, iron-bound, "
          "with NO ring or handle on top."),
         ("ladderway_foot", 1, 2, "wall", "", "", "In a rock wall face: an iron-runged ladder climbing a narrow shaft to "
          "the underside of a plank trapdoor, a rope pull hanging."),
         ("clay_sink", 2, 2, "floor", "", "", "A pit of wet living clay: glossy yellow-ochre clay with slow folds and a "
          "few half-sunk shapes like hands. SEAMLESS both ways (it tiles across a whole sink)."),
         ("golem_mould", 2, 1, "lying", "", "", "A huge clay mould of a hand, the size of a door, lying on the floor, "
          "a rune cut in its palm."),
         ("rune_bench", 2, 1, "lying", "", "", "A low stone bench covered in small clay tablets, each with one rune; "
          "one tablet cracked across."),
         ("ore_seam", 2, 1, "wall", "", "", "In a rock wall face: a seam of ore glowing from inside like coals under "
          "ash, raw ochre clay round it."),
     ]},
    {"job": "cs3-millrace", "title": "Nerrick's Millrace: the culvert, the lock props (OFF / ON) and the race props",
     "site": "cs28", "palette": "cold grey dwarf ashlar, green waterline stain and moss, black iron, old oak; water "
     "green-grey; the gauge's float red",
     "refs": ["dwarf_board", "lm4_icons", "cs1_levers"],
     "mockup": "lock",
     "pieces": [
         ("culvert_silted", 2, 2, "icon", "off", "CANAL_OPEN",
          "A WORLD-MAP icon in the style of the attached landmark icons, drawn over grey-brown mountain rock: a "
          "dwarf-masonry arch at the foot of a rock face, silted to its crown, a rusted iron grate across it; a thin "
          "trickle of water. The bottom row is the way in."),
         ("culvert_burst", 2, 2, "icon", "on", "CANAL_OPEN",
          "The same arch with the grate burst outward and hanging on one hinge, the silt washed out: a dark round "
          "tunnel mouth and a dry stone channel running out of it on the bottom row."),
         ("lock_gate_shut", 2, 2, "wall", "off", "CS28_LOCK_*",
          "In a dwarf ashlar wall face: a pair of heavy oak lock gates with iron straps, shut, a little water seeping "
          "at their foot."),
         ("lock_gate_open_a", 2, 2, "wall", "on", "CS28_LOCK_*",
          "The same gates swung back against the wall, a broad sheet of green-grey water pouring through the opening "
          "with white foam at its foot (animation frame A)."),
         ("lock_gate_open_b", 2, 2, "wall", "on", "CS28_LOCK_*",
          "Exactly the \"lock gate open a\" piece with the falling water's highlights and foam moved down a few pixels (animation frame B: "
          "the two open frames alternate)."),
         ("capstan_drain", 1, 2, "standing", "off", "CS28_LOCK_*",
          "A dwarf sluice capstan on the floor: an iron wheel on a stone pedestal with a chain going down, and an "
          "iron pointer on a dial pointing DOWN (drain)."),
         ("capstan_flood", 1, 2, "standing", "on", "CS28_LOCK_*", "The same capstan, its pointer pointing UP (flood)."),
         ("gauge_low", 1, 2, "standing", "off", "CS28_LOCK_*",
          "A tall wooden gauge post with painted white bands, a red float low on it near the foot."),
         ("gauge_high", 1, 2, "standing", "on", "CS28_LOCK_*", "The same post with the red float high, near the top."),
         ("pontoon_grounded", 2, 1, "lying", "off", "CS28_LOCK_*",
          "A plank pontoon on four barrels lying tilted in grey silt (drained), one barrel half sunk in mud."),
         ("pontoon_afloat", 2, 1, "floor", "on", "CS28_LOCK_*",
          "The same pontoon floating level, a dark waterline round its barrels and a thin ripple at its edges (it "
          "is walked on as a bridge)."),
         ("basin_rail_ew", 1, 1, "standing", "", "", "An iron rail along a basin's rim, running east-west, on short "
          "iron posts. Joins itself left to right."),
         ("basin_rail_ns", 1, 1, "standing", "", "", "The same rail running north-south. Joins itself top to bottom."),
         ("slipway_steps", 1, 1, "floor", "", "", "Worn stone steps going down southward into a basin (a slipway)."),
         ("spillway_chute", 1, 2, "floor", "", "", "The head of a steep, slick stone chute going down into darkness, a "
          "thin sheet of water on it, chevrons cut into its sides pointing down (one way)."),
         ("spillway_foot", 2, 2, "floor", "", "", "Where the chute lands: a round splash pool in a stone floor, foam "
          "on it, the chute's end coming in from the top edge."),
         ("hatch_ladder_up", 1, 2, "wall", "", "", "In an ashlar wall face: an iron ladder up to the underside of a "
          "counterweighted trapdoor, its chain and weight beside it."),
         ("hatch_top_shut", 1, 1, "floor", "", "", "A plank trapdoor set flush in flagstones, iron-bound, NO ring on top."),
         ("sunken_barge", 3, 2, "lying", "", "", "A flat dwarf ore barge sunk in grey silt, its hold full of ore, "
          "planks sprung."),
         ("eel_trap", 1, 1, "lying", "", "", "A dry wicker eel trap on the floor, gnawed through."),
         ("pump_wheel", 2, 3, "standing", "", "", "A great wooden pump wheel standing in its stone pit, its paddles "
          "green with weed, iron hub."),
         ("miners_lanterns", 2, 1, "wall", "", "", "In a wall face: a row of four burned-out miners' lanterns on hooks, "
          "tally marks scratched under them."),
     ]},
    {"job": "cs3-undercroft", "title": "Melmond Undercroft: the hatch, the fonts and gutters (OFF / ON), the rot mist, crypt props",
     "site": "cs10", "palette": "Melmond's grey dead-town stone (the attached concept board), grey-green rot fungus, "
     "bronze, clean pale water; the mist a sickly grey-green",
     "refs": ["melmond_board", "cs2_barrow", "cs1_crypt"],
     "mockup": "fonts",
     "pieces": [
         ("cellar_hatch", 1, 1, "floor", "", "", "Town art (Melmond's style, at the town's scale): an open cellar hatch "
          "in a rubble-strewn ruined floor, its plank lid thrown back, stone steps going down into dark, the boards "
          "furred with grey rot and a wisp of grey-green mist."),
         ("font_dry", 1, 2, "wall", "off", "CS10_FONT_*",
          "On a stone wall face, facing the viewer: a bronze lily-shaped spout over a stone font basin, a small tap "
          "under the spout. The basin is DRY and crusted with grey-green rot."),
         ("font_flowing", 1, 2, "wall", "on", "CS10_FONT_*",
          "The same font with clear pale water running from the spout into the full basin and spilling over its lip "
          "at the bottom centre; the rot crust gone from the basin."),
         ("gutter_ns_dry", 1, 1, "floor", "off", "CS10_FONT_*",
          "A narrow stone gutter channel cut into a flagstone floor, running north-south through the cell, DRY with "
          "grey rot crust. Joins itself top to bottom."),
         ("gutter_ns_wet", 1, 1, "floor", "on", "CS10_FONT_*", "The same gutter with clean water running in it."),
         ("gutter_ew_dry", 1, 1, "floor", "off", "CS10_FONT_*", "The same dry gutter running east-west. Joins itself "
          "left to right."),
         ("gutter_ew_wet", 1, 1, "floor", "on", "CS10_FONT_*", "The east-west gutter with clean water running in it."),
         ("mist_bank", 2, 2, "overlay", "off", "CS10_FONT_*",
          "Thick, sickly grey-green rot mist filling the whole box: rolling clumps with a darker heart, its thinner "
          "parts drawn as a checker dither (no soft transparency: every pixel is either mist or magenta). SEAMLESS "
          "both ways (it tiles over a passage). When it clears, the plain floor shows (no ON piece)."),
         ("burial_shelves", 2, 2, "wall", "", "", "On a wall face: shelves cut in the stone with shrouded bodies and "
          "small clay tokens."),
         ("ossuary_pit", 2, 2, "lying", "", "", "A square pit in the floor full of sorted bones: skulls in one corner, "
          "long bones stacked."),
         ("alembic_table", 2, 1, "lying", "", "", "A table of glass and copper stills, grey liquor bubbling, a thin "
          "grey-green vapour off it."),
         ("wine_rack", 2, 2, "wall", "", "", "Against a wall: a wooden wine rack of dusty bottles, two bottles broken."),
         ("coal_heap", 1, 1, "lying", "", "", "A heap of coal under a chute from the street."),
         ("sexton_desk", 2, 1, "lying", "", "", "A sexton's slanted desk with a big ledger and a bell."),
     ]},
    {"job": "cs3-mire", "title": "Basilisk Mire: the world icon, the wardens' eyes (shut / open), cover and fen props",
     "site": "cs11", "palette": "fen greens and peat browns, black water, green-black stone for the wardens and the "
     "temple, glowing pale green for the eyes and the glare",
     "refs": ["lm4_icons", "cs2_grove", "cs2_moon"],
     "mockup": "gaze",
     "pieces": [
         ("mire_reed_gap", 3, 3, "icon", "", "", "A WORLD-MAP icon in the style of the attached landmark icons, on "
          "grass by a lake: a dense stand of tall reeds with a gap in it at the bottom-middle (the way in), the head "
          "of a half-drowned stone basilisk statue among the reeds, and the mossy ridge of a sunken temple roof "
          "behind. It must read as a fen, not a forest."),
         ("warden_shut", 1, 2, "standing", "off", "blink",
          "A basilisk warden statue on a low plinth, carved in green-black stone, crested head held high, looking "
          "SOUTH (towards the viewer). Its two eyes are dark stone slits (shut)."),
         ("warden_open", 1, 2, "standing", "on", "blink",
          "The same statue with its eyes open: two disks glowing pale green, a 1-px glow line round each (15-bit, no "
          "blur)."),
         ("warden_wall_shut", 1, 2, "wall", "off", "blink",
          "On a temple wall face: a carved basilisk relief, its head facing the viewer, eyes shut."),
         ("warden_wall_open", 1, 2, "wall", "on", "blink", "The same relief with its eyes glowing pale green."),
         ("gaze_glare", 1, 1, "overlay", "", "blink", "The gaze glare lying on the ground: a pale green light drawn "
          "as a checker dither over the cell (no soft transparency), streaks running north-south. SEAMLESS both ways."),
         ("reed_hummock", 1, 2, "standing", "", "", "A tall hummock of sedge and reeds on a peat mound, high enough to "
          "crouch behind."),
         ("fen_stone", 1, 2, "standing", "", "", "A leaning fen-folk standing stone with a worn carved eye."),
         ("boundary_stone", 1, 2, "standing", "", "", "A fen-folk boundary stone carved with an open eye above a "
          "closed eye, and a small crouching figure."),
         ("temple_stair_down", 2, 2, "floor", "", "", "Mossy stone steps going down into the half-sunk roof of a "
          "temple, dark water at the bottom step's edges."),
         ("egg_clutch", 2, 1, "lying", "", "", "A clutch of leathery pale eggs in warm silt, one rocking."),
         ("drowned_cart", 2, 2, "lying", "", "", "An old cart sunk to its axles in peat and black water, sacks of salt."),
         ("petrified_man", 1, 2, "standing", "", "", "A man turned to grey stone, one arm thrown over his eyes."),
         ("petrified_heron", 1, 1, "standing", "", "", "A heron turned to grey stone, mid-step."),
         ("sunning_stone", 2, 2, "lying", "", "", "A broad flat sun-warmed stone slab, worn smooth, scratched by claws."),
         ("fowler_hut", 3, 3, "standing", "", "", "A fowler's hut of reed thatch on stilts over the fen, a ladder, "
          "nets drying."),
     ]},
]


# Rebalanced after the first fit (each sheet must fit at >= 144 guide px a cell, the CS-2 cutter's 3.0 render px a
# native px): the shared ladder and trapdoor serve both one-way hatches (Deepmine, Millrace); the race and mine story
# props get their own sheet; the mire's icon is 2x2 and its fowler's hut uses an existing hut.
def _regroup(jobs: list[dict]) -> list[dict]:
    byname = {p[0]: p for j in jobs for p in j["pieces"]}
    meta = {j["job"]: j for j in jobs}
    fix = {"ladderway_trapdoor": ("trapdoor_shut", 1, 1, "floor", "", "", "A heavy plank trapdoor set flush in a floor, "
                                  "iron-bound, with NO ring or handle on top (it opens only from below). Magenta round "
                                  "it: it is laid over any floor."),
           "ladderway_foot": ("ladder_to_trapdoor", 1, 2, "wall", "", "", "An iron-runged ladder fixed to a wall, "
                              "climbing to the underside of a plank trapdoor in the ceiling, a rope pull hanging. Magenta "
                              "round it: it is laid over any wall face."),
           "mire_reed_gap": ("mire_reed_gap", 2, 2) + byname["mire_reed_gap"][3:],
           "pump_wheel": ("pump_wheel", 2, 2) + byname["pump_wheel"][3:],
           "sunken_barge": ("sunken_barge", 2, 2) + byname["sunken_barge"][3:]}
    pick = lambda names: [fix.get(n, byname[n]) for n in names]   # noqa: E731
    out = [
        {**meta["cs3-deepmine-pairs"], "pieces": pick([p[0] for p in meta["cs3-deepmine-pairs"]["pieces"]])},
        {**meta["cs3-deepmine-rails"], "title": "Duergar Deepmine: rails, carts and the one-way ladder (shared with the Millrace)",
         "pieces": pick(["rail_ew", "rail_ns", "rail_curve_se", "rail_curve_sw", "rail_curve_ne", "rail_curve_nw",
                         "buffer_e", "buffer_w", "buffer_n", "buffer_s", "incline_mouth", "trestle_ew", "trestle_ns",
                         "cart_parked_ew", "cart_parked_ns", "cart_ride_ew_back", "cart_ride_ew_front",
                         "cart_ride_ns_back", "cart_ride_ns_front", "rail_signboard", "ladderway_trapdoor",
                         "ladderway_foot"])},
        {**meta["cs3-millrace"], "job": "cs3-millrace-pairs",
         "title": "Nerrick's Millrace: the world culvert and the lock props (OFF / ON pairs)",
         "pieces": pick(["culvert_silted", "culvert_burst", "lock_gate_shut", "lock_gate_open_a", "lock_gate_open_b",
                         "capstan_drain", "capstan_flood", "gauge_low", "gauge_high", "pontoon_grounded",
                         "pontoon_afloat"])},
        {**meta["cs3-millrace"], "job": "cs3-earth-props", "site": "cs09, cs28",
         "title": "Deepmine and Millrace: story props, the clay sink and the race fittings",
         "palette": "the Deepmine's dark rock, oak and ochre living clay; the Millrace's cold grey dwarf ashlar, "
                    "black iron and green-grey water",
         "refs": ["dwarf_board", "dpu_carts", "cs2_gloam"], "mockup": None,
         "pieces": pick(["clay_sink", "golem_mould", "rune_bench", "ore_seam", "basin_rail_ew", "basin_rail_ns",
                         "slipway_steps", "spillway_chute", "spillway_foot", "sunken_barge", "eel_trap", "pump_wheel",
                         "miners_lanterns"])},
        {**meta["cs3-undercroft"], "pieces": pick([p[0] for p in meta["cs3-undercroft"]["pieces"]])},
        {**meta["cs3-mire"], "pieces": pick([p[0] for p in meta["cs3-mire"]["pieces"] if p[0] != "fowler_hut"])},
    ]
    return out


PROP_JOBS = _regroup(PROP_JOBS)
NOTES = {
    "cs3-deepmine-rails": "Track pieces are DECALS laid over the game's own floor texture: draw only the rails, the "
    "sleepers and their 1-px shadow, and leave magenta between the sleepers so the floor shows through (the trestles "
    "are the exception: their chasm is drawn near-black, edge to edge). Every straight and curve meets its neighbours "
    "at the same two points on the cell edge (the rails 14 and 34 native px from the cell's left or top edge), so any "
    "piece joins any other.",
    "cs3-deepmine-pairs": "The blasted cave-in and the points are DECALS over the game's floor: leave magenta where the "
    "floor shows. The rails of the points meet the cell edges 14 and 34 native px from the left or top edge.",
    "cs3-undercroft": "The gutters are DECALS cut into the game's floor: draw the channel and its stone lips only, "
    "magenta beside them; the channel's centre line runs through the cell's centre, so the pieces join. The mist and "
    "the glare use a dither, never soft transparency.",
    "cs3-mire": "The glare is a DECAL laid over any ground (boardwalk, peat, temple flags): dithered pale green, "
    "magenta for the rest. The two warden statues of a pair are identical but for the eyes.",
    "cs3-earth-props": "The basin rails, the slipway and the chute are laid over the game's floor: magenta where the "
    "floor shows. The clay sink fills its box edge to edge and tiles both ways.",
    "cs3-millrace-pairs": "The afloat pontoon is a DECAL laid over the game's water: draw the planks, barrels and "
    "their waterline, magenta round them.",
}
for _j in PROP_JOBS:
    _j["notes"] = NOTES.get(_j["job"])

# ───────────────────────── reference images ─────────────────────────
def _refs() -> dict[str, tuple[Path, tuple | None]]:
    r = REPO
    return {
        "dwarf_board": (r / "docs/art/town_themes/dwarf-hall/concept_dwf_board.png", None),
        "melmond_board": (r / "docs/art/town_themes/melmond/concept_mel_board.png", None),
        "dpu_carts": (r / "assets-src/gen/user_art/dungeon/ar_small_a.png", (0, 600, 1536, 860)),
        "lm4_icons": (r / "assets-src/gen/approved/overworld/landmarks_lm4.png", None),
        "cs2_gloam": (r / "assets-src/gen/user_art/cs2/s7_gloam_props.png", None),
        "cs2_barrow": (r / "assets-src/gen/user_art/cs2/s2_barrow_pairs.png", None),
        "cs2_grove": (HOME / "temp/ff-game/cs2_texture_pack/renders/02_grove.png", None),
        "cs2_moon": (r / "assets-src/gen/user_art/cs2/s3_moonwell_pairs.png", None),
        "cs1_levers": (HOME / "temp/ff-game/cs1_art_pack/renders", ("wall_lever_up.png", "wall_lever_down.png",
                                                                     "pressure_plate_raised.png", "pressure_plate_sunk.png")),
        "cs1_crypt": (HOME / "temp/ff-game/cs1_art_pack/renders", ("sarcophagus.png", "crypt_door_eye_closed.png",
                                                                    "crypt_door_open.png")),
        "tex_cavern": (HOME / "temp/ff-game/cs2_texture_pack/renders/06_cavern.png", None),
        "tex_barrow": (HOME / "temp/ff-game/cs2_texture_pack/renders/01_barrow.png", None),
        "tex_sea": (HOME / "temp/ff-game/cs2_texture_pack/renders/07_sea_cave.png", None),
        "tex_grove": (HOME / "temp/ff-game/cs2_texture_pack/renders/02_grove.png", None),
        "tex_den": (HOME / "temp/ff-game/cs2_texture_pack/renders/08_den.png", None),
    }


def ref_image(key: str) -> Image.Image:
    path, sel = _refs()[key]
    if path.is_dir():
        ims = [Image.open(path / f).convert("RGB") for f in sel]
        ims = [i.resize((i.width * 4, i.height * 4), Image.NEAREST) for i in ims]
        out = Image.new("RGB", (sum(i.width for i in ims) + 40 * (len(ims) + 1), max(i.height for i in ims) + 80), MAG)
        x = 40
        for i in ims:
            out.paste(i, (x, 40))
            x += i.width + 40
        return out
    im = Image.open(path).convert("RGB")
    if sel:
        return im.crop(sel)
    if "texture_pack" in str(path):                 # a texture render: crop away its magenta margin
        from PIL import ImageChops
        diff = ImageChops.difference(im, Image.new("RGB", im.size, MAG)).convert("L").point(lambda v: 255 if v > 60 else 0)
        box = diff.getbbox()
        return im.crop(box) if box else im
    return im


def style_sheet(keys: list[str]) -> Image.Image:
    """The references stacked in one 1536 x 1024 image (each scaled with nearest neighbour to fit its band)."""
    ims = [ref_image(k) for k in keys]
    out = Image.new("RGB", (W, H), (40, 40, 48))
    band = H // len(ims)
    for i, im in enumerate(ims):
        sc = min((W - 40) / im.width, (band - 30) / im.height)
        w, h = max(1, int(im.width * sc)), max(1, int(im.height * sc))
        out.paste(im.resize((w, h), Image.NEAREST), ((W - w) // 2, i * band + (band - h) // 2))
    return out


# ───────────────────────── layout ─────────────────────────
def pack(pieces: list[tuple]) -> tuple[int, list[dict]]:
    """Shelf-pack the boxes (pairs kept on one row, side by side). Returns the guide px per cell and the boxes."""
    groups, cur = [], []
    for i, p in enumerate(pieces):
        if p[4] == "on" and cur:
            cur.append(i)
        else:
            if cur:
                groups.append(cur)
            cur = [i]
    groups.append(cur)
    groups.sort(key=lambda g: (-max(pieces[i][2] for i in g), g[0]))
    for cell in (200, 192, 184, 176, 168, 160, 152, 144):
        gap, x, y, row_h, boxes, ok = 36, 36, 36, 0, {}, True
        for grp in groups:
            gw = sum(pieces[i][1] * cell for i in grp) + gap * (len(grp) - 1)
            gh = max(pieces[i][2] * cell for i in grp)
            if x + gw > W - 36:
                x, y, row_h = 36, y + row_h + gap, 0
            if y + gh > H - 36:
                ok = False
                break
            xx = x
            for i in grp:
                boxes[i] = [xx, y, pieces[i][1] * cell, pieces[i][2] * cell]
                xx += pieces[i][1] * cell + gap
            x += gw + gap
            row_h = max(row_h, gh)
        if ok:
            return cell, [boxes[i] for i in range(len(pieces))]
    raise SystemExit(f"pieces do not fit at 144 px a cell: {[p[0] for p in pieces]}")


def guide(pieces, boxes, cell) -> Image.Image:
    im = Image.new("RGB", (W, H), MAG)
    d = ImageDraw.Draw(im)
    for n, (p, (x, y, w, h)) in enumerate(zip(pieces, boxes), 1):
        kind = p[3]
        fill = {"wall": (170, 150, 170), "icon": (150, 170, 150)}.get(kind)
        if fill:
            d.rectangle([x, y, x + w - 1, y + h - 1], fill=fill)
        for gx in range(x + cell, x + w, cell):
            d.line([(gx, y), (gx, y + h)], fill=(255, 170, 255), width=1)
        for gy in range(y + cell, y + h, cell):
            d.line([(x, gy), (x + w, gy)], fill=(255, 170, 255), width=1)
        d.rectangle([x, y, x + w - 1, y + h - 1], outline=(255, 255, 255), width=2)
        tag(d, x + 4, y + 4, str(n), font(20, True))
        if p[4]:
            tag(d, x + w - 46, y + 4, p[4].upper(), font(15, True), bg=(255, 255, 0) if p[4] == "on" else (200, 200, 200))
        if kind in ("standing", "lying"):         # the foot line: the cell row the prop stands on
            d.line([(x, y + h - 3), (x + w, y + h - 3)], fill=(255, 255, 255), width=3)
    return im


def mockup(kind: str, nums: dict[str, int]) -> Image.Image:
    """A flat diagram of how the pieces sit in the game (one square = one cell). Not to be copied."""
    im = Image.new("RGB", (W, H), (24, 24, 30))
    d = ImageDraw.Draw(im)
    C, ox, oy = 72, 40, 120
    title = {"rails": "How the rail pieces join on a mine floor (a diagram only)",
             "lock": "A lock chamber, drained (left) and flooded (right) (a diagram only)",
             "fonts": "A font, its gutter and the mist bank it clears (a diagram only)",
             "gaze": "A gaze lane: the warden at its end, the glare on the lane, cover beside it (a diagram only)"}[kind]
    d.text((40, 30), title, font=font(26, True), fill=(255, 255, 255))
    d.text((40, 70), "Squares are game cells. Numbers are the guide's piece numbers. Do not copy the flat colours.",
           font=font(16), fill=(220, 220, 220))
    COL = {"W": (60, 60, 80), "F": (130, 110, 100), ".": (190, 180, 160), "~": (50, 100, 150), "_": (150, 140, 110),
           "s": (120, 90, 60), "x": (10, 10, 10), "o": (205, 205, 90), "m": (120, 150, 110), "g": (220, 240, 160),
           "r": (95, 95, 110), "p": (160, 115, 60), "G": (90, 64, 40), "k": (70, 70, 80), "u": (200, 60, 60),
           "c": (90, 130, 70), "S": (40, 70, 50)}

    def grid(rows, x0, y0, labels):
        for y, r in enumerate(rows):
            for x, ch in enumerate(r):
                px, py = x0 + x * C, y0 + y * C
                d.rectangle([px, py, px + C - 1, py + C - 1], fill=COL.get(ch, COL["."]), outline=(0, 0, 0))
        for (x, y), t in labels.items():
            tag(d, x0 + x * C + 6, y0 + y * C + 6, t, font(16, True))

    n = nums
    if kind == "rails":
        rows = ["WWWWWWWWWWWWWW", "FFFFFFFFFFFFFF", "FFFFFFFFFFFFFF", "..............", "..............",
                "..xxxxxxxx....", "..xxxxxxxx....", "..............", ".............."]
        grid(rows, ox, oy, {})
        lab = {(1, 3): f"{n['cart_parked_ew']}", (2, 3): f"{n['rail_ew']}", (3, 3): f"{n['rail_ew']}",
               (4, 3): f"{n['rail_curve_sw']}", (4, 4): f"{n['rail_ns']}", (4, 5): f"{n['trestle_ns']}",
               (4, 6): f"{n['trestle_ns']}", (4, 7): f"{n['rail_curve_ne']}", (5, 7): f"{n['rail_ew']}",
               (6, 7): f"{n['buffer_e']}", (10, 3): f"{n['points_right'] if 'points_right' in n else 'pts'}",
               (12, 1): f"{n['incline_mouth']}"}
        glyph = {n["rail_ew"]: "ew", n["rail_ns"]: "ns", n["trestle_ns"]: "ns", n["rail_curve_sw"]: "sw",
                 n["rail_curve_ne"]: "ne", n["buffer_e"]: "ew", n["cart_parked_ew"]: "ew"}
        for (x, y), t in lab.items():
            px, py = ox + x * C, oy + y * C
            cx, cy, k = px + C // 2, py + C // 2, glyph.get(int(t)) if t.isdigit() else "ew"
            seg = {"ew": [((px, cy), (px + C, cy))], "ns": [((cx, py), (cx, py + C))],
                   "sw": [((px, cy), (cx, cy)), ((cx, cy), (cx, py + C))],
                   "ne": [((cx, py), (cx, cy)), ((cx, cy), (px + C, cy))]}.get(k, [])
            for a, b in seg:
                d.line([a, b], fill=(200, 160, 60), width=6)
            tag(d, px + 4, py + 4, t, font(16, True))
        notes = ["The track is drawn cell by cell from the straight, curve, trestle and buffer pieces.",
                 "x = the chasm (black void): only the trestle crosses it.",
                 "A parked cart stands on the first cell of each line;",
                 "the line ends at a buffer with a spent cart.",
                 "The incline mouth sits in the wall face; its rails",
                 "join a straight north-south track below it.",
                 "Riding carts: back layer under the hero,",
                 "front layer over the hero's legs."]
    elif kind == "lock":
        left = ["WWWWWWWWW", "FFFFGGFFF", "FFFFGGFFF", ".k.u.....", ".rrrrrrr.", ".s_____p.", ".r_____p.", ".rrrrrrr."]
        right = ["WWWWWWWWW", "FFFFGGFFF", "FFFFGGFFF", ".k.u.....", ".rrrrrrr.", ".s~~~~~p.", ".r~~~~~p.", ".rrrrrrr."]
        grid(left, ox, oy, {(1, 3): str(n["capstan_drain"]), (3, 3): str(n["gauge_low"]), (4, 1): str(n["lock_gate_shut"]),
                            (7, 5): str(n["pontoon_grounded"]), (1, 5): "steps", (2, 4): "rail"})
        grid(right, ox + 10 * C, oy, {(1, 3): str(n["capstan_flood"]), (3, 3): str(n["gauge_high"]),
                                      (4, 1): f"{n['lock_gate_open_a']}/{n['lock_gate_open_b']}", (7, 5): str(n["pontoon_afloat"])})
        notes = ["Left: drained. The bed (_) is walked, entered by the steps.",
                 "Right: flooded. The bed is water; the pontoon floats",
                 "and is the bridge across. The rail (r) lines the rim.",
                 "The gate is in the wall face at the chamber's head.",
                 "(The steps and the rail come from another sheet.)"]
    elif kind == "fonts":
        rows = ["WWWWWWWWWWW", "FFFFFFFFFFF", "FFFFFFFFFFF", "..........", ".........."]
        grid(["WWWWWWWWWWWW", "FFFFFFFFFFFF", "FFFFFFFFFFFF", "............", "............", "............"], ox, oy, {})
        for x in range(2, 9):
            px, py = ox + x * C, oy + 4 * C
            d.rectangle([px + 28, py + 20, px + C - 28, py + C - 20], fill=(120, 160, 190))
        for x in range(9, 12):
            for y in (3, 4, 5):
                d.rectangle([ox + x * C, oy + y * C, ox + x * C + C - 1, oy + y * C + C - 1], fill=COL["m"])
        tag(d, ox + 2 * C + 6, oy + 1 * C + 6, f"{n['font_dry']}/{n['font_flowing']}", font(16, True))
        tag(d, ox + 4 * C + 6, oy + 4 * C + 6, f"{n['gutter_ew_dry']}/{n['gutter_ew_wet']}", font(16, True))
        tag(d, ox + 10 * C + 6, oy + 4 * C + 6, str(n["mist_bank"]), font(16, True))
        notes = ["The font hangs on the wall face, facing south.",
                 "Its gutter runs along the floor to the mist bank.",
                 "Turned on: water in the font and the gutter,",
                 "and the mist bank is gone (plain floor)."]
    else:
        rows = ["WWWWWWWWWWWW", "FFFFFFFFFFFF", "FFFFFFFFFFFF", ".c...c...c..", "gggggggggggS", ".~~~~~~~~~~."]
        grid(rows, ox, oy, {(11, 4): f"{n['warden_shut']}/{n['warden_open']}", (1, 3): str(n["reed_hummock"]),
                            (5, 3): str(n["fen_stone"]), (3, 4): str(n["gaze_glare"])})
        notes = ["The warden at the lane's end stares down it.",
                 "Eyes open: the glare (pale green) lies on every lane cell.",
                 "Eyes shut: the lane is plain ground.",
                 "Cover stands beside the lane, out of the glare."]
    top = 120 + 9 * C + 24
    for i, t in enumerate(notes):
        d.text((40 + (i // 4) * 740, top + (i % 4) * 26), t, font=font(17), fill=(255, 230, 150))
    return im


def prop_prompt(job: dict, pieces: list[tuple]) -> str:
    L = [STYLE, "",
         f"This sheet is for one place in my game: {job['title']}. Palette: {job['palette']}.",
         "",
         "Make ONE image, landscape 1536 x 1024, laid out exactly like the attached guide (1_layout_guide.png): piece N "
         "drawn inside box N, filling its box and matching its shape. The faint grid lines inside a box are the game's "
         "cells (each 48 x 48 native pixels): fit the drawing to them. A thick white line along a box's bottom marks the "
         "cell row the prop stands on. Each piece stands alone on a flat magenta (#FF00FF) background with clear magenta "
         "space round it; never use magenta or hot pink inside a piece.",
         "Boxes marked OFF and ON are state pairs side by side: draw each ON piece as the very same drawing as the OFF "
         "piece before it, identical in shape, size, position and colours, changing only what its description says.",
         "Do NOT draw the guide's boxes, numbers, OFF/ON tags, grid lines or any text. No letters anywhere.",
         "",
         "Kinds: a WALL piece is seen from the front on a wall face (it fills its box to the edges at the top and sides "
         "only where the description says). A FLOOR piece is seen from above, lying flat. A STANDING prop stands up from "
         "its bottom row. An ICON is world-map or town art at that map's own scale.",
         ""] + ([job["notes"], ""] if job.get("notes") else []) + ["Pieces:"]
    for i, p in enumerate(pieces, 1):
        name, w, h, kind, state, _flag, desc = p
        L.append(f"{i}. {name.replace('_', ' ')} ({kind}, {w} x {h} cells{', ' + state.upper() if state else ''}): {desc}")
    att = ["1_layout_guide.png: the numbered boxes (do not draw the boxes or numbers)."]
    if job.get("mockup"):
        att.append("2_mockup.png: a flat diagram of how some pieces sit together in the game. Only a diagram: do not "
                   "copy its colours, squares or numbers.")
    att.append("3_style_reference.png: approved art from this game. Match its palette style, outline weight and pixel "
               "scale.")
    L += ["", "Attached images:"] + [f"- {a}" for a in att]
    return "\n".join(L) + "\n"


# ───────────────────────── the texture-set jobs ─────────────────────────
def load_gen_pack():
    spec = importlib.util.spec_from_file_location("gen_pack", HOME / "temp/ff-game/cs2_texture_pack/tools/gen_pack.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


TEX = [
    {"job": "cs3-tex-mine", "id": "mine", "title": "the Duergar Deepmine (a dwarves' timbered silver mine under a mountain)",
     "maps": "ert-deepmine-b1 .. -b4", "water": False, "g2_char": ":",
     "palette": "Dark brown-greys of mountain rock, old dark oak, dull iron, a few silver ore glints, warm lamp light",
     "ceiling": "the mountain rock seen from directly above: dark brown-grey rock with faint cracks and a few tiny "
                "silver ore glints, clearly darker than the floor",
     "face": "rough-hewn rock held up by dark oak timber sets: an upright post and a cap beam every 48 px (that is the "
             "repeat), rough rock between them, a few iron lamp hooks. The cap is the timber cap beam's shadow under "
             "the ceiling; the foot is broken rock and spoil against the floor",
     "floor": "a mine floor of trodden gravel and rock dust with small loose stones, even detail",
     "g2": "the haulage way", "g2_desc": "the haulage way: packed pale grey ore dust, worn smooth by carts and boots, a "
     "shade lighter than the floor",
     "rubble": "spoil and broken rock, a snapped pit prop, an old pick head",
     "edges": {"kerb": False, "soft": True}, "refs": ["tex_cavern", "dwarf_board"]},
    {"job": "cs3-tex-millrace", "id": "millrace", "title": "Nerrick's Millrace (dwarf-built water works and lock chambers under a hill)",
     "maps": "ert-millrace-b1 .. -b3", "water": True, "g2_char": "_",
     "palette": "Cold grey dwarf ashlar, a green waterline stain and moss, black iron, green-grey water",
     "ceiling": "the tops of the vault walls seen from directly above: dressed grey dwarf stone, its joints in straight "
                "lines, a little moss",
     "face": "big even courses of grey dwarf ashlar (one course every 24 px), a green waterline stain along the lower "
             "course with moss below it, an iron ring bolt here and there. The cap is a plain coping course in shadow; "
             "the foot is a wet darker plinth",
     "floor": "worn dwarf flagstones of the ledges and walkways, large and well fitted",
     "g2": "the drained race bed", "g2_desc": "a drained basin's bed: grey silt with pebbles, a few shells and small "
     "puddle stains (dry, no shine)",
     "water": "the race water: green-grey, with flow lines running east-west; no foam, no waves",
     "rubble": "fallen ashlar blocks, a rotten gate plank, a dried weed clump",
     "edges": {"kerb": True, "soft": False, "foam": "glint"}, "refs": ["tex_sea", "dwarf_board"]},
    {"job": "cs3-tex-undercroft", "id": "undercroft", "title": "the Melmond Undercroft (cellars under ruined houses joined to an old plague crypt)",
     "maps": "ert-undercroft-b1, -b2", "water": True, "g2_char": ",",
     "palette": "Melmond's dead greys (the concept board), old brick, grey-green rot, pale clean water",
     "ceiling": "packed earth and rubble-stone seen from directly above, grey with streaks of grey-green rot",
     "face": "old brick and grey fieldstone in courses (a course every 16 px), grey rot fungus spreading in the joints, "
             "a few roots. The cap is a rotten timber beam in shadow; the foot is crumbled mortar against the floor",
     "floor": "cracked grey flagstones, worn, with dark joints",
     "g2": "the rot crust", "g2_desc": "a grey-green scab of rot crusted over the flags, a few small pale fungi",
     "water": "a little clean, pale water (a cistern): clear grey-blue with a few light glints; no waves",
     "rubble": "fallen brick, a split cask stave, a bone",
     "edges": {"kerb": False, "soft": True, "foam": "glint"}, "refs": ["tex_barrow", "melmond_board"]},
    {"job": "cs3-tex-fen", "id": "fen", "title": "the Basilisk Mire (an open fen of reeds, peat and black water, daylight)",
     "maps": "ert-basilisk-mire", "water": True, "g2_char": "_",
     "palette": "Fen greens and yellowed reeds, dark peat browns, black water with duckweed. Daylight, overcast",
     "ceiling": "the reed beds and fen willows seen from directly above: a dense mass of tall reed tops and small "
                "willow crowns, impassable",
     "face": "the wall of tall reeds seen from the front: stems close together, dark between them, the reed heads over "
             "the top (the cap) continuing the ceiling with no line, a peat foot",
     "floor": "wet peat and moss, dark brown with green moss patches",
     "g2": "the tussock path", "g2_desc": "firmer ground of sedge tussocks and trodden grass",
     "water": "still black fen water with green duckweed flecks and a few pale glints; no waves",
     "rubble": "a fallen reed clump, a rotten log, a small mossy stone",
     "extra": ("bridge", "boardwalk planks: grey weathered planks laid north-south side by side, seen from above, "
               "nailed to two runners; seamless left to right and top to bottom"),
     "edges": {"kerb": False, "soft": True, "foam": "glint"}, "refs": ["tex_grove", "lm4_icons"]},
    {"job": "cs3-tex-temple", "id": "sunken_temple", "title": "the sunken temple in the Basilisk Mire (a half-flooded fen-folk temple)",
     "maps": "ert-basilisk-temple", "water": True, "g2_char": ",",
     "palette": "Green-black carved stone, moss, silt browns, green temple water",
     "ceiling": "the temple's capstones seen from directly above: big mossy green-black stone slabs",
     "face": "green-black stone blocks carved with small coiled lizards in low relief (a band every 48 px), a pale silt "
             "line across the lower course where the water once stood. The cap is a moulded cornice in shadow; the foot "
             "is silt against the floor",
     "floor": "sunken green-grey flagstones, worn, silt in the joints",
     "g2": "the silted flags", "g2_desc": "the same flags under a film of wet brown silt and a little standing water "
     "(walkable, ankle-deep)",
     "water": "the brood pool's still green water, darker in the middle, a few glints; no waves",
     "rubble": "fallen carved blocks, a broken lizard head, a silt heap",
     "edges": {"kerb": True, "soft": False, "foam": "glint"}, "refs": ["tex_barrow", "tex_grove"]},
]


def tex_prompt(gp, t: dict, pieces: list[tuple]) -> str:
    base = gp.prompt({**t, "rim": "", "edge2": "", "bank": "", "face_water": ""}, pieces)
    base = base.replace("3. 3_style_reference.png: props already drawn for this place. Match their palette, outline "
                        "weight and pixel scale.",
                        "3. 3_style_reference.png: an approved texture set of another place in this game (top) and the "
                        "concept art of this region (bottom). Match the set's pixel scale, outline weight and how its "
                        "pieces fit; take this place's colours and materials from the text and the concept art.")
    if "extra" in t:
        num = {p[1]: p[0] for p in pieces}
        base = base.replace("\nAll pieces share one palette",
                            f"\n- {num[t['extra'][0]]} {t['extra'][0]}: {t['extra'][1]}.\n\nAll pieces share one palette")
    return base


def tex_layout(gp, t: dict) -> list[tuple]:
    p = gp.layout(t["water"])
    if "extra" in t:
        p.append((len(p) + 1, t["extra"][0], (520, 344, 192, 96), "xy", "texture"))
    return p


# ───────────────────────── main ─────────────────────────
def main():
    JOBS.mkdir(parents=True, exist_ok=True)
    index = {}
    for job in PROP_JOBS:
        folder = JOBS / job["job"]
        folder.mkdir(parents=True, exist_ok=True)
        cell, boxes = pack(job["pieces"])
        order = sorted(range(len(boxes)), key=lambda i: (boxes[i][1], boxes[i][0]))
        pieces, boxes = [job["pieces"][i] for i in order], [boxes[i] for i in order]
        guide(pieces, boxes, cell).save(folder / "1_layout_guide.png")
        nums = {p[0]: i for i, p in enumerate(pieces, 1)}
        if job.get("mockup"):
            mockup(job["mockup"], nums).save(folder / "2_mockup.png")
        style_sheet(job["refs"]).save(folder / "3_style_reference.png")
        (folder / "prompt.txt").write_text(prop_prompt(job, pieces))
        doc = {"job": job["job"], "site": job["site"], "title": job["title"], "render_size": [W, H],
               "guide_px_per_cell": cell, "guide_px_per_native_px": round(cell / NATIVE, 4), "cell": NATIVE,
               "background": "#FF00FF", "cut": "every 8-connected blob to the box it overlaps most; majority 15-bit "
               "colour per native px at the box's scale; binary alpha; each ON frame realigned to its OFF (CS-L51)",
               "pieces": [{"n": i, "piece": p[0], "cells": [p[1], p[2]], "native": [p[1] * NATIVE, p[2] * NATIVE],
                           "box": b, "kind": p[3], "state": p[4] or None, "flag": p[5] or None,
                           **({"pair_of": pieces[i - 2][0]} if p[4] == "on" and i > 1 else {})}
                          for i, (p, b) in enumerate(zip(pieces, boxes), 1)]}
        # an ON piece pairs with the nearest OFF before it
        for rec in doc["pieces"]:
            if rec["state"] == "on":
                k = rec["n"] - 2
                while k >= 0 and doc["pieces"][k]["state"] != "off":
                    k -= 1
                rec["pair_of"] = doc["pieces"][k]["piece"]
        (folder / "layout.json").write_text(json.dumps(doc, indent=1) + "\n")
        files = ["1_layout_guide.png"] + (["2_mockup.png"] if job.get("mockup") else []) + ["3_style_reference.png"]
        (folder / "README.md").write_text(
            f"# {job['job']}: {job['title']} ({len(pieces)} pieces)\n\nSite {job['site']}. Drive job folder: `prompt.txt` "
            f"plus {', '.join(files)}. `layout.json` stays local (the cutter's table). Not submitted yet.\n\n"
            f"Submit (after the design sheets are approved): `python3 -I ~/temp/ff-game/tools/gdrive_jobs.py submit "
            f"{job['job']} ~/temp/ff-game/cs3_art_pack/jobs/{job['job']}`\n")
        index[job["job"]] = {"kind": "props", "pieces": len(pieces), "pairs": sum(1 for p in pieces if p[4] == "off")}
        print(job["job"], len(pieces), "cell", cell)
    gp = load_gen_pack()
    for t in TEX:
        folder = JOBS / t["job"]
        folder.mkdir(parents=True, exist_ok=True)
        pieces = tex_layout(gp, t)
        nums = {p[1]: p[0] for p in pieces}
        gp.guide(pieces, f"{t['job']}: layout guide").save(folder / "1_layout_guide.png")
        gp.mockup(t["water"], nums, f"{t['id']}: how the pieces lie").save(folder / "2_assembled_mockup.png")
        top, bot = ref_image(t["refs"][0]), ref_image(t["refs"][1])
        ref = Image.new("RGB", (W, H), MAG)
        for i, im in enumerate((top, bot)):
            sc = min((W - 40) / im.width, 480 / im.height)
            w, h = int(im.width * sc), int(im.height * sc)
            ref.paste(im.resize((w, h), Image.NEAREST), ((W - w) // 2, 20 + i * 512))
        ref.save(folder / "3_style_reference.png")
        (folder / "prompt.txt").write_text(tex_prompt(gp, t, pieces))
        recs = [{"n": n_, "piece": name, "material": f"cs3t_{t['id']}_{name}", "native": [x, y, w, h],
                 "guide": [gp.g(x), gp.g(y), gp.g(x + w) - gp.g(x), gp.g(y + h) - gp.g(y)], "size": [w, h],
                 "tiling": tiling, "role": role,
                 **({"cap": [0, 8], "foot": [88, 96], "repeat": 48, "one_row": [[0, 8], [56, 96]]} if name == "face" else {})}
                for n_, name, (x, y, w, h), tiling, role in pieces]
        doc = {"job": t["job"], "place": t["id"], "maps": t["maps"], "render_size": [W, H],
               "guide_px_per_native_px": gp.S, "cell": NATIVE, "water": t["water"], "ground2_char": t["g2_char"],
               "edges": t["edges"], "pieces": recs}
        (folder / "layout.json").write_text(json.dumps(doc, indent=1) + "\n")
        (folder / "README.md").write_text(
            f"# {t['job']}: the `{t['id']}` matched texture set ({len(pieces)} pieces)\n\nMaps: {t['maps']}. Drive job "
            "folder: `prompt.txt`, `1_layout_guide.png`, `2_assembled_mockup.png`, `3_style_reference.png`; "
            "`layout.json` stays local. Edges are made in code (L19). After the render: the seam check "
            "`python3 -I ~/temp/ff-game/cs2_texture_pack/tools/check_render.py` against this layout.json.\n\n"
            f"Submit (after approval): `python3 -I ~/temp/ff-game/tools/gdrive_jobs.py submit {t['job']} "
            f"~/temp/ff-game/cs3_art_pack/jobs/{t['job']}`\n")
        index[t["job"]] = {"kind": "textures", "pieces": len(pieces), "pairs": 0}
        print(t["job"], len(pieces))
    (OUT / "jobs.json").write_text(json.dumps(index, indent=1) + "\n")


if __name__ == "__main__":
    main()
