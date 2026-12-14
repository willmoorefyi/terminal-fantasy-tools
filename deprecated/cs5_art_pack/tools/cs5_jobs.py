"""CS-5 (ORDEAL, sites 16-18) art pack: the prop tranches and the matched texture sets (design sheets
~/temp/ff-game/cs5/design/, self-approved under the user's 2026-12-09 ruling). Read by gen_jobs.py.

A piece: (name, w_cells, h_cells, kind, state, flag, description); kinds icon / floor / wall / standing / lying /
overlay; an "on" piece follows its "off" piece. Tranches hold at most 10 pieces.
"""
from __future__ import annotations

from pathlib import Path

HOME = Path.home()
REPO = HOME / "personal/ff-game/.claude/worktrees/cs-5"
UA = REPO / "assets-src/gen/user_art"

ICON = ("A WORLD-MAP icon in the style of the attached landmark icons (seen from above at world scale, the same pixel "
        "scale and outline as those icons)")

PROP_JOBS = [
    {"job": "cs5-icons", "title": "two world-map landmark icons for the ORDEAL region's new sites", "site": "cs16-cs17",
     "palette": "the attached world icons' palette: dark sea-grey rock, white surf, pale storm-blue, heath green, "
     "straw-brown nest sticks",
     "refs": ["lm_tall", "lm_square", "cs4_icons"],
     "pieces": [
         ("stormspire", 2, 3, "icon", "", "", ICON + ", standing alone in the sea: a tall narrow SEA STACK of dark "
          "grey rock rising out of white surf, a slim ruined stone spire built onto its top with tall open louvred "
          "windows, a lightning rod on its pointed roof and a small dark storm cloud curling round the top with a "
          "white zigzag spark. A carved arched door at the stack's foot, bottom-middle (the way in), a strip of "
          "rock ledge in front of it. It must read as a storm tower on a rock pillar, as tall as its box allows."),
         ("roc_eyrie", 2, 2, "icon", "", "", ICON + ", set in a grey mountain face: a wide dark cave mouth high in "
          "the rock, a huge untidy nest of sticks and bones spilling out over its lip, two enormous brown feathers "
          "stuck in the sticks. The way in is the bottom-right cell (a rough rock step up to the mouth). It must read "
          "as a giant bird's eyrie, not a plain cave."),
     ]},
    {"job": "cs5-storm-pairs", "title": "The Stormspire (a storm-callers' spire on a sea stack, the wind howling through "
     "its louvres): the louvres, the wind wheels (OFF / ON pairs), the gust marks and the callers' notices",
     "site": "cs16",
     "palette": "dark wet sea-grey stone, weathered pale oak, verdigris bronze, storm blue and white wind",
     "refs": ["cs4_keel_pairs", "cs4_ember_pairs", "lm_tall"],
     "pieces": [
         ("louvre_open", 2, 2, "wall", "off", "CS16_CALM_*",
          "In a grey stone tower wall, seen from the front: a tall window fitted with big wooden LOUVRE slats turned "
          "OPEN (the slats edge-on, dark storm sky between them), pale blue-white wind streaks blasting in through it."),
         ("louvre_shut", 2, 2, "wall", "on", "CS16_CALM_*",
          "The same window with the louvre slats turned SHUT (flat, overlapping, a closed wooden screen), no wind."),
         ("wheel_open", 1, 2, "standing", "off", "CS16_CALM_*",
          "A verdigris bronze wind wheel on a stone pedestal: a spoked wheel on top with a chain running up out of "
          "the picture, a dial plate under it with an open-louvre mark on the LEFT and a shut-louvre mark on the "
          "RIGHT, its pointer on the LEFT mark."),
         ("wheel_shut", 1, 2, "standing", "on", "CS16_CALM_*", "The same wheel, its pointer turned to the RIGHT mark."),
         ("gust_east", 1, 1, "overlay", "", "", "Seen from above on a stone floor: a strong gust of wind drawn as "
          "three or four pale blue-white streaks running left to right with small curled tips and a clear chevron "
          "pointing RIGHT (east). Every pixel is wind or magenta (it is laid over the floor)."),
         ("gust_south", 1, 1, "overlay", "", "", "The same gust streaks running top to bottom with the chevron "
          "pointing DOWN (south)."),
         ("callers_tablet", 1, 2, "standing", "", "", "A grey stone tablet on a plinth carved with pictures: a window, "
          "a curl of wind and a little figure blown along, then the window shut and the figure standing (no letters)."),
         ("wind_bells", 1, 2, "standing", "", "", "A tall bronze post with a crossbar hung with many small verdigris "
          "wind bells and white ribbons, all blown sideways."),
     ]},
    {"job": "cs5-storm-props", "title": "The Stormspire: the storm altar, the summoners' circle and the spire's things",
     "site": "cs16", "palette": "dark sea-grey stone, verdigris bronze, pale oak, storm blue, white lightning",
     "refs": ["cs4_ember_props", "cs4_keel_props", "cs2_gloam"],
     "pieces": [
         ("storm_altar", 3, 2, "standing", "", "", "A wide stone storm altar on a stepped dais: a great bronze ring "
          "standing on it with a crackling ball of white-blue lightning held in its middle, chains to the floor."),
         ("summoning_circle", 3, 3, "floor", "", "", "Seen from above: a summoners' circle inlaid in a stone floor, "
          "a bronze ring with wind and lightning signs round it and a spiral in the middle, faint blue glow in its "
          "grooves. Magenta outside the circle's rim."),
         ("lightning_rod", 1, 2, "standing", "", "", "A tall iron lightning rod on a stone block, its tip scorched "
          "black, a coil of copper wire wound round its foot."),
         ("glider_wreck", 2, 2, "lying", "", "", "The wreck of an aeronaut's glider crashed on a stone floor: torn "
          "canvas wings on a broken pale-wood frame, a brass compass in the wreck."),
         ("summoner_remains", 2, 1, "lying", "", "", "The skeleton of a storm-caller in a ragged blue robe lying on the "
          "floor, a bronze rod with a lightning-shaped head by its hand."),
         ("weathervane", 1, 2, "standing", "", "", "A tall bronze weathervane on a post: a rooster on an arrow over a "
          "cross of four arms, bent by the wind."),
         ("storm_banner", 1, 2, "standing", "", "", "A pole with a long tattered blue banner with a white lightning "
          "sign, streaming sideways in the wind."),
         ("cracked_column", 1, 2, "standing", "", "", "A broken grey stone column, the top snapped off, ivy and sea "
          "salt crust on it."),
         ("feather_nest", 1, 1, "lying", "", "", "A small nest of sticks and white sea-bird feathers in a corner, two "
          "pale eggs."),
         ("wind_harp", 1, 2, "standing", "", "", "A tall aeolian wind harp: a pale oak frame strung with long thin "
          "strings, ribbons tied on it."),
     ]},
    {"job": "cs5-eyrie-pairs", "title": "The Roc's Eyrie (a giant bird's nest cave high in a mountain): the cracked "
     "nest floor (OFF / ON pair), the root ladder, the landing heap and the warnings", "site": "cs17",
     "palette": "grey mountain rock, straw and dark-brown nest sticks, pale bone, white feathers, a little moss",
     "refs": ["cs4_mistwood", "cs3_props", "lm_square"],
     "pieces": [
         ("nest_crack", 1, 1, "floor", "off", "CS17_CRACK_*",
          "Seen from above: a square patch of a giant nest's floor of woven sticks and old bones, with a thin dark "
          "split running across the sticks (it looks weak). It must tile seamlessly with plain woven nest sticks."),
         ("nest_split", 1, 1, "floor", "on", "CS17_CRACK_*",
          "The same patch after someone stepped on it: the split torn WIDE open, sticks snapped and bent down, a dark "
          "hole showing in the middle, a few twigs falling."),
         ("root_ladder", 1, 2, "wall", "", "", "On a grey rock cave wall, seen from the front: a thick tangle of old "
          "tree roots hanging down the rock, knotted into handholds like a ladder."),
         ("stick_heap", 2, 2, "lying", "", "", "A big soft heap of fallen nest sticks, straw, moss and feathers on a "
          "cave floor, a hollow in its top (where something fell in)."),
         ("warning_post", 1, 2, "standing", "", "", "A beastmaster's warning post: a crooked staff driven into the "
          "floor with a bird skull on top and a hanging wooden plate painted with a foot stepping on sticks and a "
          "falling figure (pictures only, no letters)."),
         ("druid_cairn", 1, 2, "standing", "", "", "A druid's cairn of flat grey stones piled high, moss and a little "
          "sprig of mistletoe on top, a carved oak leaf on its biggest stone."),
     ]},
    {"job": "cs5-eyrie-props", "title": "The Roc's Eyrie: the great nest, the hunter's remains and the bones",
     "site": "cs17", "palette": "grey mountain rock, straw and dark-brown sticks, pale bone, white and brown feathers",
     "refs": ["cs4_mistwood", "cs3_props", "cs2_webwood"],
     "pieces": [
         ("great_nest_rim", 3, 2, "lying", "", "", "A part of the rim of a giant nest: a high wall of woven branches, "
          "sticks and bones curving round, feathers caught in it."),
         ("egg_clutch", 1, 1, "lying", "", "", "Three huge speckled cream eggs in a hollow of straw."),
         ("roc_feather", 2, 1, "lying", "", "", "One enormous brown-and-white roc feather lying on the floor."),
         ("bone_pile", 1, 1, "lying", "", "", "A pile of picked-clean bones: ribs, a horned skull, a hoof."),
         ("wyvern_skull", 2, 1, "lying", "", "", "The huge long skull of a wyvern with curved horns and teeth, half "
          "buried in sticks."),
         ("beastmaster_remains", 2, 1, "lying", "", "", "The skeleton of a beastmaster in a torn fur cloak, a coiled "
          "leather whip and a broken spear beside it."),
         ("perch_branch", 2, 2, "standing", "", "", "A great dead tree branch rising out of the rock floor, bare and "
          "grey, scratched by huge talons."),
         ("moss_rock", 1, 1, "standing", "", "", "A round grey boulder half covered in green moss, white bird "
          "droppings on its top."),
     ]},
    {"job": "cs5-hut", "title": "The Hermit's Hut (a driftwood-and-whale-rib fisher hermit's hut on a lonely islet): "
     "its fittings", "site": "cs18",
     "palette": "grey-silver driftwood, pale whale bone, tarred rope, faded sail canvas, warm firelight",
     "refs": ["cs4_glen_props", "cs4_keel_props", "lm_square"],
     "pieces": [
         ("hut_hearth", 2, 2, "standing", "", "", "A round hearth of sea stones with a small fire, an iron pot on a "
          "tripod over it, a smoke hole above."),
         ("rib_arch", 2, 2, "standing", "", "", "A tall arch made of two curved whale ribs lashed together at the top "
          "with tarred rope, a little shell charm hanging from it."),
         ("net_wall", 2, 1, "wall", "", "", "On a driftwood plank wall, seen from the front: an old fishing net hung "
          "in loops with cork floats and a few shells caught in it."),
         ("rod_rack", 1, 2, "wall", "", "", "On a driftwood plank wall: a rack of long fishing rods and a gaff hook."),
         ("fish_barrel", 1, 1, "standing", "", "", "A small barrel of salted fish, a fish tail sticking out, salt "
          "crusted on its staves."),
         ("scroll_desk", 2, 1, "lying", "", "", "A low driftwood desk heaped with rolled scrolls, an inkpot and a "
          "half-carved fishing float."),
         ("ninja_shrine", 1, 2, "standing", "", "", "A small black lacquered shrine box on a stand, its doors open, a "
          "rolled scroll tied with red cord and a single shuriken inside, a tiny oil lamp before it."),
         ("drying_line", 2, 1, "wall", "", "", "On a driftwood plank wall: a line of small fish and seaweed hung up "
          "to dry."),
         ("sail_hammock", 2, 1, "lying", "", "", "A hermit's bed: a patched old sail canvas slung low on driftwood "
          "posts, a rolled blanket on it."),
     ]},
]

