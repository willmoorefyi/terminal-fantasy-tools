"""Classic pass tranche C (branch classic-c): the prop packs of Gurgu Volcano (`gurgu`), the Citadel of Trials
(`citadel`) and Cardia Deep's warrens (`warren`). Read by gen_jobs.py (a copy of the Ice Cavern pack's).

A piece: (name, w_cells, h_cells, kind, state, flag, description); kinds floor / wall / standing / lying; an "on" piece
follows its "off" piece. A job holds at most 10 pieces.
"""
from __future__ import annotations

from pathlib import Path

HOME = Path.home()
REPO = HOME / "personal/ff-game/.claude/worktrees/classic-c"
UA = REPO / "assets-src/gen/user_art"
AP = REPO / "assets-src/gen/approved/town"

GURGU = ("Gurgu Volcano (a volcano hollowed out long ago by a sun cult that tried to bottle the fire: black basalt, "
         "hexagonal basalt columns, rivers of lava, grey ash falling like snow; the cult's last priestess became the "
         "fire itself and waits in her ash court)")
GPAL = ("near-black and plum-grey basalt, dull red and orange lava glow, grey-white ash, a little old gold and red "
        "paint from the sun cult, dark bronze and iron")
CIT = ("the Citadel of Trials (a citadel of white and blue-grey marble with gold trim cut into a mountain top to test "
       "whoever climbs it; long empty but for its stone steward and the last guardian; rune pads of cyan light)")
CPAL = "white, pale blue-grey and cool grey marble, deep royal blue, polished gold trim, soft cyan rune light"
WAR = ("the wild warrens of Cardia Deep (rough caves of dark basalt under a dragon city, where wild wyverns roost; "
       "bones, shed scales and nests; the city's dragon-kin set carved ward stones at the warren mouths)")
WPAL = "dark blue-grey and charcoal basalt, dull bronze and verdigris green scales, bone white, a little gold"

