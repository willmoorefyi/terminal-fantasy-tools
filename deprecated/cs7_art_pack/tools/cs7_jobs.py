"""CS-7 (WIND, sites 22, 23, 24, 25, 27) art pack: the prop tranches and the matched texture sets (design sheets
~/temp/ff-game/cs7/design/, self-approved under the user's 2026-12-09 ruling). Read by gen_jobs.py.

A piece: (name, w_cells, h_cells, kind, state, flag, description); kinds icon / floor / wall / standing / lying /
overlay; an "on" piece follows its "off" piece. Tranches hold at most 10 pieces.
"""
from __future__ import annotations

from pathlib import Path

HOME = Path.home()
REPO = HOME / "personal/ff-game/.claude/worktrees/cs-7"
UA = REPO / "assets-src/gen/user_art"

ICON = ("A WORLD-MAP icon in the style of the attached landmark icons (seen from above at world scale, the same pixel "
        "scale and outline as those icons)")

PROP_JOBS = [
    {"job": "cs7-icons", "title": "the world-map landmark icons of the WIND region's new sites and one town prop",
     "site": "cs22-cs27",
     "palette": "the attached world icons' palette: moor greens and heather, grey stone, dark taiga greens, white-blue "
     "snow, rusted iron and old timber, blue sea",
     "refs": ["lm_square", "lm_wide", "cs6_icons"],
     "pieces": [
         ("cairn_mouth_n", 2, 2, "icon", "", "", ICON + ", on green moor grass: a low turf-grown burial mound with a "
          "stone-lined doorway (two upright stones and a lintel) opening at the front, a small pile of cairn stones on "
          "its crown, tufts of purple heather. The doorway is the dark gap in the bottom-left cell."),
         ("cairn_mouth_e", 2, 2, "icon", "", "", ICON + ", on green moor grass: a burial mound of the same kind with a "
          "tall leaning standing stone beside its stone doorway and a broken capstone lying in the grass. The doorway "
          "is the dark gap in the bottom-left cell."),
         ("cairn_mouth_s", 2, 2, "icon", "", "", ICON + ", on green moor grass: a burial mound of the same kind ringed "
          "by five small standing stones, its stone doorway dark. The doorway is the dark gap in the bottom-left cell."),
         ("cairn_mouth_w", 2, 2, "icon", "", "", ICON + ", on green moor grass: a burial mound of the same kind half "
          "sunk in a peat bog, black bog pools and rushes beside its stone doorway. The doorway is the dark gap in the "
          "bottom-left cell."),
         ("barrens_gate", 2, 2, "icon", "", "", ICON + ", on snowy taiga ground: a gateway arch made of two huge "
          "curved woolly-mammoth tusks planted in the snow, crossing at the top, a mammoth skull between them, a few "
          "dark pines beside. The way in is the bottom-left cell, under the arch."),
         ("vault_stair", 2, 2, "standing", "", "", "A TOWN prop (top-down 3/4 like a town object, the scale of the "
          "town props in the reference's bottom band): a stone stairway going DOWN NORTHWARD into the ground (its "
          "steps descend away from the viewer, into darkness at the top of the box), framed by two short white marble "
          "pillars carved with stars, a small brass armillary sphere on each pillar top. The way down is the steps in "
          "the bottom row."),
     ]},
    {"job": "cs7-icons-b", "title": "two more world-map landmark icons of the WIND region's new sites (on new isles)",
     "site": "cs23, cs25",
     "palette": "the attached world icons' palette: grey sea rock, rusted iron and old timber, black castle stone, blue sea",
     "refs": ["lm_square", "lm_wide", "cs6_icons"],
     "pieces": [
         ("windworks", 3, 3, "icon", "", "", ICON + ", on a rock islet in the sea: a derelict sky-dock, a tall tower of "
          "rusted iron girders and old timber decks with a long mooring gantry jutting out, three great wind-turbine "
          "wheels with broken sail blades on its sides, a torn wind-sock. The way in is a dark doorway at the tower's "
          "foot in the bottom-middle cell."),
         ("nocturne", 3, 3, "icon", "", "", ICON + ", on a dark rock isle: a ruined gothic castle of black-grey stone, "
          "two broken spires and a tall keep with one lit pale-blue window, a silver crescent-moon weathervane, "
          "crumbled walls. The way in is the dark arched gate in the bottom-middle cell."),
     ]},
    {"job": "cs7-cairn-pairs", "title": "the Cairnmoor Barrows (old peat-moor burial barrows of dry-stone and turf, "
     "their wards still holding): the ward levers, the ward lamps and the sealed capstone",
     "site": "cs22",
     "palette": "dark peat earth, grey dry-stone, lichen green, bone white, old bronze, cold green ghost-light",
     "refs": ["cs6_hrimfell_props", "cs2_barrow", "cs6_galleon_pairs"],
     "pieces": [
         ("ward_lever", 1, 2, "standing", "off", "CS22_WARD_E", "An ancient ward lever: a tall carved stone post with "
          "a bronze handle set in a slot, the handle UP; a dark unlit rune carved on the post."),
         ("ward_lever_on", 1, 2, "standing", "on", "CS22_WARD_E", "The same ward lever with the bronze handle pulled "
          "DOWN to the bottom of its slot and the rune glowing cold green."),
         ("ward_lamp", 1, 2, "standing", "off", "CS22_WARD_E", "A bronze ward lamp: a squat stone pillar with a bronze "
          "bowl on top, cold and dark, a little ash in the bowl."),
         ("ward_lamp_lit", 1, 2, "standing", "on", "CS22_WARD_E", "The same ward lamp with a cold green ghost-flame "
          "burning in the bowl."),
         ("capstone_shut", 2, 2, "lying", "off", "CS22_CAPSTONE", "A huge flat round capstone lying on the floor, "
          "seen from above, carved with a ring of runes, two iron pins driven through its rim on the left and right "
          "sides. It covers a stair down and clearly blocks it."),
         ("capstone_open", 2, 2, "lying", "on", "CS22_CAPSTONE", "The same spot with the capstone slid aside to the "
          "RIGHT half of the box (the same carved stone, half shown), the iron pins pulled out, and in the LEFT half "
          "of the box dark stone steps going down NORTHWARD into the ground (the steps descend away from the viewer)."),
         ("slab_shut", 1, 2, "wall", "", "", "A massive upright stone slab sealing a passage in a dry-stone wall, seen "
          "from the front, a bronze ward sigil in its middle; it fills its box edge to edge (it is laid over the wall "
          "face)."),
         ("ward_sigil", 1, 2, "wall", "", "", "A dry-stone wall seen from the front with a carved round ward sigil "
          "and two crossed bronze spears hung under it; it fills its box edge to edge (laid over the wall face)."),
     ]},
    {"job": "cs7-cairn-props", "title": "the Cairnmoor Barrows: the passage graves and the barrow thane's hall",
     "site": "cs22",
     "palette": "dark peat earth, grey dry-stone, lichen green, bone white, old bronze, faded red cloth",
     "refs": ["cs6_hrimfell_props", "cs2_barrow", "cs6_galleon_props"],
     "pieces": [
         ("burial_niche", 1, 2, "wall", "", "", "A burial niche in a dry-stone wall seen from the front: a dark recess "
          "holding a skull and long bones, a broken bronze bowl; it fills its box edge to edge (laid over the wall face)."),
         ("grave_slab", 1, 2, "lying", "", "", "A flat grave slab lying on the floor, seen from above, a carved spiral "
          "and a crossed sword on it, lichen in the cracks."),
         ("standing_stone", 1, 2, "standing", "", "", "A tall rough standing stone, grey with lichen, a faint carved "
          "spiral."),
         ("urn_heap", 1, 1, "standing", "", "", "Three clay burial urns, one cracked with grey ash spilling out."),
         ("bone_heap", 1, 1, "lying", "", "", "A low heap of old bones and a dented bronze helmet."),
         ("effigy_bier", 1, 2, "lying", "", "", "A stone bier with the carved effigy of an armoured warrior lying on "
          "it, hands on a sword, seen from above."),
         ("thane_throne", 2, 2, "standing", "", "", "The barrow thane's throne: a huge high-backed seat of stacked dry "
          "stone and bronze, a tattered red cloak over its arm, antlers on its back, skulls at its feet."),
         ("grave_goods", 2, 1, "standing", "", "", "A long heap of grave goods: a bronze shield, spears, a horn, "
          "small coins and a carved chest lid."),
         ("peat_cairn", 1, 1, "standing", "", "", "A small cairn of flat grey stones, a sprig of heather laid on top."),
         ("root_curtain", 1, 2, "wall", "", "", "Pale tree roots hanging down over a dry-stone wall like a curtain, "
          "seen from the front; it fills its box edge to edge (laid over the wall face)."),
     ]},
    {"job": "cs7-wind-pairs", "title": "the Windworks (a derelict sky-dock of rusted iron and old timber where "
     "Gaia's sky-ships once moored, its wind turbines still turning the swing bridges over the drop): the turbines, "
     "their levers and the bridge spans",
     "site": "cs23",
     "palette": "rusted iron and riveted plate, weathered grey timber, brass gauges, canvas sails, sky blue and white "
     "cloud",
     "refs": ["cs6_galleon_pairs", "cs5_storm_pairs", "cs3_mill"],
     "pieces": [
         ("turbine_lever", 1, 2, "standing", "off", "CS23_TURBINE_1", "A turbine brake lever: an iron post with a "
          "brass gauge and a long red-handled lever pushed FORWARD (to the left), a brake band clamped round a little "
          "drum at its foot."),
         ("turbine_lever_on", 1, 2, "standing", "on", "CS23_TURBINE_1", "The same brake lever pulled BACK (to the "
          "right), the brake band loose, the gauge needle swung to the far side."),
         ("turbine", 2, 2, "wall", "off", "CS23_TURBINE_1", "A great wind turbine wheel mounted on a riveted iron "
          "wall, seen from the front: six canvas-and-timber sail blades on an iron hub, STILL, one blade torn; it "
          "fills its box edge to edge (laid over the wall face, the iron wall round the wheel)."),
         ("turbine_on", 2, 2, "wall", "on", "CS23_TURBINE_1", "The same turbine wheel TURNING: the same blades at a "
          "different angle, pale curved motion streaks between them, the hub's gears showing a little spin."),
         ("bridge_ew", 1, 1, "floor", "", "", "A swing-bridge span seen from directly above: weathered grey timber "
          "planks running north-south between two rusted iron rails along its top and bottom edges, the planks "
          "reaching the left and right edges of the box so many tiles join into one long bridge running left to "
          "right. Fill the box; no magenta inside."),
         ("bridge_ns", 1, 1, "floor", "", "", "The same swing-bridge span turned a quarter: planks running east-west "
          "between iron rails along its left and right edges, the planks reaching the top and bottom of the box so "
          "tiles join into one long bridge running top to bottom. Fill the box; no magenta inside."),
         ("bridge_pivot", 1, 1, "floor", "", "", "The swing bridge's pivot seen from directly above: a round riveted "
          "iron turntable plate with a big central bolt and a toothed rim, set in timber decking. Fill the box; no "
          "magenta inside."),
         ("gear_wall", 2, 2, "wall", "", "", "A riveted iron wall seen from the front with two big interlocking toothed "
          "gear wheels, a drive belt and a brass pressure gauge; it fills its box edge to edge (laid over the wall "
          "face)."),
     ]},
    {"job": "cs7-wind-props", "title": "the Windworks: the dock decks, the gear hall and the foreman's loft",
     "site": "cs23",
     "palette": "rusted iron and riveted plate, weathered grey timber, brass, canvas, coiled rope, sky blue",
     "refs": ["cs6_galleon_props", "cs5_storm_props", "cs3_props"],
     "pieces": [
         ("mooring_winch", 1, 2, "standing", "", "", "A mooring winch: an iron drum on a stand wound with thick rope, "
          "a crank handle, a heavy hook hanging from it."),
         ("cargo_crates", 1, 1, "standing", "", "", "Two stacked wooden cargo crates bound with iron bands, a rope net "
          "over them."),
         ("signal_lamp", 1, 2, "standing", "", "", "A dock signal lamp on an iron pole: a brass lantern with a blue "
          "glass lens, unlit, a small wind-vane on top."),
         ("rope_coil", 1, 1, "lying", "", "", "A big coil of thick mooring rope lying on the deck."),
         ("steam_pipe", 1, 2, "wall", "", "", "Iron pipes and a valve wheel running down a riveted iron wall, seen from "
          "the front, a wisp of steam at a joint; it fills its box edge to edge (laid over the wall face)."),
         ("airship_wreck", 3, 2, "lying", "", "", "The broken hull of a small old sky-ship lying on its side on the "
          "deck: timber ribs, a torn canvas balloon draped over it, a snapped propeller."),
         ("golem_cradle", 2, 2, "standing", "", "", "An empty iron repair cradle for a giant machine: a tall frame of "
          "girders with hanging chains and hooks, spare iron plates and a huge wrench at its foot."),
         ("blueprint_table", 2, 1, "standing", "", "", "A drafting table with rolled and open blueprints of wind "
          "turbines (lines only, no letters), a brass compass and an oil lamp."),
         ("tool_rack", 1, 2, "wall", "", "", "A riveted iron wall seen from the front with a rack of big wrenches, "
          "hammers and spare gears; it fills its box edge to edge (laid over the wall face)."),
         ("wind_sock", 1, 2, "standing", "", "", "A tall pole with a striped orange-and-white wind-sock streaming to "
          "the left, its cloth torn."),
     ]},
    {"job": "cs7-vault-pairs", "title": "the Star Vaults (white-marble vaults under Lufenia's observatory, inlaid "
     "with silver stars, where the old astronomers kept their charts): the star plates, the star lens and the seal",
     "site": "cs24",
     "palette": "white and pale grey marble, deep night blue, silver and gold inlay, pale starlight",
     "refs": ["cs6_oasis_pairs", "cs5_storm_pairs", "lufenia_board"],
     "pieces": [
         ("plate_lantern", 1, 1, "floor", "off", "CS24_STAR_1", "A square floor plate of night-blue stone set in white "
          "marble, seen from directly above, inlaid with a small silver constellation shaped like a LANTERN (dots "
          "joined by thin lines), unlit. Fill the box; no magenta inside."),
         ("plate_lantern_lit", 1, 1, "floor", "on", "CS24_STAR_1", "The same plate with the lantern constellation's "
          "stars glowing bright white-gold."),
         ("plate_wheel", 1, 1, "floor", "off", "CS24_STAR_2", "The same kind of floor plate inlaid with a silver "
          "constellation shaped like a WHEEL (a ring of dots with spokes), unlit. Fill the box; no magenta inside."),
         ("plate_wheel_lit", 1, 1, "floor", "on", "CS24_STAR_2", "The same wheel plate, its stars glowing bright "
          "white-gold."),
         ("plate_crown", 1, 1, "floor", "off", "CS24_STAR_3", "The same kind of floor plate inlaid with a silver "
          "constellation shaped like a CROWN (three points over a bar), unlit. Fill the box; no magenta inside."),
         ("plate_crown_lit", 1, 1, "floor", "on", "CS24_STAR_3", "The same crown plate, its stars glowing bright "
          "white-gold."),
         ("plate_serpent", 1, 1, "floor", "", "", "The same kind of floor plate inlaid with a silver constellation "
          "shaped like a coiled SERPENT, unlit, a hairline crack across it. Fill the box; no magenta inside."),
         ("star_lens", 1, 2, "standing", "off", "CS24_LENS", "A great star lens on a brass stand: a round crystal lens "
          "as big as a shield in a gimbal ring, dull and dark, a brass crank on the stand."),
         ("star_lens_lit", 1, 2, "standing", "on", "CS24_LENS", "The same star lens shining: the crystal full of pale "
          "silver starlight with a soft white glow round its rim."),
         ("vault_seal", 2, 2, "wall", "", "", "A round sealed vault door of white marble and silver set in a marble "
          "wall, seen from the front, a ring of star glyphs round a closed eye-shaped boss; it fills its box edge to "
          "edge (laid over the wall face)."),
     ]},
    {"job": "cs7-vault-props", "title": "the Star Vaults: the chart rooms, the lens galleries and the deep eye's well",
     "site": "cs24",
     "palette": "white and pale grey marble, deep night blue, silver and gold, brass instruments, pale starlight",
     "refs": ["cs6_oasis_props", "cs5_storm_props", "lufenia_board"],
     "pieces": [
         ("orrery", 2, 2, "standing", "", "", "A great brass orrery on a marble plinth: nested rings and little "
          "planets on arms round a golden sun."),
         ("star_chart", 2, 2, "wall", "", "", "A marble wall seen from the front with a huge star chart painted on it: "
          "a night-blue disc of silver stars joined into constellations (a lantern, a wheel, a crown and a serpent), no "
          "letters; it fills its box edge to edge (laid over the wall face)."),
         ("stele", 1, 2, "standing", "", "", "A tall white marble stele carved with rows of small star glyphs (no "
          "letters), a silver star at its top."),
         ("telescope", 1, 2, "standing", "", "", "A long brass telescope on a wooden tripod, pointing up and to the "
          "left."),
         ("lens_case", 1, 1, "standing", "", "", "A small glass display case on a marble stand holding three crystal "
          "lenses on blue velvet."),
         ("astrolabe", 1, 1, "standing", "", "", "A brass astrolabe on a short marble pedestal."),
         ("scroll_shelf", 1, 2, "wall", "", "", "A marble wall seen from the front with a niche shelf full of rolled "
          "star charts; it fills its box edge to edge (laid over the wall face)."),
         ("eye_well", 2, 2, "lying", "", "", "A round well in a marble floor seen from above, its rim inlaid with "
          "silver, its depth pure black with a faint ring of eye-like light deep down."),
         ("broken_globe", 1, 1, "lying", "", "", "A smashed celestial globe of blue glass lying on the floor in "
          "pieces, silver stars on the shards."),
         ("star_brazier", 1, 2, "standing", "", "", "A tall silver brazier on a marble stem burning with a cold "
          "white-blue starlight flame."),
     ]},
    {"job": "cs7-noct-pairs", "title": "Castle Nocturne (a ruined gothic castle on a northern isle, black stone and "
     "faded red, lit only by moonlight through its high windows): the mirrors, the moonbeams and the moon doors",
     "site": "cs25",
     "palette": "black-grey castle stone, faded crimson and gold, tarnished silver, pale blue moonlight",
     "refs": ["cs6_galleon_pairs", "cs2_gloam", "cs6_hrimfell_pairs"],
     "pieces": [
         ("mirror", 1, 2, "standing", "off", "CS25_MIRROR_1", "A tall oval silver mirror in a black iron frame on a "
          "turning pivot stand, seen from the front-right, turned to face the viewer's LEFT; its glass pale and "
          "cold."),
         ("mirror_on", 1, 2, "standing", "on", "CS25_MIRROR_1", "The same mirror turned on its pivot to face the "
          "viewer's RIGHT, its glass shining with pale blue moonlight."),
         ("beam_ew", 1, 1, "overlay", "", "", "A shaft of pale blue moonlight lying across the floor, seen from above, "
          "running left to right: a soft band of light in a checker of pale blue and white pixels across the middle "
          "of the box, joining edge to edge left and right. Only the light is drawn: magenta above and below it."),
         ("beam_ns", 1, 1, "overlay", "", "", "The same shaft of moonlight running top to bottom across the middle of "
          "the box, joining edge to edge top and bottom. Only the light is drawn: magenta to its left and right."),
         ("moon_window", 1, 2, "wall", "", "", "A tall narrow gothic window in black castle stone, seen from the front, "
          "its broken leaded glass letting in pale blue moonlight; it fills its box edge to edge (laid over the wall "
          "face)."),
         ("moon_door", 1, 2, "wall", "off", "CS25_DOOR_1", "A narrow black iron door in a black castle wall seen from "
          "the front, a silver crescent moon on it with two dark round rune stones, one at each side of the moon; it "
          "fills its box edge to edge (laid over the wall face)."),
         ("moon_door_half", 1, 2, "wall", "on", "CS25_DOOR_1", "The same door with ONLY ITS LEFT rune stone glowing "
          "pale blue (the right one still dark)."),
         ("moon_door_lit", 1, 2, "wall", "on", "CS25_DOOR_1", "The same door with BOTH rune stones and the crescent "
          "moon glowing pale blue."),
         ("rune_light", 1, 1, "overlay", "", "", "A small round glow of pale blue moonlight on a stone floor, seen "
          "from above, where a beam ends: a soft dithered disc of pale blue and white pixels in the middle of the box. "
          "Only the light: magenta round it."),
     ]},
    {"job": "cs7-noct-props", "title": "Castle Nocturne: the halls, the gallery, the chapel and the countess's crypt",
     "site": "cs25",
     "palette": "black-grey castle stone, faded crimson and gold, tarnished silver, dark wood, pale blue moonlight",
     "refs": ["cs6_galleon_props", "cs2_gloam", "cs6_hrimfell_props"],
     "pieces": [
         ("coffin", 1, 2, "lying", "", "", "A black wooden coffin with a tarnished silver cross-and-moon on its lid, "
          "lying on the floor, seen from above."),
         ("candelabra", 1, 2, "standing", "", "", "A tall black iron candelabra with five dripping white candles, "
          "unlit."),
         ("portrait", 1, 2, "wall", "", "", "A castle wall of black stone seen from the front with a tall gilt-framed "
          "portrait of a pale noblewoman in crimson, the canvas slashed; it fills its box edge to edge (laid over the "
          "wall face)."),
         ("torn_banner", 1, 2, "wall", "", "", "A black stone wall seen from the front with a long torn crimson banner "
          "bearing a silver crescent moon and a bat; it fills its box edge to edge (laid over the wall face)."),
         ("fallen_chandelier", 2, 2, "lying", "", "", "A great iron chandelier fallen and crashed on the floor, bent "
          "arms, broken candles and scattered crystal drops."),
         ("blood_throne", 2, 2, "standing", "", "", "A tall gothic throne of black wood and crimson velvet, bat wings "
          "carved on its back, a silver moon at its crest."),
         ("knight_armour", 1, 2, "standing", "", "", "An empty suit of black plate armour on a stand, holding a long "
          "halberd, one gauntlet fallen."),
         ("pipe_organ", 2, 2, "wall", "", "", "A ruined chapel pipe organ against a black stone wall seen from the "
          "front: tall silver pipes, some bent, a keyboard with missing keys; it fills its box edge to edge (laid over "
          "the wall face)."),
         ("rose_altar", 2, 1, "standing", "", "", "A black marble chapel altar draped in a crimson cloth, dead black "
          "roses and a silver chalice on it."),
         ("book_heap", 1, 1, "lying", "", "", "A low heap of fallen old leather books and loose pages."),
     ]},
    {"job": "cs7-tusk", "title": "the Tusk Barrens (snowy taiga round a frozen lake where woolly mammoths graze, and "
     "the ice caves under it that end at a glacier's calving face): the thin ice, the rope and the bones",
     "site": "cs27",
     "palette": "white and pale blue snow, blue-black lake ice, dark pine green, bone ivory, brown hide, grey rock",
     "refs": ["cs6_hrimfell_props", "cs6_hrimfell_pairs", "cs4_frost"],
     "pieces": [
         ("thin_ice", 1, 1, "floor", "off", "CS27_CRACK_1", "Thin dark lake ice seen from directly above: clear "
          "blue-black ice with a few pale air bubbles and fine white hairline cracks. Fill the box; no magenta inside."),
         ("thin_ice_cracked", 1, 1, "floor", "on", "CS27_CRACK_1", "The same thin ice badly cracked: a star of wide "
          "white cracks from the middle, dark water showing in the widest crack."),
         ("crevasse", 1, 2, "standing", "off", "CS27_ROPE", "The lip of an ice crevasse in the snow seen from the "
          "front-above: a dark blue gash going DOWN NORTHWARD into the ice (away from the viewer), a broken wooden "
          "stake at its edge with a frayed rope end."),
         ("crevasse_rope", 1, 2, "standing", "on", "CS27_ROPE", "The same crevasse lip with a sound knotted rope "
          "ladder tied to a new stake, hanging down into the gash."),
         ("ice_ladder", 1, 2, "wall", "", "", "A blue ice wall seen from the front with a knotted rope ladder hanging "
          "down it from above, footholds cut in the ice; it fills its box edge to edge (laid over the wall face)."),
         ("mammoth_skull", 2, 1, "lying", "", "", "The great skull of a woolly mammoth lying in the snow, two long "
          "curved tusks, frost in its eye sockets."),
         ("frozen_mammoth", 2, 2, "lying", "", "", "A whole woolly mammoth frozen inside a block of clear blue ice, "
          "seen from above, its brown hair and tusks visible through the ice."),
         ("hide_tent", 2, 2, "standing", "", "", "A big hunter's tent of mammoth hides stretched over a frame of "
          "tusks and bones, snow on its roof, a dark door flap."),
         ("tusk_throne", 2, 2, "standing", "", "", "A huge throne built of mammoth tusks and bones lashed with hide, "
          "furs thrown over its seat, a giant's club leaning on it."),
         ("ice_column", 1, 2, "standing", "", "", "A tall jagged column of blue glacier ice with white frost and "
          "icicles."),
     ]},
]

