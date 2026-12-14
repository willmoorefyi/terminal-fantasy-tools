"""Classic pass tranche A (branch classic-a, 2026-12-11): the prop packs of the Western Keep, the Marsh Cave and
Matoya's cave. Read by gen_jobs.py (a copy of the Ice Cavern pilot's generator).

A piece: (name, w_cells, h_cells, kind, state, flag, description); kinds floor / wall / standing / lying; an "on" piece
follows its "off" piece. At most 10 pieces a job.
"""
from __future__ import annotations

from pathlib import Path

HOME = Path.home()
REPO = HOME / "personal/ff-game/.claude/worktrees/classic-a"
UA = REPO / "assets-src/gen/user_art"

KEEP_PAL = ("weathered grey-brown limestone, dark mortar, green moss and lichen in the cracks, rotten dark brown "
            "wood, rusted iron, faded and torn elven green and dull gold cloth, a little tarnished gold")
MARSH_PAL = ("black-brown peat and mud, dark olive moss, sickly yellow-green reeds, grey weathered barrow stone, "
             "black waterlogged oak, bone white, verdigris, a little tarnished elven silver")
DWELL_PAL = ("warm ochre and orange-brown cave earth, dark brown wood, woven straw, glazed clay jars in green, blue "
             "and ochre, copper and black iron, warm yellow firelight, a hint of violet witchcraft")