# CS-5 fix (sites:walk L20, 2026-12-09): the hero stands in front of a wheel's foot to turn it, so the change must show
# in the wheel's TOP cell too (the first render changed only the dial pointer on the pedestal)
PROP_JOBS.append(
    {"job": "cs5-storm-pairs-fix1", "title": "The Stormspire's wind wheel, OFF / ON, redrawn so the wheel itself "
     "shows its state", "site": "cs16",
     "palette": "dark wet sea-grey stone, weathered pale oak, verdigris bronze, storm blue and white wind",
     "refs": ["cs5_storm_pairs", "cs4_keel_pairs"],
     "pieces": [
         ("wheel_open", 1, 2, "standing", "off", "CS16_LOUVRE_*",
          "Exactly the wind wheel of the attached style reference (a verdigris bronze spoked wheel on top of a stone "
          "pedestal, a chain running up out of the picture, a dial plate under the wheel), in its OPEN state: the "
          "wheel's chain hangs SLACK in a loose loop, a small pale-blue pennant on the wheel's top spoke flutters "
          "to the LEFT, and the dial pointer is on the LEFT mark."),
         ("wheel_shut", 1, 2, "standing", "on", "CS16_LOUVRE_*",
          "The very same wheel in its SHUT state: the wheel turned a quarter round, the chain pulled TAUT and "
          "straight up, a bright RED iron locking bar clamped across the wheel's spokes, the pennant gone, the dial "
          "pointer on the RIGHT mark. The change must be easy to see in the TOP cell (the wheel), not only on the "
          "pedestal."),
     ]})