NOTES = {
    "cs7-icons-b": "Both pieces are world-map art at the attached icons' scale (the town and landmark icons are their neighbours on the map: match their size and look). Each icon stands alone on magenta: draw only the landmark and its own rock, nothing of the sea or ground round it. Fill the box: an icon is as big as its box allows.",
    "cs7-icons": "Pieces 1-5 are world-map art at the attached icons' scale (the town and landmark icons are their "
    "neighbours on the map: match their size and look). Each icon stands alone on magenta (the game's own world ground "
    "shows round it): draw only the landmark itself and nothing of the ground round it. Fill the box: an icon is as "
    "big as its box allows. The four barrow mounds (1-4) are one family: the same stone and turf, each with its own "
    "detail. Piece 6 is a town prop at the scale of the town props in the reference's bottom band.",
    "cs7-cairn-pairs": "Each OFF / ON pair is one drawing that changes only as described: the lever's handle and rune; "
    "the lamp's flame; the capstone moved aside to show the steps.",
    "cs7-wind-pairs": "Each OFF / ON pair is one drawing that changes only as described: the lever's handle, brake "
    "and needle; the turbine's blade angle and motion streaks. The three bridge pieces are floor tiles that join edge "
    "to edge with each other.",
    "cs7-vault-pairs": "Each OFF / ON pair is one drawing that changes only by its glow: the plate's stars, the lens's "
    "light. The four star plates are one family: the same stone, frame and silver, only the constellation differs.",
    "cs7-noct-pairs": "The mirror OFF / ON pair is one drawing turned on its pivot. The three moon-door pieces are one "
    "drawing that changes only by which runes glow. The two beam pieces and the rune light are soft light only.",
    "cs7-tusk": "Each OFF / ON pair is one drawing that changes only as described: the ice's cracks; the rope ladder.",
}


