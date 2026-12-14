"""CS-4 (FIRE, sites 12-15) art pack: the prop tranches and the matched texture sets (design sheets
~/temp/ff-game/cs4/design/, self-approved under the user's 2026-12-09 ruling). Read by gen_jobs.py.

A piece: (name, w_cells, h_cells, kind, state, flag, description); kinds icon / floor / wall / standing / lying /
overlay; an "on" piece follows its "off" piece. Tranches hold at most 10 pieces.
"""
from __future__ import annotations

from pathlib import Path

HOME = Path.home()
REPO = HOME / "personal/ff-game/.claude/worktrees/cs-4"
UA = REPO / "assets-src/gen/user_art"

ICON = ("A WORLD-MAP icon in the style of the attached landmark icons (seen from above at world scale, the same pixel "
        "scale and outline as those icons)")

PROP_JOBS = [
    {"job": "cs4-icons", "title": "four world-map landmark icons for the FIRE region's new sites", "site": "cs12-cs15",
     "palette": "the attached world icons' palette: warm desert sand, dark green forest, black-red basalt, white-blue "
     "snow and glacier ice",
     "refs": ["lm_square", "lm_wide", "cs3_icons"],
     "pieces": [
         ("sand_keel", 3, 2, "icon", "", "", ICON + ", standing in a drift of pale desert sand: the broken STERN of a wrecked "
          "wooden-and-brass sky ship sticking up out of a dune at a tilt, riveted plates, a smashed stern window, and "
          "one long curved keel rib arching out of the sand beside it. Sand spills from a dark breach in the hull at "
          "the bottom right corner (the way in). Clearly a different wreck from a plain buried hull: tall stern, rib."),
         ("mistwood_gap", 2, 2, "icon", "", "", ICON + ", on a patch of dark forest floor: a knot of very old dark "
          "trees with grey mist hanging between their trunks and a narrow gap at the bottom-middle (the way in), a "
          "small woodcutter's marker post standing at the gap. It must read as an eerie misty wood, not a plain forest."),
         ("ember_shrine", 2, 2, "icon", "", "", ICON + ", on a shelf of black-brown volcanic rock: a tall "
          "doorway cut into a basalt cliff, square-cut jambs, a carved flame on its lintel, an orange glow inside the "
          "dark door, a thin trickle of lava running from beside it. The door is the bottom row."),
         ("frost_shrine", 2, 2, "icon", "", "", ICON + ", on an apron of white-blue snow: a tall pointed "
          "portal carved into a glacier face, pale blue ice, two squat frost-rimed stone posts either side of it, "
          "icicles over the arch, a dark-blue inside. The door is the bottom row."),
     ]},
    {"job": "cs4-keel-pairs", "title": "The Sand-Keel (a wrecked sky ship full of ballast sand): the ballast valves, "
     "the hopper chutes (OFF / ON pairs) and the ship's notices", "site": "cs12",
     "palette": "old dark ship oak, tarnished brass, iron rivets, warm pale-ochre desert sand",
     "refs": ["cs3_mill", "cs3_props", "lm_wide"],
     "pieces": [
         ("valve_fore", 1, 2, "standing", "off", "CS12_VALVE_*",
          "A brass ballast valve on a squat iron pipe stand on a ship's deck: a big brass hand-wheel on top, a "
          "painted dial plate under it with two marks (a left mark and a right mark), the brass pointer on the LEFT "
          "mark. Thick pipes go down into the deck."),
         ("valve_aft", 1, 2, "standing", "on", "CS12_VALVE_*",
          "The same valve, the pointer turned to the RIGHT mark."),
         ("chute_pouring", 1, 2, "wall", "off", "CS12_VALVE_*",
          "On a ship's curved wooden hull wall, seen from the front: the square brass mouth of a ballast hopper "
          "chute near the top, a thick stream of pale-ochre SAND pouring out of it straight down to the floor, a "
          "small heap where it lands."),
         ("chute_dry", 1, 2, "wall", "on", "CS12_VALVE_*",
          "The same chute mouth, dry and dark: no sand falling, only a few grains on its lip."),
         ("ballast_board", 1, 2, "standing", "", "", "A ship's painted notice board on a post: a white-painted board "
          "with a small plan of two holds and arrows, a brass bell hanging under it (no letters)."),
         ("bulkhead_burst", 2, 2, "lying", "", "", "A ship's bulkhead doorway stove in and choked: broken oak planks "
          "and a fallen beam heaped across the opening, sand spilling through the gaps. It must clearly block the way."),
         ("engineer_slate", 1, 2, "standing", "", "", "A slate board on an easel by a pipe: chalk diagrams of a pipe "
          "and a hold, a chalk arrow (no letters)."),
         ("porthole_shaft", 1, 2, "wall", "", "", "On a curved ship hull wall: a round brass porthole with cracked "
          "glass, a shaft of hot desert light falling through it and lighting the dust."),
     ]},
    {"job": "cs4-keel-props", "title": "The Sand-Keel: the engine room, the antlion's funnel and the ship's fittings",
     "site": "cs12", "palette": "old dark ship oak, tarnished brass and copper, iron, warm pale-ochre desert sand",
     "refs": ["cs3_props", "cs3_mill", "cs2_gloam"],
     "pieces": [
         ("boiler_coil", 2, 2, "standing", "", "", "A ship's copper steam boiler on iron feet, dented, with a "
          "glowing-red coil of heating wire wound round a brass core on its front (the prize: it must stand out)."),
         ("antlion_funnel", 3, 3, "floor", "", "", "Seen from above: a deep round funnel pit dug in loose pale sand, "
          "its slopes ringed with ripples, darker toward the bottom, a few bones and a broken plank sliding in, "
          "a pair of dark jaw tips just showing at the very bottom. Magenta outside the funnel's round rim."),
         ("deck_cannon", 2, 1, "lying", "", "", "A small brass deck cannon on a wooden carriage, lying on its side, "
          "half buried in sand."),
         ("cargo_crates", 1, 1, "lying", "", "", "Two stacked wooden cargo crates with rope handles, sand drifted "
          "against them."),
         ("hammock_row", 2, 1, "wall", "", "", "On a ship's hull wall: two torn canvas hammocks slung from hooks, "
          "sand caught in their folds."),
         ("aeronaut_remains", 2, 1, "lying", "", "", "The skeleton of an aeronaut in a leather flying coat and "
          "goggles, lying on the deck, a brass spanner by its hand."),
         ("keel_rib", 1, 2, "standing", "", "", "A great curved oak keel rib rising from the floor, iron-banded, "
          "seen from the front (a pillar in the hold)."),
         ("sand_heap", 1, 1, "lying", "", "", "A small heap of drifted pale sand with a broken plank end sticking out."),
     ]},
    {"job": "cs4-mistwood", "title": "Mistwood (a lost-woods maze of dark glades): the mist banks and the glade "
     "landmarks", "site": "cs13",
     "palette": "deep cold forest greens, dark bark browns, grey-white mist, pale bone, a little cold blue",
     "refs": ["cs3_mire", "cs2_webwood", "tex_grove"],
     "pieces": [
         ("mist_bank", 1, 1, "overlay", "", "", "A bank of thick grey-white forest mist filling the whole box: soft "
          "rolling clumps drawn as hard-edged pixel clusters with a checker dither on their thin parts (no soft "
          "transparency: every pixel is mist or magenta). SEAMLESS both ways (it tiles over a path)."),
         ("cut_stump", 1, 1, "standing", "", "", "A big old tree stump cut flat with an axe, its rings showing, an "
          "axe left stuck in it."),
         ("standing_stone", 1, 2, "standing", "", "", "A tall grey standing stone, mossy, leaning a little, a spiral "
          "worn on it."),
         ("weeping_willow", 2, 2, "standing", "", "", "A weeping willow tree, its long pale-green drooping branches "
          "hanging down like a curtain to the ground, a dark trunk."),
         ("bone_heap", 1, 1, "lying", "", "", "A small heap of old bones and a skull on the moss, an antler among them."),
         ("glade_sign", 1, 2, "standing", "", "", "A crooked woodcutter's signboard nailed to a post, carved with a "
          "stump, a stone, a willow leaf and a skull in a row (pictures only, no letters)."),
         ("wisp_lantern", 1, 2, "standing", "", "", "A tall thin crooked pole with a small glass lantern hanging "
          "from it, a cold blue-white will-o'-wisp flame inside it, a few tiny lights drifting round it."),
         ("hollow_log", 2, 1, "lying", "", "", "A huge fallen hollow log, mossy, a dark opening at one end."),
         ("fallen_hut", 2, 2, "lying", "", "", "The ruin of a woodcutter's hut: a collapsed roof of bark shingles "
          "over broken log walls, ferns growing through, a rusted saw."),
     ]},
    {"job": "cs4-glen-buildings", "title": "The Shadow Glen (a hidden ninja village in a dark ravine): its buildings", "site": "cs13",
     "palette": "dark cedar wood, charcoal-black roof tiles, pale paper screens, raked grey gravel, deep greens, a "
     "little dark red lacquer",
     "refs": ["crescent_board", "cs3_mire", "tex_temple"],
     "pieces": [
         ("glen_gate", 3, 2, "standing", "", "", "A village gate of dark cedar posts with two crossbeams and a "
          "charcoal tiled roof, open in the middle (the bottom-middle cell is the way through)."),
         ("glen_house_a", 3, 3, "standing", "", "", "A shuttered village house seen in 3/4 view from the front: dark "
          "cedar walls, closed paper screens, a heavy charcoal tiled roof with curved eaves, raised on a stone base. "
          "No open door."),
         ("glen_storehouse", 3, 2, "standing", "", "", "A low cedar storehouse with its sliding door OPEN (a dark "
          "doorway at the bottom-middle cell), straw bales inside."),
         ("glen_dojo", 4, 3, "standing", "", "", "A large training hall (dojo) on a stone terrace: dark cedar beams, "
          "a big curved charcoal roof, a wide OPEN entrance at the bottom-middle with a dark red curtain pulled aside, "
          "claw marks scratched on its posts."),
     ]},
    {"job": "cs4-glen-props", "title": "The Shadow Glen (a hidden ninja village in a dark ravine): a second house, its garden "
     "and training props", "site": "cs13",
     "palette": "dark cedar wood, charcoal-black, pale paper, grey stone, deep greens, a little dark red lacquer",
     "refs": ["crescent_board", "cs3_mire", "tex_temple"],
     "pieces": [
         ("glen_house_b", 3, 3, "standing", "", "", "A second, different shuttered house: a thatched roof, a small "
          "veranda, a closed sliding door."),
         ("stone_lantern", 1, 2, "standing", "", "", "A grey stone garden lantern, its little window glowing faintly."),
         ("stepping_stone", 1, 1, "floor", "", "", "Seen from above: one round flat stepping stone (on magenta: it is "
          "laid over water)."),
         ("bamboo_clump", 1, 2, "standing", "", "", "A tall clump of dark green bamboo stems."),
         ("weapon_rack", 2, 1, "lying", "", "", "A low wooden rack of training staves and a few shuriken, knocked "
          "over, claw-scored."),
         ("wayside_shrine", 1, 2, "standing", "", "", "A tiny wooden wayside shrine on a post with a little roof, "
          "rolled scrolls and an offering bowl inside."),
         ("training_dummy", 1, 2, "standing", "", "", "A straw training dummy on a post, slashed and torn by claws."),
     ]},
    {"job": "cs4-ember-pairs", "title": "The Ember Shrine (an old fire-keepers' shrine cut in basalt, lava in stone "
     "channels): the sluice gates and wheels (OFF / ON pairs)", "site": "cs14",
     "palette": "black and dark-grey basalt, dull iron, molten orange-yellow lava, deep red glow",
     "refs": ["cs3_mill", "cs3_props", "tex_cavern"],
     "pieces": [
         ("sluice_raised", 2, 2, "wall", "off", "CS14_SLUICE_*",
          "In a basalt wall face, seen from the front: a heavy iron sluice gate RAISED up into its stone frame, a "
          "broad sheet of molten orange lava pouring out from under it down the wall."),
         ("sluice_lowered", 2, 2, "wall", "on", "CS14_SLUICE_*",
          "The same frame with the iron gate LOWERED and shut, no lava falling, only a dull red glow at its foot."),
         ("wheel_west", 1, 2, "standing", "off", "CS14_SLUICE_*",
          "An iron sluice wheel on a basalt pedestal: a spoked iron wheel on top, a stone dial plate with a left and "
          "a right flame mark, its iron pointer on the LEFT mark, a chain running down into the floor."),
         ("wheel_east", 1, 2, "standing", "on", "CS14_SLUICE_*", "The same wheel, its pointer turned to the RIGHT mark."),
         ("keepers_tablet", 1, 2, "standing", "", "", "A basalt tablet on a plinth carved with pictures of two "
          "channels and a gate, a flame between them (no letters)."),
         ("lava_spout", 1, 2, "wall", "", "", "In a basalt wall face: a carved dragon-mouth spout pouring a stream of "
          "molten lava down to the floor."),
     ]},
    {"job": "cs4-ember-props", "title": "The Ember Shrine: the hearth altar and the fire-keepers' things",
     "site": "cs14", "palette": "black and dark-grey basalt, dull iron and bronze, molten orange lava, ash grey",
     "refs": ["cs3_props", "cs2_gloam", "tex_cavern"],
     "pieces": [
         ("hearth_altar", 3, 2, "standing", "", "", "A wide stone hearth altar: a broad basalt fire-bed on a stepped "
          "plinth, carved with flames, white-hot coals heaped in its middle, a tall flame rising."),
         ("coal_pan", 1, 1, "lying", "", "", "A small bronze pan of glowing coals on three feet, tongs beside it."),
         ("keepers_forge", 2, 2, "standing", "", "", "A fire-keepers' stone forge: an anvil, a quench trough and a "
          "glowing forge mouth, tongs and hammers on the wall."),
         ("keeper_statue", 1, 2, "standing", "", "", "A basalt statue of a hooded fire-keeper holding a bowl of "
          "flame, worn and cracked."),
         ("flame_glyph", 1, 2, "wall", "", "", "On a basalt wall face: a large carved flame glyph with a faint red "
          "glow in its grooves."),
         ("ash_urns", 1, 1, "lying", "", "", "Three clay urns of grey ash, one cracked and spilled."),
         ("keeper_remains", 2, 1, "lying", "", "", "The scorched skeleton of a fire-keeper in a burnt robe, a broken "
          "iron sluice key beside it."),
         ("obsidian_brazier", 1, 2, "standing", "", "", "A tall black obsidian brazier on a stem, an orange flame in "
          "its bowl."),
     ]},
    {"job": "cs4-frost", "title": "The Frost Shrine (a frost-keepers' shrine cut into a glacier, floors of glare ice): "
     "the stoppers and the shrine's things", "site": "cs15",
     "palette": "white and pale blue glacier ice, blue-grey stone, deep blue shadows, a little frost-white",
     "refs": ["cs3_mire", "cs2_moon", "tex_temple"],
     "pieces": [
         ("ice_post", 1, 1, "standing", "", "", "A squat grey stone post, frost-rimed, sticking up out of an ice "
          "floor (a stopper a sliding walker bumps into)."),
         ("snow_bank", 1, 1, "lying", "", "", "A small hard bank of drifted snow, rounded, with a blue shadow."),
         ("frozen_pilgrim", 1, 2, "standing", "", "", "A pilgrim frozen solid in a block of clear ice, his arms out "
          "as if he slipped, a staff frozen beside him."),
         ("keepers_stele", 1, 2, "standing", "", "", "A pale stone stele carved with pictures of feet sliding on ice "
          "and a post stopping them (no letters)."),
         ("winter_altar", 3, 2, "standing", "", "", "A wide altar of blue ice and pale stone on a stepped dais, a "
          "great frost crystal on it giving off cold white light."),
         ("ice_pillar", 1, 2, "standing", "", "", "A pillar of clear blue glacier ice, with a darker frozen shape inside."),
         ("frozen_brazier", 1, 2, "standing", "", "", "A tall iron brazier full of frozen blue fire, frost on its rim."),
         ("icicle_curtain", 2, 1, "wall", "", "", "On an ice wall face: a row of long icicles hanging from a ledge."),
         ("spirit_crystal", 1, 2, "standing", "", "", "A tall shard of pale blue crystal floating a little over a "
          "small stone base, a cold glow round it."),
         ("crampon_rack", 1, 2, "wall", "", "", "On an ice wall face: a wooden rack of iron crampons and ice picks "
          "hung on pegs."),
     ]},
]