PROP_JOBS = [
    {"job": "cl-a-keep-props", "title": "the Western Keep (an elven border castle fallen to ruin: cracked flagstones, "
     "fallen masonry, toppled columns, cobwebs; its only tenants are bats and the dark elf Astos, who sits its one whole "
     "throne in the stolen shape of its king)",
     "site": "western-keep", "palette": KEEP_PAL,
     "refs": ["ice_pairs", "ice_fix1", "tex_keep"],
     "pieces": [
         ("stair_up", 2, 2, "wall", "", "", "A broken stone stairway climbing UP into a ruined castle wall, seen from "
          "the front: worn grey limestone steps rising away from the viewer into a dark arched opening, chipped edges, "
          "moss in the joints, a few fallen stones on the lowest step; the bottom step meets the floor. It fills its "
          "box edge to edge at the top and sides (laid over the wall face)."),
         ("stair_down", 2, 2, "floor", "", "", "A stairway going DOWN through a cracked flagstone floor, seen from "
          "directly above: a dark rectangular stairwell with worn limestone steps descending toward the TOP of the "
          "image (northward, away from the viewer), a low broken stone kerb round it, moss in the cracks. Magenta "
          "round it."),
         ("throne_broken", 2, 2, "standing", "", "", "A broken stone throne of cold grey limestone: a tall split "
          "back, one arm snapped off, its rotted green velvet hanging in threads, dust on the seat, a chunk of the "
          "back fallen at its foot. It stands up from its bottom row."),
         ("weapon_rack", 1, 2, "wall", "", "", "An old wooden weapon rack fixed to a castle wall, seen from the front: "
          "rotten pegs, one notched sword and a broken spear left on it, the other pegs empty, cobweb in a corner. "
          "ONLY the rack and its weapons on magenta, NO wall behind it."),
         ("armour_toppled", 2, 1, "lying", "", "", "A suit of old elven plate armour fallen from its wooden stand and "
          "lying on its side on the floor, the stand broken under it, the green-gold enamel chipped, a dented helm "
          "rolled a little away."),
         ("masonry_heap", 1, 1, "lying", "", "", "A heap of fallen masonry: broken limestone blocks and a carved "
          "corbel piled where the ceiling came down, grey dust and a tuft of moss."),
         ("masonry_wide", 2, 1, "lying", "", "", "A long low pile of fallen masonry across two cells: a broken stone "
          "lintel, cracked blocks and rubble, grey dust, a snapped rotten beam sticking out."),
         ("banner_torn", 1, 2, "wall", "", "", "A faded elven war banner hanging from an iron rod on a castle wall, "
          "seen from the front: dull green cloth with a worn gold tree, torn to ribbons at the bottom, cobweb on the "
          "rod. ONLY the banner and its rod on magenta, NO wall behind it."),
         ("brazier_dead", 1, 2, "standing", "", "", "A tall iron brazier on three legs, cold and rusted, its bowl full "
          "of old grey ash and a few charred sticks, a cobweb between two legs. No flame."),
         ("hoard", 2, 1, "lying", "", "", "Astos's hoard heaped on the floor: spilled gold coins, a cracked open "
          "chest, a silver elven goblet, a tarnished circlet and a torn purple cloak thrown over it."),
     ]},
    {"job": "cl-a-marsh-props", "title": "the Marsh Cave (a drowned barrow under a fen: black water and peat, rotten "
     "boardwalks, the old elven dead in barrow stones and oak coffins; a king's crown lies on a bier in its deepest "
     "hall, watched by three tentacled keepers)",
     "site": "marsh-cave", "palette": MARSH_PAL,
     "refs": ["ice_pairs", "ice_fix1", "tex_marsh"],
     "pieces": [
         ("stair_up", 2, 2, "wall", "", "", "Rough steps cut UP into a dark earthen cave wall laced with roots, seen "
          "from the front: muddy stone steps climbing away from the viewer into a dark opening, roots and moss "
          "hanging over it, a rotten wooden rail post at one side; the bottom step meets the floor. It fills its box "
          "edge to edge at the top and sides (laid over the wall face)."),
         ("stair_down", 2, 2, "floor", "", "", "Rough steps going DOWN into the muddy floor, seen from directly "
          "above: a dark stairwell edged with old barrow stones, slimy steps descending toward the TOP of the image "
          "(northward, away from the viewer), moss and peat round the rim. Magenta round it."),
         ("bog_hole", 1, 1, "floor", "", "", "A place where the rotten boardwalk has collapsed, seen from directly "
          "above: snapped dark planks around a black hole of deep sucking bog water, bubbles, a broken plank end "
          "tilting down into it. It must read at once as a place you will fall through. Irregular round edge "
          "filling most of the box, magenta round it."),
         ("bog_hole_wide", 2, 2, "floor", "", "", "A wide collapse of the rotten boardwalk across a 2 x 2 cell area, "
          "seen from directly above: splintered planks hanging down into a ragged black hole of deep bog water, "
          "bubbles, a sunken rail post, darkness below. Irregular edge, magenta round it."),
         ("coffin", 2, 1, "lying", "", "", "An old barrow coffin of black waterlogged oak lying on the floor east to "
          "west, sunk a little into the peat, iron bands green with rust, a carved elven leaf on its lid, moss on "
          "one end."),
         ("bier_crown", 2, 1, "lying", "off", "MARSH_GUARD_DEFEATED", "A low stone bier of grey barrow stone carved "
          "with reeds, a rotted green cloth over it, and on it a slim crown of elven silver, green with marsh-rot, "
          "faintly gleaming."),
         ("bier_empty", 2, 1, "lying", "on", "MARSH_GUARD_DEFEATED", "The same bier with the crown gone: only the "
          "rotted green cloth, with a clean ring in the dust where the crown lay."),
         ("barrow_stone", 1, 2, "standing", "", "", "A tall rough standing stone of grey barrow stone leaning a little, "
          "carved with worn elven knotwork, moss and pale lichen on its north side, peat at its foot."),
         ("reeds", 1, 1, "standing", "", "", "A clump of tall dead yellow-green bog reeds and two brown bulrush "
          "heads, a little black water glint at their roots."),
         ("drowned_escort", 2, 1, "lying", "", "", "The bones of a drowned elven soldier lying in the peat: a rusted "
          "helm, a green-gold shield half sunk, a broken spear, reeds growing through the ribs."),
     ]},
    {"job": "cl-a-dwelling-props", "title": "Matoya's cave (an old blind witch's burrow dug into a mossy hillock: one "
     "lopsided earthen chamber round a hearth, jars and herbs to the roof, her brooms sweeping by themselves)",
     "site": "matoya-cave", "palette": DWELL_PAL,
     "refs": ["ice_pairs", "ice_fix1", "tex_dwelling"],
     "pieces": [
         ("hearth", 2, 2, "wall", "", "", "A hearth dug into an earthen cave wall, seen from the front: a rough "
          "fire-blackened arch of stacked stones with a low fire of glowing logs, an iron pot hanging over it on a "
          "chain, bundles of herbs drying above the arch; it fills its box at the top and sides (laid over the wall "
          "face)."),
         ("jar_niche", 1, 2, "wall", "", "", "A niche scooped into an earthen cave wall, seen from the front, with two "
          "crooked wooden shelves of glazed clay jars, stoppered bottles and a bundle of feathers. ONLY the niche and "
          "its shelves on magenta: the niche's rim is ragged earth."),
         ("book_niche", 1, 2, "wall", "", "", "A niche scooped into an earthen cave wall, seen from the front, holding "
          "a stack of old leather spellbooks, a few loose scrolls and a candle stub; ragged earth rim, magenta round "
          "it."),
         ("herb_rack", 1, 2, "wall", "", "", "A rack of bent sticks fixed to a cave wall, seen from the front, hung "
          "with drying herbs, garlic, mushrooms on strings and a dried lizard. ONLY the rack and herbs on magenta, NO "
          "wall behind it."),
         ("cot", 1, 2, "lying", "", "", "An old witch's cot seen from above and a little in front: a low frame of "
          "bent branches, a straw mattress, a patched violet quilt and a lumpy pillow, its head at the top of the "
          "box."),
         ("cauldron", 1, 1, "standing", "", "", "A squat black iron cauldron on three short legs, a thick green brew "
          "inside with one bubble, a wooden ladle leaning out of it."),
         ("orb_stand", 1, 2, "standing", "", "", "A tall gnarled wooden stand like a twisted root, holding up an EMPTY "
          "cradle of three claws at its top where a crystal ball should sit, a faint violet glow round the claws."),
         ("stump_table", 1, 1, "standing", "", "", "A low table made from a sawn tree stump, a melted candle, a cracked "
          "teacup and a scatter of dried beans on it."),
         ("jars", 1, 1, "standing", "", "", "A cluster of big glazed clay storage jars on the floor, green, ochre and "
          "blue, two with wooden lids, one cracked."),
         ("rush_light", 1, 2, "wall", "", "", "A rush light in an iron holder pegged into an earthen cave wall, seen "
          "from the front: a small warm yellow flame, a little soot on the earth above it. ONLY the holder, flame and "
          "soot on magenta, NO wall behind it."),
     ]},
]