PROP_JOBS = [
    {"job": "cl-c-gurgu-props", "title": GURGU, "site": "gurgu", "palette": GPAL,
     "refs": ["tex_volcano", "ice_pairs"],
     "pieces": [
         ("stair_down", 2, 2, "floor", "", "", "A stairway cut DOWN into the black basalt floor, seen from directly "
          "above: a dark rectangular opening whose steps of basalt go down toward the TOP of the image (away from the "
          "viewer, northward), a faint red glow deep at its bottom, a low rim of cut basalt round it. Magenta round it."),
         ("stair_up", 2, 2, "wall", "", "", "A stairway cut UP into a basalt cave wall, seen from the front: steps of "
          "dark stone climbing away from the viewer into a dark opening in the rock, a few ash streaks; the bottom "
          "step meets the floor. It fills its box edge to edge at the top and sides (laid over the wall face)."),
         ("altar_cold", 2, 2, "standing", "off", "FIRE_CRYSTAL_LIT", "The sun cult's altar: a low block of carved "
          "black basalt with a sun disc cut in its front, and set on its top a large faceted fire crystal, DULL dark "
          "red and cold like a dead coal, grey ash lying on it."),
         ("altar_lit", 2, 2, "standing", "on", "FIRE_CRYSTAL_LIT", "The very same altar; only the crystal changes: it "
          "blazes clear orange and gold with a bright inner light, the ash on it gone."),
         ("basalt_stack", 2, 2, "standing", "", "", "A cluster of four tall hexagonal basalt columns of different "
          "heights, black with plum highlights, flat six-sided tops, thin red-hot cracks near their feet. Only the "
          "columns: no lava or ground drawn round them."),
         ("forge_hearth", 2, 2, "wall", "", "", "The cult's forge hearth built into a basalt wall, seen from the front: "
          "a squat arched firebox of dressed black basalt, glowing coals inside, a leather bellows at its side, a "
          "small sun disc carved over the arch. ONLY the hearth: no wall behind it, magenta round it."),
         ("anvil", 1, 1, "standing", "", "", "A black iron anvil on a squat block of basalt, a hammer resting on it."),
         ("quench_trough", 2, 1, "lying", "", "", "A long trough hewn from basalt, full of dark still water with a thin "
          "wisp of steam, iron tongs lying across it."),
         ("sun_disc", 2, 2, "wall", "", "", "A great sun disc carved in relief, with sharp rays round it, cracked "
          "across, its old gold paint flaking off the dark stone. ONLY the carved disc and rays: magenta outside them "
          "(it is laid over the game's own wall face)."),
         ("ash_drift", 1, 1, "lying", "", "", "A low drift of grey-white ash and black cinders, a few cinders still "
          "glowing orange."),
     ]},
    {"job": "cl-c-gurgu-props2", "title": GURGU, "site": "gurgu", "palette": GPAL,
     "refs": ["tex_volcano", "ice_props"],
     "pieces": [
         ("priestess_statue", 1, 2, "standing", "", "", "A statue of a robed sun-priestess carved from black basalt, "
          "both hands raised holding a small stone sun over her head, her face worn smooth by heat, ash on her "
          "shoulders."),
         ("cult_urn", 1, 1, "standing", "", "", "A tall clay urn painted with red sun rays, its lid sealed with black "
          "wax, a crack down one side."),
         ("offering_bowl", 1, 1, "lying", "", "", "A wide shallow bronze offering bowl on three short legs, full of "
          "cold grey ash and a few blackened bones."),
         ("tool_rack", 1, 2, "wall", "", "", "A smith's iron rack holding long tongs, two hammers and a pouring ladle "
          "on pegs, seen from the front: ONLY the rack and its tools, no wall behind it, magenta round and between "
          "them."),
         ("ingots", 1, 1, "lying", "", "", "A small neat stack of dull red-gold metal ingots, one fallen beside it."),
         ("fumarole", 1, 1, "standing", "", "", "A small fumarole: a squat cone of rock crusted bright sulphur yellow "
          "with a black crack at its top and a thin pale wisp of steam rising from it."),
         ("burnt_banner", 1, 2, "wall", "", "", "A long cult banner of red cloth with a gold sun sign, hanging from an "
          "iron rod, seen from the front, scorched black and torn away at its foot. ONLY the banner and its rod."),
         ("scorched_bones", 2, 1, "lying", "", "", "A scorched skeleton in the burnt rags of a red cult robe, lying "
          "face down on the floor, one arm reaching forward."),
         ("ash_statue", 1, 2, "standing", "", "", "A worshipper turned to grey ash where he knelt: a kneeling human "
          "figure made all of crumbling grey ash, his hands raised, flakes falling from him."),
     ]},
    {"job": "cl-c-citadel-props", "title": CIT, "site": "citadel", "palette": CPAL,
     "refs": ["tex_citadel", "ice_pairs"],
     "pieces": [
         ("stair_down", 2, 2, "floor", "", "", "A stairway cut DOWN into a floor of white marble, seen from directly "
          "above: a rectangular opening whose marble steps go down toward the TOP of the image (away from the viewer, "
          "northward) into darkness, a polished gold rim round it. Magenta round it."),
         ("stair_up", 2, 2, "wall", "", "", "A stairway climbing UP into a white marble wall, seen from the front: "
          "marble steps going away from the viewer into a dark doorway framed in gold; the bottom step meets the "
          "floor. It fills its box edge to edge at the top and sides (laid over the wall face)."),
         ("warp_pad", 1, 1, "floor", "", "", "A round rune pad set flush in the floor, seen from directly above: a "
          "disc of pale marble ringed in gold, a circle of glowing cyan runes round its edge and a cyan star at its "
          "centre. Round edge, magenta round it."),
         ("throne_empty", 2, 2, "standing", "off", "ORD_O_THRONE", "A high-backed throne of pale grey stone with gold "
          "inlay and a blue cushion, its seat EMPTY."),
         ("throne_crowned", 2, 2, "standing", "on", "ORD_O_THRONE", "The very same throne; only one thing changes: a "
          "plain grey stone crown now rests on its seat."),
         ("light_veil", 1, 2, "standing", "", "", "A tall sheet of pale grey light hanging in the air like a curtain, "
          "seen from the front: soft bands of white and pale grey with faint drifting runes, ragged at its top and "
          "foot. Only the light: magenta round it."),
         ("knight_statue", 1, 2, "standing", "", "", "A statue of an armoured knight in white marble on a small plinth, "
          "his sword point down before him, both hands on the hilt, gold trim on the plinth."),
         ("marble_pillar", 1, 2, "standing", "", "", "A round column of white and pale grey marble with a gold capital "
          "and a gold base ring."),
         ("dragon_bones", 3, 2, "lying", "", "", "The coiled bones of a huge dragon lying on the floor: great curved "
          "ribs, a long spine looping round, a horned skull resting on its foreclaws, the bones old and yellowed."),
         ("trial_plaque", 1, 1, "wall", "", "", "A square bronze plaque in a gold frame, seen from the front, engraved "
          "with lines of marks like writing (no real letters). Only the plaque: magenta round it."),
     ]},
    {"job": "cl-c-citadel-props2", "title": CIT, "site": "citadel", "palette": CPAL,
     "refs": ["tex_citadel", "ice_props"],
     "pieces": [
         ("blue_banner", 1, 2, "wall", "", "", "A long banner of deep royal blue cloth with a gold seal sign and gold "
          "fringe, hanging from a gold rod, seen from the front. ONLY the banner and its rod."),
         ("lectern", 1, 1, "standing", "", "", "A lectern carved from white marble with a heavy open stone book on it, "
          "gold edges."),
         ("marble_urn", 1, 1, "standing", "", "", "A tall urn of white marble with gold bands and two handles."),
         ("keeper_wraps", 2, 1, "lying", "", "", "The empty, rotted linen wrappings of a mummified keeper lying "
          "stretched on the floor, a tarnished gold mask at the head end."),
         ("shield_rack", 1, 2, "wall", "", "", "A rack of three old round shields of blue and gold hanging one above "
          "another on a gold rod, seen from the front. ONLY the shields and rod."),
         ("broken_statue", 1, 1, "lying", "", "", "The toppled torso and helmeted head of a white marble knight statue "
          "lying broken on the floor, a few marble chips round it."),
     ]},
    {"job": "cl-c-warren-props", "title": WAR, "site": "warren", "palette": WPAL,
     "refs": ["tex_dragon", "theme_dragon"],
     "pieces": [
         ("stair_up", 2, 2, "wall", "", "", "A rough stair hewn UP into a dark basalt cave wall, seen from the front: "
          "worn uneven steps climbing away from the viewer into a dark opening, a thin line of daylight at its top; "
          "the bottom step meets the floor. It fills its box edge to edge at the top and sides (laid over the wall "
          "face)."),
         ("wyvern_nest", 2, 2, "lying", "", "", "A wild wyvern's nest on the floor, seen from above-front: a wide ring "
          "of broken branches, gnawed bones and shed bronze-green scales, two cracked grey egg shells in its hollow."),
         ("scale_drift", 1, 1, "lying", "", "", "A small drift of shed wyvern scales, dull bronze and verdigris green, "
          "a few curled at their edges."),
         ("egg_shards", 1, 1, "lying", "", "", "The broken halves of a big speckled grey egg and its shards."),
         ("roost_bones", 2, 1, "lying", "", "", "The gnawed bones of a large beast, a rib cage and a horned skull, "
          "lying on the floor."),
         ("ward_stone", 1, 2, "standing", "", "", "A standing stone of dark basalt carved with a spread dragon-wing "
          "ward sign picked out in old gold, set at a cave mouth."),
         ("dead_perch", 1, 2, "standing", "", "", "A dead tree trunk stripped of bark, its stub branches deeply "
          "claw-scarred: a wyvern perch."),
     ]},
]