NOTES = {
    "cs5-icons": "Each icon is world-map art at the attached icons' scale (the tall lighthouse and towers are the "
    "sea stack's neighbours on the map: match their size and look; the cave mouths match the eyrie). Like them, each "
    "icon stands alone on magenta (the game's own world ground and sea show round it); a little of its own ground at "
    "its foot (a ledge, a rock step, surf) is fine. Fill the box: an icon is as big as its box allows.",
    "cs5-storm-pairs": "The two louvre pieces are identical but for the slats and the wind; the two wheel pieces are "
    "identical but for the pointer. The gust marks are DECALS laid over the game's own stone floor: magenta round "
    "the streaks.",
    "cs5-storm-pairs-fix1": "Both wheels are the same drawing, same size and position; only the chain, the pennant, "
    "the red locking bar and the pointer change. Match the attached reference's wheel exactly in style and size.",
    "cs5-storm-props": "The summoners' circle is a DECAL laid over the game's stone floor: magenta outside its rim.",
    "cs5-eyrie-pairs": "The two nest-floor pieces are identical but for the split; both fill their whole box (they are "
    "floor tiles of woven sticks, no magenta).",
}


def _f(path: Path, glob: str) -> Path:
    return next(iter(sorted(path.glob(glob))))


REFS = {
    "lm_square": (UA / "landmarks/ow_square.png", None),
    "lm_tall": (UA / "landmarks/ow_tall_a.png", None),
    "lm_wide": (UA / "landmarks/ow_wide.png", None),
    "cs4_icons": (_f(UA / "cs4", "cs4-icons-*.png"), None),
    "cs5_storm_pairs": (_f(UA / "cs5", "cs5-storm-pairs-*.png"), None),
    "cs4_keel_pairs": (_f(UA / "cs4", "cs4-keel-pairs-*.png"), None),
    "cs4_keel_props": (_f(UA / "cs4", "cs4-keel-props-*.png"), None),
    "cs4_ember_pairs": (_f(UA / "cs4", "cs4-ember-pairs-*.png"), None),
    "cs4_ember_props": (_f(UA / "cs4", "cs4-ember-props-*.png"), None),
    "cs4_mistwood": (_f(UA / "cs4", "cs4-mistwood-*.png"), None),
    "cs4_glen_props": (_f(UA / "cs4", "cs4-glen-props-*.png"), None),
    "cs3_props": (_f(UA / "cs3", "cs3-earth-props-fix1-*.png"), None),
    "cs2_gloam": (UA / "cs2/s7_gloam_props.png", None),
    "cs2_webwood": (UA / "cs2/s6_webwood_props.png", None),
    "tex_ember": (UA / "cs4tex/cs4-tex-ember.png", None),
    "tex_keel": (UA / "cs4tex/cs4-tex-keel.png", None),
    "tex_cavern": (HOME / "temp/ff-game/cs2_texture_pack/renders/06_cavern.png", None),
    "tex_glen": (UA / "cs4tex/cs4-tex-glen.png", None),
}