def _f(path: Path, glob: str) -> Path:
    return next(iter(sorted(path.glob(glob))))


REFS = {
    "lm_square": (UA / "landmarks/ow_square.png", None),
    "lm_wide": (UA / "landmarks/ow_wide.png", None),
    "cs6_icons": (_f(UA / "cs6", "cs6-icons-*.png"), None),
    "cs6_galleon_pairs": (_f(UA / "cs6", "cs6-galleon-pairs-[0-9a-f]*.png"), None),
    "cs6_galleon_props": (_f(UA / "cs6", "cs6-galleon-props-*.png"), None),
    "cs6_hrimfell_pairs": (_f(UA / "cs6", "cs6-hrimfell-pairs-[0-9a-f]*.png"), None),
    "cs6_hrimfell_props": (_f(UA / "cs6", "cs6-hrimfell-props-*.png"), None),
    "cs6_oasis_pairs": (_f(UA / "cs6", "cs6-oasis-pairs-*.png"), None),
    "cs6_oasis_props": (_f(UA / "cs6", "cs6-oasis-props-*.png"), None),
    "cs5_storm_pairs": (_f(UA / "cs5", "cs5-storm-pairs-fix1-*.png"), None),
    "cs5_storm_props": (_f(UA / "cs5", "cs5-storm-props-*.png"), None),
    "cs4_frost": (_f(UA / "cs4", "cs4-frost-*.png"), None),
    "cs3_mill": (_f(UA / "cs3", "cs3-millrace-pairs-fix1-*.png"), None),
    "cs3_props": (_f(UA / "cs3", "cs3-earth-props-fix1-*.png"), None),
    "cs2_gloam": (UA / "cs2/s7_gloam_props.png", None),
    "cs2_barrow": (UA / "cs2/s2_barrow_pairs.png", None),
    "lufenia_board": (REPO / "docs/art/town_themes/lufenia/concept_luf3_board.png", None),
    "gaia_board": (REPO / "docs/art/town_themes/gaia/concept_gai_board.png", None),
    "tex_hrimfell": (UA / "cs6tex/cs6-tex-hrimfell.png", None),
    "tex_snowfield": (UA / "cs6tex/cs6-tex-snowfield.png", None),
    "tex_galleon": (UA / "cs6tex/cs6-tex-galleon.png", None),
    "tex_sandtomb": (UA / "cs6tex/cs6-tex-sandtomb.png", None),
    "tex_frost": (UA / "cs4tex/cs4-tex-frost.png", None),
    "tex_temple": (UA / "cs3tex/cs3-tex-temple.png", None),
    "tex_fen": (UA / "cs3tex/cs3-tex-fen.png", None),
}

