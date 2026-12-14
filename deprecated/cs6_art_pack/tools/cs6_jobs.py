"""CS-6 (WATER, sites 19, 20, 21, 26) art pack: the prop tranches and the matched texture sets (design sheets
~/temp/ff-game/cs6/design/, self-approved under the user's 2026-12-09 ruling). Read by gen_jobs.py.

A piece: (name, w_cells, h_cells, kind, state, flag, description); kinds icon / floor / wall / standing / lying /
overlay; an "on" piece follows its "off" piece. Tranches hold at most 10 pieces.
"""
from __future__ import annotations

from pathlib import Path

HOME = Path.home()
REPO = HOME / "personal/ff-game/.claude/worktrees/cs-6"
UA = REPO / "assets-src/gen/user_art"

ICON = ("A WORLD-MAP icon in the style of the attached landmark icons (seen from above at world scale, the same pixel "
        "scale and outline as those icons)")

PROP_JOBS = [
    {"job": "cs6-icons", "title": "three world-map landmark icons for the WATER region's new sites and one town prop",
     "site": "cs19-cs26",
     "palette": "the attached world icons' palette: dark taiga greens, pale desert sand, grey sea cliffs and blue "
     "water, white-blue snow",
     "refs": ["lm_square", "lm_wide", "cs4_icons"],
     "pieces": [
         ("oasis_ruin", 2, 2, "icon", "", "", ICON + ", on pale desert sand: the broken sandstone gateway of a lost "
          "desert city, two leaning pillars and a cracked lintel, two small date palms beside it and a glint of "
          "water at their feet. The way in is the dark gap between the pillars in the bottom-left cell. Clearly a "
          "ruin, not a tent: no cloth."),
         ("lagoon_cleft", 2, 2, "icon", "", "", ICON + ", on a grey sea-cliff headland by dark forest: a narrow "
          "dark cleft splitting the cliff top to bottom, a thin silver gleam of hidden water deep inside it, gulls' "
          "white specks on the rocks. The way in is the bottom-left cell, the foot of the cleft."),
         ("hrimfell_cairn", 2, 2, "icon", "", "", ICON + ", on white-blue snow: a tall old cairn of piled grey stones "
          "with a carved standing stone on top, a giant's broken spear thrust in the snow beside it, and a faint line "
          "of smaller cairns leading away into a white haze at the top right. The way in is the bottom-right cell."),
         ("diving_bell", 1, 2, "standing", "", "", "A TOWN prop (top-down 3/4 like a town object): a brass diving "
          "bell with round glass portholes hanging by a chain from a timber hoist frame with a crank wheel, standing "
          "on a stone dock walkway (the bell hangs over the water's edge)."),
     ]},
    {"job": "cs6-galleon-pairs", "title": "The Drowned Galleon (an old warship wedged in a drowned sea cave, its decks "
     "half flooded, the crew's bilge pumps still working): the pump valves and sea-cocks (OFF / ON pairs) and its "
     "fittings", "site": "cs19",
     "palette": "dark wet ship oak, green verdigris brass and copper, black iron, barnacles, sea green and blue water",
     "refs": ["cs4_keel_pairs", "cs4_keel_props", "cs3_mill"],
     "pieces": [
         ("pump_wheel_a", 1, 2, "standing", "off", "CS19_PUMP_*",
          "A ship's bilge-pump valve on an iron pipe stand on a wet deck: a big verdigris brass hand-wheel on top, a "
          "dial plate under it with two marks (a fore mark and an aft mark), the pointer on the LEFT mark, barnacles "
          "on the stand. Thick pipes go down into the deck."),
         ("pump_wheel_b", 1, 2, "standing", "on", "CS19_PUMP_*",
          "The same valve, the pointer turned to the RIGHT mark."),
         ("sea_cock_open", 1, 2, "wall", "off", "CS19_PUMP_*",
          "On a ship's curved oak hull wall, seen from the front: a round brass sea-cock port near the floor with its "
          "flap OPEN, a thick gush of green seawater pouring out of it onto the deck, spray and foam where it lands."),
         ("sea_cock_shut", 1, 2, "wall", "on", "CS19_PUMP_*",
          "The same port with its brass flap SHUT and dogged down, dry, only a few drips under it."),
         ("pump_plate", 1, 2, "standing", "", "", "A brass plate on a post, engraved with a plan of two ship's holds "
          "and arrows of water running from one to the other (pictures only, no letters)."),
         ("hull_breach", 2, 2, "wall", "", "", "On a ship's hull wall, seen from the front: a great hole stove in "
          "through the planks and ribs, splintered ends, the dark-blue sea cave beyond, kelp hanging through."),
         ("bulkhead_jammed", 2, 2, "lying", "", "", "A ship's bulkhead door torn off its hinges and jammed across a "
          "passage with a fallen beam and a heap of broken barrels, barnacled. It must clearly block the way."),
         ("ship_lantern", 1, 2, "wall", "", "", "On a ship's hull wall: a brass ship's lantern on a hook, its glass "
          "green with age, a cold blue-green phosphor glow inside it."),
     ]},
    {"job": "cs6-galleon-props", "title": "The Drowned Galleon: the captain's cabin, the gun deck and the drowned crew",
     "site": "cs19", "palette": "dark wet ship oak, verdigris brass, black iron, barnacles, red coral, sea green",
     "refs": ["cs4_keel_props", "cs4_keel_pairs", "cs2_gloam"],
     "pieces": [
         ("figurehead", 2, 2, "lying", "", "", "A ship's carved figurehead of a crowned mermaid, broken off and lying "
          "on its side on the deck, flaking gold paint, barnacles."),
         ("gun_carriage", 2, 1, "lying", "", "", "A black iron ship's cannon on a wooden carriage, rusted, a heap of "
          "cannonballs beside it."),
         ("ship_wheel", 1, 2, "standing", "", "", "A big wooden ship's helm wheel on its stand, a few spokes broken, "
          "kelp tangled on it."),
         ("captains_desk", 2, 1, "lying", "", "", "A captain's heavy oak desk, a sea chart and a brass sextant on it, "
          "a candle stub, seen from above."),
         ("drowned_sailor", 2, 1, "lying", "", "", "The skeleton of a sailor in a rotted striped shirt lying on the "
          "deck, a cutlass by its hand, a crab on its ribs."),
         ("coral_growth", 1, 1, "lying", "", "", "A clump of red and orange coral and pale anemones grown over a "
          "broken plank."),
         ("cargo_barrels", 1, 1, "lying", "", "", "Two barnacled ship's barrels lashed together with rope."),
         ("ship_anchor", 1, 2, "standing", "", "", "A great black iron anchor stood up against a post, its chain "
          "coiled at its foot."),
         ("hammocks_wet", 2, 1, "wall", "", "", "On a ship's hull wall: two sodden, torn canvas hammocks slung from "
          "hooks, dripping."),
         ("kelp_curtain", 1, 2, "standing", "", "", "A tall curtain of dark green kelp hanging from a beam to the "
          "deck, swaying."),
     ]},
    {"job": "cs6-oasis-pairs", "title": "The Lost Oasis (a sand-buried desert city round a palm oasis, its doorways "
     "shimmering with mirage): the well windlass, the mirage and true doorways, and the sun shutter (OFF / ON pairs)",
     "site": "cs20",
     "palette": "warm pale sandstone, sun-bleached ochre and gold, palm greens, a little turquoise glaze, hot white "
     "light",
     "refs": ["cs4_keel_pairs", "cs3_props", "lm_square"],
     "pieces": [
         ("windlass_down", 2, 2, "standing", "off", "CS20_MIRAGE",
          "An old round stone well with a wooden windlass over it, the rope wound OUT and the bucket down out of "
          "sight in the well, a dry stone trough beside it."),
         ("windlass_up", 2, 2, "standing", "on", "CS20_MIRAGE",
          "The same well, the rope wound IN, a full bucket hanging at the top dripping, the trough beside it full of "
          "clear cool water."),
         ("mirage_door", 1, 2, "wall", "off", "CS20_MIRAGE",
          "In a sandstone ruin wall face, seen from the front: an arched doorway that is a MIRAGE: a dark opening "
          "whose edges ripple and waver with heat shimmer, wavy pale lines across it, a faint false glimmer of water "
          "inside. It must look not quite real."),
         ("mirage_gone", 1, 2, "wall", "on", "CS20_MIRAGE",
          "The same place on the wall with the mirage gone: plain solid sandstone blocks, a faint arch-shaped stain "
          "where the false doorway seemed to be, no opening."),
         ("true_door_hidden", 1, 2, "wall", "off", "CS20_MIRAGE",
          "In a sandstone ruin wall face: plain weathered sandstone blocks with a faint carved sun disc, drifted sand "
          "at its foot (it looks like solid wall)."),
         ("true_door_open", 1, 2, "wall", "on", "CS20_MIRAGE",
          "The same wall with a REAL square doorway open in it, the carved sun disc on its lintel, steps going down "
          "into cool darkness inside."),
         ("sun_shutter_shut", 1, 2, "wall", "off", "CS20_SHUTTER",
          "In a sandstone tomb wall face: a bronze sun-shutter set high in the wall, its slats SHUT, a bronze pull "
          "ring on a chain hanging beside it."),
         ("sun_shutter_open", 1, 2, "wall", "on", "CS20_SHUTTER",
          "The same shutter with its slats OPEN, a bright beam of white sunlight slanting down from it onto the "
          "floor, dust glittering in it, the ring pulled down."),
     ]},
    {"job": "cs6-oasis-props", "title": "The Lost Oasis: the palms, the ruined city and the tombs below it", "site": "cs20",
     "palette": "warm pale sandstone, ochre, gold leaf, turquoise faience, palm greens, dark tomb shadows",
     "refs": ["cs3_props", "cs4_keel_props", "cs2_gloam"],
     "pieces": [
         ("date_palm", 2, 3, "standing", "", "", "A tall date palm, a slim ringed trunk and a crown of long green "
          "fronds, clusters of dates."),
         ("broken_obelisk", 1, 2, "standing", "", "", "A sandstone obelisk snapped off halfway, carved with sun "
          "discs and birds (no letters), sand drifted round its foot."),
         ("sphinx_statue", 2, 2, "standing", "", "", "A small crouching sphinx statue of sandstone on a plinth, a "
          "lion's body and a woman's head with a cracked headdress, worn by sand."),
         ("sarcophagus", 1, 2, "lying", "", "", "A painted stone sarcophagus lying on the floor, its lid carved as a "
          "sleeping king with folded arms, gold and turquoise paint flaking."),
         ("canopic_urns", 1, 1, "lying", "", "", "Three small stone jars with carved animal-head lids in a row."),
         ("caravan_bones", 2, 1, "lying", "", "", "The bleached bones of a camel and its rider half buried in sand, "
          "a torn saddle bag and a water skin."),
         ("sundial", 1, 1, "standing", "", "", "A round stone sundial on a short pedestal, its gnomon throwing a "
          "shadow."),
         ("fallen_column", 2, 1, "lying", "", "", "A fallen sandstone column lying in pieces, a carved capital at one "
          "end."),
         ("scroll_niche", 1, 2, "wall", "", "", "In a sandstone tomb wall: a deep niche holding rolled papyrus "
          "scrolls and a small gold idol."),
     ]},
    {"job": "cs6-lagoon", "title": "The Hidden Lagoon (a sea lagoon inside cliffs whose tide flats come and go, its "
     "sea caves and the sahagin's coral shrine): its tide marks, rock pools and shrine things", "site": "cs21",
     "palette": "grey and dark green sea-cliff rock, wet dark sand, sea greens and blues, white foam, pink and orange "
     "coral, pearl white",
     "refs": ["cs2_cove", "cs3_mire", "cs4_frost"],
     "pieces": [
         ("tide_post", 1, 2, "standing", "", "", "A tall weathered tide post of grey driftwood standing on wet "
          "sand, painted with white and dark bands up its length, barnacles at its foot, seaweed caught on it."),
         ("rock_pool", 1, 1, "lying", "", "", "Seen from above: a small round rock pool in a flat rock, a starfish "
          "and a sea urchin in its clear water."),
         ("beached_skiff", 2, 1, "lying", "", "", "A small wooden rowing skiff lying on its side on the sand, a "
          "broken oar, nets in it."),
         ("sahagin_idol", 1, 2, "standing", "", "", "A crude idol of a fish-man carved from a green stone pillar, "
          "shells pressed into it, a kelp garland."),
         ("shell_heap", 1, 1, "lying", "", "", "A heap of opened oyster and clam shells, a few pearls glinting."),
         ("net_rack", 2, 2, "standing", "", "", "A driftwood frame with an old fishing net hung to dry on it, cork "
          "floats, a glass float."),
         ("pearl_altar", 3, 2, "standing", "", "", "A wide coral-stone altar on a stepped dais, a giant open clam "
          "on it holding a glowing pearl, pink coral growing up its sides."),
         ("coral_pillar", 1, 2, "standing", "", "", "A pillar of pink and white branching coral grown into a column "
          "shape, small shells on it."),
         ("giant_clam", 1, 1, "lying", "", "", "A giant clam half open on the floor, a dull pearl inside."),
         ("kelp_rocks", 1, 1, "lying", "", "", "Wet black rocks draped with dark green kelp and bladderwrack."),
     ]},
    {"job": "cs6-hrimfell-pairs", "title": "Hrimfell (the frozen hall-fort of the frost giants on a whiteout "
     "snowfield): the fire braziers and the ice-sealed doors (OFF / ON) and the snowfield's cairns", "site": "cs26",
     "palette": "dark old timber, grey stone, black iron, white-blue snow and ice, warm orange fire",
     "refs": ["cs4_frost", "cs4_ember_pairs", "cs2_barrow"],
     "pieces": [
         ("brazier_cold", 1, 2, "standing", "off", "CS26_FLAME",
          "A tall black iron giant's brazier on three clawed legs, its bowl full of dead grey ash and frost, COLD, "
          "no fire, frost on its rim."),
         ("brazier_lit", 1, 2, "standing", "on", "CS26_FLAME",
          "The same brazier BURNING: a tall bright orange fire in its bowl, sparks, the frost on its rim melted."),
         ("ice_seal", 1, 2, "wall", "off", "CS26_FLAME",
          "In a grey stone wall face, seen from the front: a doorway filled solid with a thick block of clear blue "
          "glacier ice, frost-white edges, a dark shape of the passage behind it. It must clearly block the door."),
         ("ice_seal_wide", 2, 2, "wall", "off", "CS26_FLAME",
          "The same, a doorway two cells wide filled with one great block of clear blue ice, icicles over it."),
         ("cairn_guide", 1, 2, "standing", "", "", "A man-high cairn of piled grey stones with a flat stone on top, "
          "snow on its ledges, a red rag tied to a stick on top (a waymarker in a blizzard)."),
         ("cairn_fallen", 1, 1, "lying", "", "", "A knocked-down cairn: a low scatter of grey stones in the snow."),
         ("snow_drift", 1, 1, "overlay", "", "", "A bank of thick blowing white whiteout snow filling the whole box: "
          "rolling clumps drawn as hard-edged pixel clusters with a checker dither on their thin parts (no soft "
          "transparency: every pixel is snow or magenta). SEAMLESS both ways (it tiles over the snowfield)."),
         ("runestone", 1, 2, "standing", "", "", "A tall grey runestone carved with a flame and three doors in a row "
          "(pictures only, no letters), frost in its grooves."),
     ]},
    {"job": "cs6-hrimfell-props", "title": "Hrimfell: the frost giants' mead hall, its weapons and the jarl's barrow",
     "site": "cs26", "palette": "dark old timber, grey stone, black iron, bronze, white-blue ice and snow, red banners",
     "refs": ["cs4_frost", "cs2_barrow", "cs4_ember_props"],
     "pieces": [
         ("giant_throne", 3, 2, "standing", "", "", "A huge frost giant's throne of black timber and grey stone on a "
          "dais, white bear furs over it, an iron crown hung on its back, frost everywhere."),
         ("long_table", 3, 1, "lying", "", "", "A giant's long mead-hall table of rough timber, huge drinking horns "
          "and a cracked iron cauldron on it, frozen spilt mead."),
         ("giant_weapons", 2, 2, "wall", "", "", "On a grey stone wall: a rack of giant-sized weapons, a great axe, a "
          "spear as long as a tree and a round shield, rimed with frost."),
         ("giant_skull", 2, 1, "lying", "", "", "The huge skull of a fallen giant, a broken horned helm on it, half "
          "under snow."),
         ("frozen_banner", 1, 2, "wall", "", "", "On a grey stone wall: a long red war banner with a white wolf's head, "
          "stiff with ice, its hem torn."),
         ("mead_barrels", 1, 1, "lying", "", "", "Two giant iron-banded barrels, one stove in, frozen mead."),
         ("bear_pelt", 2, 1, "lying", "", "", "A huge white bear pelt rug on the floor, its head with open jaws."),
         ("barrow_bier", 3, 2, "lying", "", "", "A stone bier in a barrow with a giant's grave goods round it: a "
          "bronze helm, a horn, an iron sword laid on it, frost on everything."),
         ("ice_pillar_carved", 1, 2, "standing", "", "", "A square pillar of grey stone carved with interlaced "
          "serpents, wrapped in clear blue ice to halfway."),
     ]},
    # fix round 1 (the self-review of 2026-12-09): the valve pair read the same; the ice seals had no melted state
    {"job": "cs6-galleon-pairs-fix1", "title": "The Drowned Galleon's bilge-pump valve (an OFF / ON pair redrawn so the "
     "two states read apart at a glance)", "site": "cs19",
     "palette": "dark wet ship oak, green verdigris brass and copper, black iron, barnacles, a red and a green lamp",
     "refs": ["cs6_galleon_pairs", "cs4_keel_pairs"],
     "notes": "The two valves are one drawing; only the lever, the pointer and the lamp change, and they must read "
     "apart from a distance.",
     "pieces": [
         ("pump_wheel_a", 1, 2, "standing", "off", "CS19_PUMP_*",
          "A ship's bilge-pump valve on an iron pipe stand on a wet deck: a verdigris brass hand-wheel on top, a "
          "long brass lever arm sticking out to the LEFT and pointing down, a big round glass lamp on the stand glowing "
          "RED, barnacles on the stand, thick pipes going down into the deck."),
         ("pump_wheel_b", 1, 2, "standing", "on", "CS19_PUMP_*",
          "The same valve with the lever arm swung over to the RIGHT and pointing up, and the lamp glowing bright "
          "GREEN."),
     ]},
    {"job": "cs6-hrimfell-pairs-fix1", "title": "Hrimfell's ice-sealed doors, MELTED (the ON state of the two ice "
     "seals: the doorway open while a brazier burns)", "site": "cs26",
     "palette": "grey stone, black iron, white-blue snow, dark passage, meltwater",
     "refs": ["cs6_hrimfell_pairs", "cs4_frost"],
     "notes": "Draw each melted doorway as the very same stone wall and arch as the sealed doorway in the attached "
     "reference sheet (first row, pieces 3 and 4), with the ice gone.",
     "pieces": [
         ("ice_seal_melted", 1, 2, "wall", "on", "CS26_FLAME",
          "In a grey stone wall face, seen from the front: the same stone arch as the ice-sealed door, but the ice has "
          "MELTED away: an open dark passage through the doorway, a few thin icicle stubs dripping at the arch, a "
          "small puddle of meltwater on the threshold."),
         ("ice_seal_wide_melted", 2, 2, "wall", "on", "CS26_FLAME",
          "The same, the two-cell-wide arch with its great ice block MELTED away: an open dark passage, dripping "
          "icicle stubs, a meltwater puddle across the threshold."),
     ]},
]