NOTES = {
    "cs4-icons": "Each icon is world-map art at the attached icons' scale (the volcano and the buried ship in the "
    "middle band are its neighbours on the map: match their size and look). Like them, each icon stands alone on "
    "magenta (the game's own world ground shows round it); a little of its own ground at its foot (a sand drift, a rock "
    "shelf, a snow apron) is fine. Fill the box: an icon is as big as its box allows.",
    "cs4-keel-pairs": "The two valve pieces are identical but for the pointer; the two chute pieces are identical but "
    "for the sand stream and the heap under it.",
    "cs4-keel-props": "The antlion's funnel is a DECAL laid over the game's sand floor: magenta outside its rim.",
    "cs4-mistwood": "The mist bank is laid over the game's own forest path: it fills its box and tiles both ways; "
    "everything else stands alone on magenta.",
    "cs4-glen-buildings": "The buildings are drawn front-on in 3/4 view like town buildings, each filling its box.",
    "cs4-glen-props": "The stepping stone is a decal laid over water: magenta round it.",
    "cs4-ember-pairs": "The two gate pieces are identical but for the gate's height and the lava; the two wheel pieces "
    "are identical but for the pointer.",
}


def _f(path: Path, glob: str) -> Path:
    return next(iter(sorted(path.glob(glob))))