NOTES = {
    "cl-c-gurgu-props": "Every piece is the sun cult's dark basalt, or its old gold, bronze and iron, lit by lava. The "
    "altar OFF / ON pair is one drawing that changes only the crystal. The two stairs are cut from the same black "
    "basalt.",
    "cl-c-gurgu-props2": "Every piece belongs to the same ruined sun cult inside the volcano: black basalt, ash, old "
    "red and gold paint, bronze and iron.",
    "cl-c-citadel-props": "Every piece is the citadel's white marble with gold trim and royal blue. The throne OFF / "
    "ON pair is one drawing that changes only by the crown on the seat. The rune pad must read as a flat disc in the "
    "floor, never as a raised button.",
    "cl-c-citadel-props2": "Every piece is the citadel's white marble with gold trim and royal blue.",
    "cl-c-warren-props": "These caves are wild: rough dark basalt, no masonry, except the carved ward stone.",
}


REFS = {
    "tex_volcano": (UA / "clvolcanotex/cl-tex-volcano.png", None),
    "tex_citadel": (UA / "clcitadeltex/cl-tex-citadel.png", None),
    "tex_dragon": (UA / "cldragontex/cl-tex-dragon-warren-fix1.png", None),
    "theme_dragon": (AP / "theme_dragon.png", None),
    "ice_pairs": (UA / "icecave/ice-cavern-pairs-5e820dd96760.png", None),
    "ice_props": (UA / "icecave/ice-cavern-props-8742bae7effc.png", None),
}

TEX: list = []