NOTES = {
    "cs6-icons": "Pieces 1-3 are world-map art at the attached icons' scale (the caravan tent and the town icons are "
    "their neighbours on the map: match their size and look). Like them, each icon stands alone on magenta (the game's "
    "own world ground shows round it); a little of its own ground at its foot (a sand drift, a rock shelf, a snow "
    "apron) is fine. Fill the box: an icon is as big as its box allows. Piece 4 is a town prop, drawn at the scale of "
    "the town props in the reference's bottom band.",
    "cs6-galleon-pairs": "The two valve pieces are identical but for the pointer; the two sea-cock pieces are identical "
    "but for the flap and the water.",
    "cs6-oasis-pairs": "Each OFF / ON pair is one drawing that changes only as described: the windlass's rope, bucket "
    "and trough; the mirage doorway against the same wall without it; the hidden wall against the same wall with the "
    "real doorway; the shutter's slats and its beam. The three doorway pieces sit in the same sandstone wall, so their "
    "stones and colours match exactly.",
    "cs6-lagoon": "Everything stands alone on magenta.",
    "cs6-hrimfell-pairs": "The cold and the lit brazier are one drawing that changes only by the fire. The two ice seals "
    "are laid over the game's own stone wall face: draw the wall round the ice too, matching across both. The snow "
    "drift fills its box and tiles both ways; everything else stands alone on magenta.",
}