TEX = [
    {"job": "cs7-tex-cairnmoor", "id": "cairnmoor", "title": "the Cairnmoor Barrows (old burial barrows dug into a "
     "peat moor: corbelled dry-stone passages and chambers under a turf roof, roots, bones, black bog water seeping in)",
     "maps": "wnd-cairnmoor-b1 .. -b3", "g2_char": "_",
     "palette": "Dark peat earth, grey dry-stone with lichen, pale roots, bone white, black bog water, a cold green "
     "tint in the shadows",
     "ceiling": "the turf-and-stone mound above seen from directly above: dark peat earth knitted with pale roots and "
                "flat capstones showing through, clearly darker than the floor, impassable",
     "face": "a corbelled dry-stone barrow wall seen from the front: flat grey slabs laid without mortar in rough "
             "courses (a course every 24 px), lichen and pale root threads in the joints, a big upright orthostat "
             "stone every 48 px (the repeat). The cap is the dark turf and roots hanging over the top; the foot is "
             "damp peat against the floor",
     "floor": "the barrow's floor of packed dark peat earth with small flat stones pressed in and a few pale roots",
     "g2": "the slab path", "g2_desc": "a path of worn flat grey paving slabs set in the peat, close to the earth "
     "floor in light",
     "water": "black peaty bog water seeping into a sunken pool, dark brown-black with faint red-brown glints and "
              "a few floating moss tufts; seamless both ways",
     "rubble": "a fallen heap of dry-stone slabs, a tangle of roots and turf, a scatter of bones and a skull",
     "edges": {"kerb": False, "soft": True, "foam": "glint"}, "refs": ["tex_hrimfell", "tex_fen"]},
    {"job": "cs7-tex-windworks", "id": "windworks", "title": "the Windworks (a derelict sky-dock high in the open "
     "air: decks of riveted iron plate and old timber on girders, machine houses of iron walls, and between the decks "
     "the open sky with clouds far below)",
     "maps": "wnd-windworks-1 .. -4", "g2_char": "_",
     "palette": "Rusted iron and riveted plate, weathered grey timber, brass, white cloud and pale sky blue",
     "ceiling": "the roofs of the machine houses seen from directly above: corrugated rusted iron roof sheets with "
                "rivet lines and a few vent hoods, clearly darker than the deck, impassable",
     "face": "a machine-house wall of riveted rusted iron plates seen from the front, a vertical girder with rivets "
             "every 48 px (the repeat), a horizontal seam every 24 px, oil streaks. The cap is the roof's eave edge "
             "continuing the ceiling; the foot is a riveted kick plate against the deck",
     "floor": "the dock deck: riveted iron deck plates with a diamond tread pattern, rust in the seams",
     "g2": "the timber decking", "g2_desc": "weathered grey timber deck boards running east-west with iron nail "
     "heads, close to the iron deck in light",
     "water": "the open sky seen far below through a gap in the decks: soft white and pale blue clouds drifting over "
              "a pale blue void, no ground in sight; seamless both ways",
     "rubble": "a heap of bent girders and rivets, a broken crate with spilled bolts, a coil of torn canvas",
     "edges": {"kerb": True, "soft": False, "foam": "glint"}, "refs": ["tex_galleon", "tex_temple"]},
    {"job": "cs7-tex-vaults", "id": "vaults", "title": "the Star Vaults (white-marble vaults deep under Lufenia's "
     "observatory, their floors inlaid with silver stars, still and cold)",
     "maps": "wnd-star-vaults-b1 .. -b3", "g2_char": "_",
     "palette": "White and pale grey marble, deep night blue, silver and a little gold inlay, pale starlight",
     "ceiling": "the solid rock above the vaults seen from directly above: dark blue-grey bedrock with white quartz "
                "veins like faint stars, clearly darker than the floor, impassable",
     "face": "a vault wall of large white marble blocks seen from the front, a fluted marble pilaster every 48 px (the "
             "repeat), a thin band of silver star inlay every 24 px. The cap is a carved marble cornice under the "
             "ceiling; the foot is a dark blue marble skirting against the floor",
     "floor": "a floor of large polished white marble squares with thin grey veins and small silver star inlays at "
              "the corners",
     "g2": "the night-blue paving", "g2_desc": "polished night-blue marble paving with a few tiny silver star "
     "inlays, a little darker than the white marble",
     "water": "a still black reflecting pool in a sunken basin, mirroring tiny white stars; seamless both ways",
     "rubble": "fallen white marble blocks, a broken fluted pillar drum, a heap of shattered blue glass",
     "edges": {"kerb": True, "soft": False, "foam": "glint"}, "refs": ["tex_sandtomb", "lufenia_board"]},
    {"job": "cs7-tex-nocturne", "id": "nocturne", "title": "Castle Nocturne (the halls of a ruined gothic castle: "
     "black-grey stone, worn crimson carpets, moonlight from high windows, dust and cobwebs)",
     "maps": "wnd-nocturne-1f .. -6f", "g2_char": "_",
     "palette": "Black-grey castle stone, faded crimson and gold, dark wood, tarnished silver, pale blue moonlight",
     "ceiling": "the castle's broken roof and upper walls seen from directly above: dark slate roof tiles and black "
                "stone wall tops with moss and a few fallen tiles, clearly darker than the floor, impassable",
     "face": "a gothic castle wall of dressed black-grey stone blocks seen from the front, a slender ribbed pillar "
             "every 48 px (the repeat), a course every 24 px, cobwebs in the corners. The cap is a carved stone "
             "cornice under the ceiling; the foot is a dark plinth against the floor",
     "floor": "a castle floor of worn dark grey flagstones in a diagonal pattern, dust in the joints",
     "g2": "the crimson carpet", "g2_desc": "a long faded crimson carpet with a worn gold border pattern running "
     "across it, threadbare in places; it lies beside the flagstones, so keep it close to them in light",
     "water": "a still dark moat of black-green water under the castle, a few pale moon glints and a drifting dead "
              "leaf; seamless both ways",
     "rubble": "fallen black stone blocks, a heap of broken slate tiles, a smashed wooden chair",
     "edges": {"kerb": True, "soft": False, "foam": "glint"}, "refs": ["tex_hrimfell", "tex_temple"]},
    {"job": "cs7-tex-barrens", "id": "barrens", "title": "the Tusk Barrens (an open snowy taiga plain round a frozen "
     "lake, dark pines on low ridges, the snow trampled by a mammoth herd)",
     "maps": "wnd-tusk-barrens", "g2_char": "_",
     "palette": "White and pale blue snow, dark pine green, grey rock, brown moss, blue-black lake ice",
     "ceiling": "dense dark snow-laden pine woods on the low ridges seen from directly above: a carpet of dark green "
                "pine crowns heavy with snow, impassable",
     "face": "a low bank of grey rock and frozen earth seen from the front, under the pines: rough rock in ledges (a "
             "ledge every 24 px) with snow on every ledge and pine roots, a dark boulder every 48 px (the repeat). "
             "The cap is snow-laden pine branches hanging over the bank, continuing the ceiling; the foot is a "
             "snow drift against the floor",
     "floor": "trampled snow over the taiga, with patches of brown moss and grass showing through and a few big "
              "round mammoth footprints",
     "g2": "the lake ice", "g2_desc": "the frozen lake's thick white-blue ice dusted with snow, wind-polished, a few "
     "white cracks; close to the snow in light",
     "water": "open black lake water in a hole in the ice, dark blue-black with slow ripples and a few floating ice "
              "chips; seamless both ways",
     "rubble": "a snow-covered boulder, a heap of mammoth bones, a fallen frozen pine branch",
     "edges": {"kerb": False, "soft": True, "foam": "glint"}, "refs": ["tex_snowfield", "tex_frost"]},
]