REFS = {
    "lm_square": (UA / "landmarks/ow_square.png", None),
    "lm_wide": (UA / "landmarks/ow_wide.png", None),
    "cs3_icons": (_f(UA / "cs3", "cs3-mire-fix1-*.png"), None),
    "cs3_mill": (_f(UA / "cs3", "cs3-millrace-pairs-fix1-*.png"), None),
    "cs3_props": (_f(UA / "cs3", "cs3-earth-props-fix1-*.png"), None),
    "cs3_mire": (_f(UA / "cs3", "cs3-mire-fix1-*.png"), None),
    "cs2_gloam": (UA / "cs2/s7_gloam_props.png", None),
    "cs2_webwood": (UA / "cs2/s6_webwood_props.png", None),
    "cs2_moon": (UA / "cs2/s3_moonwell_pairs.png", None),
    "crescent_board": (REPO / "docs/art/town_themes/crescent/concept_cre_board.png", None),
    "tex_grove": (HOME / "temp/ff-game/cs2_texture_pack/renders/02_grove.png", None),
    "tex_thicket": (HOME / "temp/ff-game/cs2_texture_pack/renders/04_thicket.png", None),
    "tex_cavern": (HOME / "temp/ff-game/cs2_texture_pack/renders/06_cavern.png", None),
    "tex_mine": (UA / "cs3tex/cs3-tex-mine.png", None),
    "tex_millrace": (UA / "cs3tex/cs3-tex-millrace.png", None),
    "tex_temple": (UA / "cs3tex/cs3-tex-temple.png", None),
    "tex_fen": (UA / "cs3tex/cs3-tex-fen.png", None),
}