def _f(path: Path, glob: str) -> Path:
    return next(iter(sorted(path.glob(glob))))


REFS = {
    "lm_square": (UA / "landmarks/ow_square.png", None),
    "lm_wide": (UA / "landmarks/ow_wide.png", None),
    "cs4_icons": (_f(UA / "cs4", "cs4-icons-*.png"), None),
    "cs6_galleon_pairs": (HOME / "temp/ff-game/cs6_art_pack/renders/cs6-galleon-pairs/cs6-galleon-pairs-d25a2bfc486c.png", None),
    "cs6_hrimfell_pairs": (HOME / "temp/ff-game/cs6_art_pack/renders/cs6-hrimfell-pairs/cs6-hrimfell-pairs-ea1eafe3e1c7.png", None),
    "cs4_keel_pairs": (_f(UA / "cs4", "cs4-keel-pairs-*.png"), None),
    "cs4_keel_props": (_f(UA / "cs4", "cs4-keel-props-*.png"), None),
    "cs4_frost": (_f(UA / "cs4", "cs4-frost-*.png"), None),
    "cs4_ember_pairs": (_f(UA / "cs4", "cs4-ember-pairs-*.png"), None),
    "cs4_ember_props": (_f(UA / "cs4", "cs4-ember-props-*.png"), None),
    "cs3_mill": (_f(UA / "cs3", "cs3-millrace-pairs-fix1-*.png"), None),
    "cs3_props": (_f(UA / "cs3", "cs3-earth-props-fix1-*.png"), None),
    "cs3_mire": (_f(UA / "cs3", "cs3-mire-fix1-*.png"), None),
    "cs2_gloam": (UA / "cs2/s7_gloam_props.png", None),
    "cs2_barrow": (UA / "cs2/s2_barrow_pairs.png", None),
    "cs2_cove": (UA / "cs2/r3_grotto_raft.png", None),
    "onrac_board": (REPO / "docs/art/town_themes/onrac/concept_onr_board.png", None),
    "tex_keel": (UA / "cs4tex/cs4-tex-keel.png", None),
    "tex_frost": (UA / "cs4tex/cs4-tex-frost.png", None),
    "tex_glen": (UA / "cs4tex/cs4-tex-glen.png", None),
    "tex_ember": (UA / "cs4tex/cs4-tex-ember.png", None),
    "tex_temple": (UA / "cs3tex/cs3-tex-temple.png", None),
    "tex_fen": (UA / "cs3tex/cs3-tex-fen.png", None),
    "tex_mine": (UA / "cs3tex/cs3-tex-mine.png", None),
}