TEX = [
    {"job": "cs5-tex-storm", "id": "storm", "title": "the Stormspire (a ruined storm-callers' spire built on a sea "
     "stack, wind-scoured stone halls open to the storm)", "maps": "ord-stormspire-1 .. -4", "water": True,
     "g2_char": "_",
     "palette": "Dark wet sea-grey stone, verdigris bronze, salt-white crust, storm blue, white foam far below",
     "ceiling": "the spire's roof and the rock above seen from directly above: dark grey slate and rough stone with "
                "salt crust and a few gull feathers, clearly darker than the floor",
     "face": "a wall of big dressed sea-grey stone blocks in courses (a course every 24 px), wet and streaked with "
             "salt, a band of verdigris bronze studs along one course. The cap is a carved cornice in shadow; the "
             "foot is a line of salt and grit against the floor",
     "floor": "worn grey stone flagstones, wet, salt crust in the joints",
     "g2": "the open ledge", "g2_desc": "rough natural sea-stack rock, pitted and lichen-spotted, a little paler and "
     "greener than the flagstones (a broken-out ledge on the open side of the spire)",
     "water": "the open air over the sea far below seen through a fallen floor: deep blue-grey sea with white foam "
              "streaks and drifting cloud wisps; seamless both ways",
     "rubble": "fallen stone blocks, a broken louvre slat, a heap of salt-crusted gravel",
     "edges": {"kerb": True, "soft": False, "foam": "glint"}, "refs": ["tex_ember", "lm_tall"]},
    {"job": "cs5-tex-eyrie", "id": "eyrie", "title": "the Roc's Eyrie (caves high in a mountain where giant birds "
     "nest, floors of woven sticks over deep caverns)", "maps": "ord-roc-eyrie-b1, -b2", "water": True,
     "g2_char": "_",
     "palette": "Grey mountain rock, straw-gold and dark-brown sticks, pale bone, white feathers, green moss",
     "ceiling": "the mountain rock seen from directly above: rough grey rock with cracks, tufts of grass and moss, "
                "impassable, darker than the floor",
     "face": "a cave wall of rough grey mountain rock in broken vertical slabs, white streaks of bird droppings, "
             "roots poking out, a ledge every 24 px. The cap is the rock edge continuing the ceiling; the foot is "
             "loose grit and feathers against the floor",
     "floor": "the cave floor: grey rock worn smooth, grit, a few small feathers and bone chips",
     "g2": "the woven nest floor", "g2_desc": "a floor of thick woven nest sticks and straw lashed tight, pale bone "
     "and feathers caught in it, walkable, warm straw-brown beside the grey rock",
     "water": "a deep dark chasm in the rock: black depths with faint grey ledges and a few drifting feathers far "
              "below; seamless both ways",
     "rubble": "fallen rocks, a heap of broken sticks, a cracked egg shell",
     "edges": {"kerb": False, "soft": True, "foam": "glint"}, "refs": ["tex_cavern", "tex_glen"]},
]