TEX = [
    {"job": "cs4-tex-keel", "id": "keel", "title": "the Sand-Keel (the inside of a wrecked wooden-and-brass sky ship, "
     "its holds full of ballast sand, under a desert dune)", "maps": "fir-sand-keel-1 .. -3", "water": True, "g2_char": "_",
     "palette": "Old dark ship oak, tarnished brass rivets and bands, warm pale-ochre desert sand, hot dusty light",
     "ceiling": "the deck above seen from directly above: dark oak deck planks running east-west with brass nail heads "
                "and a heavy beam every 48 px, clearly darker than the floor",
     "face": "the curved inside of the ship's hull: broad oak planks running left to right, an iron-banded oak rib "
             "standing up every 48 px (that is the repeat), brass rivets along the ribs. The cap is the deck beam's "
             "shadow under the ceiling; the foot is drifted sand against the floor",
     "floor": "the ship's deck: worn oak planks running east-west, brass nail heads, a little sand in the joints",
     "g2": "the sand-dusted planks", "g2_desc": "the same oak planks under a thin even dusting of pale ochre sand, "
     "the planks showing through in places (a hold the sand has drained from)",
     "water": "the ballast sand that chokes a hold: deep loose pale-ochre sand to the beams, rippled in slow folds as "
              "it sifts and flows, a few darker grains; seamless both ways",
     "rubble": "a broken crate, a heap of sand with a plank end, a coil of old rope",
     "edges": {"kerb": False, "soft": True}, "refs": ["tex_mine", "lm_wide"]},
    {"job": "cs4-tex-mistwood", "id": "mistwood", "title": "Mistwood (a dark misty forest of very old trees, glades "
     "joined by narrow paths, daylight dimmed by mist)", "maps": "fir-mistwood", "water": True, "g2_char": "_",
     "palette": "Deep cold forest greens, dark bark browns, grey-white mist in the shadows, pale moss",
     "ceiling": "the forest canopy seen from directly above: a dense dark mass of old tree crowns and needles with "
                "grey mist caught between them, impassable",
     "face": "the edge of the wood seen from the front: thick dark old trunks close together, roots at their feet, "
             "grey mist between them, a trunk every 24 px. The cap is the low branches continuing the canopy with no "
             "line; the foot is roots and ferns against the floor",
     "floor": "the glade floor: dark leaf litter and short moss, a few small stones",
     "g2": "the woodcutters' path", "g2_desc": "a trodden earth path with pine needles, a shade paler than the floor",
     "water": "a slow black forest stream with pale glints and a few floating leaves; no waves",
     "rubble": "a fallen branch, a mossy stone, a clump of ferns",
     "edges": {"kerb": False, "soft": True, "foam": "glint"}, "refs": ["tex_grove", "tex_thicket"]},
    {"job": "cs4-tex-glen", "id": "glen", "title": "the Shadow Glen (a hidden ninja village in a dark wooded ravine, "
     "raked gravel courts and stone terraces)", "maps": "fir-shadow-glen", "water": True, "g2_char": "_",
     "palette": "Dark grey ravine rock, deep cedar greens, raked pale-grey gravel, dark cedar wood, a little red lacquer",
     "ceiling": "the ravine's top seen from directly above: dark rock ledges overgrown with cedar crowns, impassable",
     "face": "the ravine's cliff seen from the front: dark grey rock in rough vertical blocks with cedar roots and "
             "ferns, a band of moss every 24 px. The cap is the cliff edge with overhanging greenery continuing the "
             "ceiling; the foot is a low stone kerb against the floor",
     "floor": "the village courts: raked pale-grey gravel in fine parallel lines running east-west",
     "g2": "the stone walk", "g2_desc": "flat square grey paving stones with moss in the joints, laid as a walk",
     "water": "a still dark koi pond with lily pads and a few orange glints; no waves",
     "rubble": "a fallen roof tile heap, a broken bamboo pipe, a mossy rock",
     "edges": {"kerb": True, "soft": False, "foam": "glint"}, "refs": ["tex_temple", "crescent_board"]},
    {"job": "cs4-tex-ember", "id": "ember", "title": "the Ember Shrine (a fire-keepers' shrine cut into basalt inside "
     "a volcano's wall, lava led through stone channels)", "maps": "fir-ember-shrine-b1, -b2", "water": True,
     "g2_char": "_",
     "palette": "Black and dark-grey basalt, deep red glow, molten orange and yellow lava, ash grey",
     "ceiling": "the basalt rock seen from directly above: black-grey hexagonal basalt column tops, faint red glow "
                "in a few cracks, darker than the floor",
     "face": "a wall of dressed basalt blocks in courses (a course every 24 px) with carved flame bands, the lower "
             "course scorched, a faint red light from below. The cap is a carved cornice in shadow; the foot is ash "
             "against the floor",
     "floor": "dark-grey basalt flagstones, worn, fine ash in the joints",
     "g2": "the cooled lava crust", "g2_desc": "a shut channel's lava cooled to a black glassy crust, crazed with thin "
     "dull-red cracks (walkable, still warm); close to the floor in lighting",
     "water": "molten lava running in a channel: bright orange and yellow with dark red crust flecks drifting on it, "
              "flowing east-west; seamless both ways",
     "rubble": "fallen basalt blocks, a cracked urn, a heap of cinders",
     "edges": {"kerb": True, "soft": False, "foam": "glint"}, "refs": ["tex_cavern", "tex_mine"]},
    {"job": "cs4-tex-frost", "id": "frost", "title": "the Frost Shrine (a frost-keepers' shrine cut into a glacier, "
     "floors of glare ice between snow-dusted stone walks)", "maps": "fir-frost-shrine-b1, -b2", "water": True,
     "g2_char": "_",
     "palette": "White and pale blue glacier ice, blue-grey stone, deep blue shadows, frost white",
     "ceiling": "the glacier seen from directly above: rough white-blue ice with deep blue cracks and snow drifts, "
                "impassable",
     "face": "a wall of clear blue glacier ice in big blocks (a joint every 24 px), dark shapes frozen deep inside, "
             "frost along the joints. The cap is a snow-capped overhang continuing the ceiling; the foot is packed "
             "snow against the floor",
     "floor": "blue-grey stone flagstones under a dusting of snow, firm footing",
     "g2": "the glare ice", "g2_desc": "a sheet of smooth glossy pale blue glare ice with long white streaks and a few "
     "sharp highlights, clearly slippery, plainly different from the snowy flagstones but in the same light",
     "water": "black freezing water in a crevasse, with thin floating plates of ice and pale glints; no waves",
     "rubble": "broken ice chunks, a snow-covered stone, a frozen crampon",
     "edges": {"kerb": False, "soft": True, "foam": "glint"}, "refs": ["tex_temple", "tex_fen"]},
]