TEX = [
    {"job": "cs6-tex-galleon", "id": "galleon", "title": "the Drowned Galleon (the inside of an old wooden warship "
     "wedged in a drowned sea cave, its decks wet and barnacled, some holds flooded with seawater)",
     "maps": "wat-galleon-1 .. -4", "g2_char": "_",
     "palette": "Dark wet ship oak, green verdigris brass, black iron, barnacles and weed, sea greens and deep blues",
     "ceiling": "the deck above seen from directly above: dark wet oak deck planks running east-west with green "
                "verdigris nail heads and a heavy beam every 48 px, patches of barnacles, clearly darker than the floor",
     "face": "the curved inside of the ship's hull: broad dark oak planks running left to right, an iron-banded rib "
             "standing up every 48 px (the repeat), barnacles and green weed in the lower course, wet sheen. The cap "
             "is the deck beam's shadow under the ceiling; the foot is a line of wet weed against the floor",
     "floor": "the ship's deck: wet dark oak planks running east-west, verdigris nail heads, puddles in the joints",
     "g2": "the weed-grown planks", "g2_desc": "the same oak planks grown over with thin green weed and small "
     "barnacles (the bottom of a hold the sea has just drained from)",
     "water": "seawater flooding a ship's hold: dark green-blue water with slow rippling light lines and a few "
              "floating splinters; seamless both ways",
     "rubble": "a broken barrel, a heap of splintered planks with weed, a coil of rotted rope",
     "edges": {"kerb": False, "soft": True, "foam": "glint"}, "refs": ["tex_keel", "onrac_board"]},
    {"job": "cs6-tex-oasis", "id": "oasis", "title": "the Lost Oasis (an open-air desert oasis among the half-buried "
     "streets of a lost sandstone city, ringed by high dunes and cliffs)", "maps": "wat-lost-oasis", "g2_char": "_",
     "palette": "Warm pale sand, sun-bleached sandstone, ochre shadows, palm greens, turquoise water, hot light",
     "ceiling": "the top of the high dunes and sandstone bluffs seen from directly above: rippled pale sand crests "
                "with darker ochre wind-scoured rock showing through, impassable",
     "face": "a sandstone bluff and ruined city wall seen from the front: big weathered sandstone blocks in courses "
             "(a course every 24 px), sand drifted in the joints, an occasional carved band. The cap is the "
             "dune's lip spilling over the wall's top; the foot is a sand drift against the floor",
     "floor": "the desert floor: soft pale sand with fine wind ripples and a few small pebbles",
     "g2": "the old paving", "g2_desc": "worn square sandstone paving stones of a lost street, sand in the joints, "
     "a little paler and flatter than the sand",
     "water": "a still clear oasis pool, turquoise over pale sand, a few lily leaves and bright glints; no waves",
     "rubble": "a fallen carved block, a broken urn half buried in sand, a heap of palm fronds",
     "edges": {"kerb": True, "soft": False, "foam": "glint"}, "refs": ["tex_temple", "tex_keel"]},
    {"job": "cs6-tex-sandtomb", "id": "sandtomb", "title": "the tombs under the Lost Oasis (cool painted sandstone "
     "halls and burial passages buried under the desert)", "maps": "wat-lost-oasis-ruin-b1, -b2, -vault",
     "g2_char": "_",
     "palette": "Cool shadowed sandstone, faded painted ochre, red and turquoise, gold leaf, black tomb shadows",
     "ceiling": "the solid sandstone rock above the tombs seen from directly above: coarse dark ochre rock with drifts "
                "of sand in its cracks, darker than the floor",
     "face": "a tomb wall of fitted sandstone blocks painted with a faded band of turquoise and red sun discs and "
             "lotus flowers (no letters), the band repeating every 48 px, the lower course plain. The cap is a carved "
             "cornice in shadow; the foot is a little drifted sand against the floor",
     "floor": "large flat sandstone floor slabs, cool and dusty, fine cracks",
     "g2": "the drifted sand", "g2_desc": "a thin layer of pale sand blown over the slabs, the slab joints faintly "
     "showing through (close to the floor in light)",
     "water": "loose pale sand pouring and sifting in a sunken channel like a slow river, rippled in folds; seamless "
              "both ways",
     "rubble": "fallen ceiling blocks, a broken burial jar, a heap of linen wrappings and bones",
     "edges": {"kerb": False, "soft": True}, "refs": ["tex_temple", "tex_mine"]},
    {"job": "cs6-tex-lagoon", "id": "lagoon", "title": "the Hidden Lagoon (a sea lagoon enclosed by high grey sea "
     "cliffs, with a shingle beach and wide tide flats the sea covers and uncovers)", "maps": "wat-lagoon",
     "g2_char": "_",
     "palette": "Grey and green-grey sea-cliff rock, dark wet sand, pale shingle, sea greens and blues, white foam",
     "ceiling": "the cliff tops seen from directly above: grey rock ledges with tufts of sea grass and thrift, white "
                "gull marks, impassable",
     "face": "a grey sea cliff seen from the front: rough layered rock in near-horizontal strata (a stratum every 24 "
             "px), dark wet streaks, barnacles and a band of green weed low down. The cap is the cliff edge with sea "
             "grass continuing the ceiling; the foot is wet rock against the floor",
     "floor": "the beach: pale grey shingle and coarse sand with small shells",
     "g2": "the tide flats", "g2_desc": "smooth dark wet sand with ripple marks and a few worm casts and shallow "
     "puddles, shining a little (the sea's floor uncovered at low tide), close to the shingle in light",
     "water": "the lagoon's clear sea water, green over the shallows and blue in the deep, slow swell lines, a few "
              "bright glints; seamless both ways",
     "rubble": "a heap of driftwood, a fallen rock with limpets, a tangle of kelp and rope",
     "edges": {"kerb": False, "soft": True, "foam": "surf"}, "refs": ["tex_fen", "tex_glen"]},
    {"job": "cs6-tex-coral", "id": "coral", "title": "the Coral Shrine (the sahagin's shrine grown from coral and "
     "shell inside a sea cave, pools of sea water in its floor)", "maps": "wat-lagoon-shrine", "g2_char": "_",
     "palette": "Pink, white and orange coral, pearl and mother-of-pearl, sea greens, deep blue shadows",
     "ceiling": "the cave rock above seen from directly above: dark blue-grey rock grown over with pale coral and "
                "shells, impassable",
     "face": "a wall grown of branching pink and white coral and stacked shells over dark rock, a band of pearl-white "
             "shell inlay every 48 px, small anemones low down. The cap is coral overhang continuing the ceiling; "
             "the foot is a line of pale shell grit against the floor",
     "floor": "a floor of flat pale coral-stone slabs inlaid with shell, wet",
     "g2": "the shell grit", "g2_desc": "a path of crushed white and pink shell grit, a little paler than the slabs",
     "water": "a clear blue sea pool over pale coral, glowing blue-green light lines, small fish shapes; seamless "
              "both ways",
     "rubble": "broken coral branches, a heap of empty shells, a cracked giant clam",
     "edges": {"kerb": True, "soft": False, "foam": "glint"}, "refs": ["tex_glen", "tex_frost"]},
    {"job": "cs6-tex-snowfield", "id": "snowfield", "title": "the Hrimfell snowfield (an open high snowfield in a "
     "whiteout, with rocks and ice ridges, crossed by a line of waymark cairns)",
     "maps": "wat-hrimfell-approach", "g2_char": "_",
     "palette": "White and pale blue snow, blue-grey rock, deep blue shadows, a little grey haze",
     "ceiling": "high snow-covered rock ridges seen from directly above: wind-sculpted snow crests with blue shadows "
                "and dark rock showing through, impassable",
     "face": "a low cliff of blue-grey rock and old ice seen from the front, crusted with snow on every ledge (a ledge "
             "every 24 px), icicles. The cap is a snow cornice continuing the ceiling; the foot is a snow drift "
             "against the floor",
     "floor": "deep soft wind-packed snow with faint blowing streaks and blue shadow hollows",
     "g2": "the cairn path", "g2_desc": "a faint trodden path through the snow, packed and a little greyer, a few "
     "stones showing, close to the snow in light",
     "water": "a frozen tarn: dark blue ice with white cracks and a dusting of snow; seamless both ways",
     "rubble": "a snow-covered boulder, a broken cairn stone heap, a frozen dead shrub",
     "edges": {"kerb": False, "soft": True, "foam": "glint"}, "refs": ["tex_frost", "tex_fen"]},
    {"job": "cs6-tex-hrimfell", "id": "hrimfell", "title": "Hrimfell (the frost giants' hall-fort: a mead hall of "
     "huge dark timbers on grey stone footings, frozen inside, frost on everything)",
     "maps": "wat-hrimfell-1 .. -3", "g2_char": "_",
     "palette": "Dark old timber, grey stone, black iron, white frost and pale blue ice, a little red",
     "ceiling": "the hall's frozen roof seen from directly above: huge dark timber roof beams and boards under a crust "
                "of snow and frost, impassable",
     "face": "a giant's hall wall seen from the front: grey stone footing below and huge vertical dark timber planks "
             "above with carved interlaced bands, a timber post every 48 px (the repeat), frost along every joint. The "
             "cap is a carved beam end under the roof; the foot is the stone footing against the floor",
     "floor": "a floor of huge worn grey flagstones with frost in the joints",
     "g2": "the timber boards", "g2_desc": "broad dark timber floor boards of the hall's dais, frosted, close to the "
     "flagstones in light",
     "water": "a sheet of thick blue-green ice over black water in a sunken pit, white cracks and frozen bubbles; "
              "seamless both ways",
     "rubble": "a heap of split firewood under snow, a fallen carved beam end, a broken giant shield",
     "edges": {"kerb": True, "soft": False, "foam": "glint"}, "refs": ["tex_frost", "tex_ember"]},
]