PROP_JOBS.append(
    {"job": "cl-a-dwelling-props-fix1", "title": "Matoya's cave (an old blind witch's burrow dug into a mossy hillock: "
     "one lopsided earthen chamber round a hearth, jars and herbs to the roof)",
     "site": "matoya-cave", "palette": DWELL_PAL.replace(", a hint of violet witchcraft", ""),
     "refs": ["dwell_first", "tex_dwelling"],
     "pieces": [
         ("cot", 1, 2, "lying", "", "", "An old witch's cot seen from above and a little in front: a low frame of "
          "bent branches, a straw mattress, a patched quilt in brown, dull moss green and faded ochre squares (NO "
          "purple, violet, pink or magenta anywhere in it) and a lumpy cream pillow, its head at the top of the box. "
          "The quilt is solid cloth: no holes, every patch filled."),
     ]})

NOTES = {
    "cl-a-keep-props": "Every piece is part of one ruined elven castle: old grey limestone, rotten wood, rusted iron and "
    "faded green-and-gold elven cloth. The stair pieces are cut from the same stone as the castle.",
    "cl-a-marsh-props": "Every piece belongs to one drowned elven barrow under a bog. The two bog holes are where a rotten "
    "boardwalk has given way over deep black water: they must look like places you fall through, never like rugs or "
    "stones. The bier OFF / ON pair is one drawing that changes only as described (the crown gone).",
    "cl-a-dwelling-props-fix1": "A redraw of one piece of the attached sheet (3_style_reference.png): the cot. Keep the "
    "sheet's pixel scale, outline and lighting. Its quilt must contain no magenta, pink or purple at all, because the "
    "game cuts the magenta background out and any such pixel becomes a hole.",
    "cl-a-dwelling-props": "Everything is home-made by an old witch who lives in a cave: earth, roots, wood, straw, clay "
    "and iron; nothing is a town house's furniture. Wall pieces have ragged earthen edges or none at all.",
}

REFS = {
    "ice_pairs": (UA / "icecave" / "ice-cavern-pairs-5e820dd96760.png", None),
    "ice_fix1": (UA / "icecave" / "ice-cavern-props-fix1-3f4aa49c42f9.png", None),
    "tex_keep": (UA / "clkeeptex" / "cl-tex-keep-ruin.png", None),
    "tex_marsh": (UA / "clmarshtex" / "cl-tex-marsh-bog.png", None),
    "dwell_first": (HOME / "temp/ff-game/classic_pass/a/pack/renders/cl-a-dwelling-props/cl-a-dwelling-props-7764f443a53b.png", None),
    "tex_dwelling": (UA / "cldwellingtex" / "cl-tex-cave-dwelling-fix1.png", None),
}

TEX: list[dict] = []
