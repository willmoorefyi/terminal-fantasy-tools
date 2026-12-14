"""The classic pass's 14 texture sets (12 packs; fiend_temple and earth_cave have two sets each). Read by gen_tex.py.

Each set: job, pack (the cs2_tex_cut.py pack id), id (the place type), maps, title, palette, ceiling, face, floor,
g2 / g2_desc, water (None for a dry set), rubble, edges (site_places.json's edge parameters), g2_char, refs (two
user_art renders: the closest Classic-site sets, which this set must be distinct from), distinct (the note).
"""
UA = "assets-src/gen/user_art"

SETS = [
 {"job": "cl-tex-fiend-ruin", "pack": "cl_fiend", "id": "fiend_ruin", "maps": "temple-of-fiends",
  "title": "the Temple of Fiends as it stands today (a great temple of dark violet-grey stone, abandoned for two "
           "thousand years: cracked, overgrown at the seams, half its flagstones broken, but still clearly built)",
  "palette": "Cold violet-grey and slate-blue stone, dull bone, faded old-gold trim gone green-brown, moss and lichen "
             "greens in the cracks, deep purple shadows",
  "ceiling": "the temple's broken roof masonry and wall tops seen from directly above: big dark violet-grey blocks, "
             "cracked and shifted, moss and roots in the joints, clearly darker than the floor, impassable",
  "face": "a built temple wall of large dressed violet-grey blocks seen from the front, weathered and cracked, a "
          "carved fiend frieze band (worn faces, horns) every 48 px, a stain of damp below each joint, a fallen "
          "chip here and there. The cap is the wall's top course, a moulded cornice continuing the ceiling; the "
          "foot is a worn plinth course against the floor",
  "floor": "the temple's floor of big square flagstones in violet-grey, cracked, a few broken corners, moss in "
           "the joints, dust",
  "g2": "the processional carpet of broken mosaic", "g2_desc": "a worn mosaic path of small dark-red and "
        "old-gold tesserae, many missing, dust in the gaps; clearly a laid path, plainly different from the "
        "flagstones",
  "water": None, "rubble": "a heap of fallen cornice blocks, a broken fiend statue's head, a scatter of mosaic "
           "tesserae and dust", "edges": {"kerb": True, "soft": False}, "g2_char": "_",
  "refs": [f"{UA}/cs3tex/cs3-tex-temple.png", f"{UA}/cs2tex/09_crypt.png"],
  "distinct": "Must look clearly different from both reference sets (a sunken green temple and a crypt): this is a "
              "DRY violet-grey temple of fiends, no water, no green-blue stone, no crypt niches."},
 {"job": "cl-tex-fiend-past", "pack": "cl_fiend", "id": "fiend_past", "maps": "past-temple-1 .. -5, past-chaos",
  "title": "the Temple of Fiends two thousand years in the past, WHOLE and in use (the very same architecture as "
           "the ruined temple of today: the same violet-grey dressed blocks, the same fiend frieze, but intact, "
           "polished and lit, dark power humming in it)",
  "palette": "Rich violet-grey and slate-blue stone, polished, bright old-gold trim, deep crimson inlay, a faint "
             "magenta-violet glow in the carved channels, deep purple shadows",
  "ceiling": "the temple's whole roof masonry and wall tops seen from directly above: big polished violet-grey "
             "blocks laid tight in courses, a thin gold inlay line along the joints, clearly darker than the "
             "floor, impassable",
  "face": "a built temple wall of large dressed violet-grey blocks seen from the front, crisp and unbroken, a "
          "carved fiend frieze band (sharp faces, horns, gold eyes) every 48 px, thin glowing violet channels in "
          "the joints. The cap is a moulded gold-edged cornice continuing the ceiling; the foot is a clean plinth "
          "course against the floor",
  "floor": "the temple's floor of big square polished flagstones in violet-grey, whole and tight, a thin gold line "
           "in every joint",
  "g2": "the processional carpet of whole mosaic", "g2_desc": "a whole mosaic path of small dark-red and old-gold "
        "tesserae in a fiend-eye pattern, clean and bright; clearly a laid path, plainly different from the "
        "flagstones",
  "water": None, "rubble": "a toppled brass brazier with spilled embers, a heap of cut blocks left by masons, a "
           "spilled offering bowl with dark coins", "edges": {"kerb": True, "soft": False}, "g2_char": "_",
  "refs": [f"{UA}/cs3tex/cs3-tex-temple.png", f"{UA}/cs7tex/cs7-tex-vaults.png"],
  "distinct": "It is the SAME building as the ruined Temple of Fiends of today, only whole: keep it violet-grey "
              "dressed stone with a fiend frieze. Clearly different from both references (a sunken green temple, "
              "night-blue star vaults)."},
 {"job": "cl-tex-marsh-bog", "pack": "cl_marsh", "id": "marsh_bog", "maps": "marsh-cave-b1 .. -b3",
  "title": "the Marsh Cave (a drowned barrow cave under a black fen: peat walls, roots, old barrow stones, black "
           "bog water everywhere)",
  "palette": "Peat browns and near-black umber, rotting olive and sickly yellow-green moss, dull grey barrow "
             "stone, black-brown water with an oily olive sheen",
  "ceiling": "the cave's ceiling of wet black peat and roots seen from directly above: tangled black roots, peat "
             "clods, patches of olive moss, clearly darker than the floor, impassable",
  "face": "a cave wall of cut black peat and clay seen from the front, roots hanging through it, a band of slick "
          "wet clay every 24 px, an old grey barrow stone set in it every 48 px (the repeat). The cap is a "
          "ragged overhang of roots and moss continuing the ceiling; the foot is a skirt of wet mud against the "
          "floor",
  "floor": "the cave floor of packed wet peat and mud, footprints and sedge stubble, a few flat stones",
  "g2": "the boardwalk", "g2_desc": "an old boardwalk of grey rotting planks laid crosswise on the mud, some planks "
        "split or sunk; clearly a walked path of wood, in the same light",
  "water": "still black-brown bog water with an oily olive sheen, a few floating leaves and bubbles; no waves",
  "rubble": "a heap of fallen peat clods and roots, a broken grey barrow stone in mud, a skull and bones in sedge",
  "edges": {"kerb": False, "soft": True, "foam": "glint"}, "g2_char": "_",
  "refs": [f"{UA}/cs3tex/cs3-tex-fen.png", f"{UA}/cs7tex/cs7-tex-cairnmoor.png"],
  "distinct": "Must look clearly different from both reference sets (a green reed fen and a heather moor barrow): "
              "this is a DARK underground peat cave, black-brown and olive, no reeds, no heather, no laid flags."},
 {"job": "cl-tex-keep-ruin", "pack": "cl_keep", "id": "keep_ruin", "maps": "western-keep-1f, -2f",
  "title": "the Western Keep (a ruined castle keep, roofless in places, home only to bats: cracked mossy flags, "
           "ruined ashlar walls, fallen masonry, the remains of a royal hall)",
  "palette": "Warm grey and buff limestone, dull ochre mortar, faded red and gold of old banners, moss green, "
             "dark brown oak, cool blue-grey shadow",
  "ceiling": "the keep's wall tops and broken roof seen from directly above: thick buff-grey ashlar walls with "
             "missing blocks, moss and weeds on top, a few charred beam ends, clearly darker than the floor, "
             "impassable",
  "face": "a ruined castle wall of buff-grey ashlar blocks seen from the front, cracked, a string course every 48 "
          "px, old soot stains, a few missing blocks showing rubble core, ivy in one joint. The cap is the broken "
          "top course continuing the ceiling; the foot is a plinth course with fallen grit against the floor",
  "floor": "the keep's floor of large cracked buff-grey flagstones, moss in the joints, dust and grit",
  "g2": "the hall's old oak floor", "g2_desc": "a floor of wide dark oak boards, worn and split, a few nail heads, "
        "dust; clearly wood, plainly different from the flags, in the same light",
  "water": None, "rubble": "a heap of fallen ashlar blocks and mortar, a broken roof beam with slates, a torn "
           "red-and-gold banner on stones", "edges": {"kerb": True, "soft": False}, "g2_char": "+",
  "refs": [f"{UA}/cs7tex/cs7-tex-nocturne.png", f"{UA}/cs2tex/10_cellar.png"],
  "distinct": "Must look clearly different from both reference sets (a crimson moon castle and a cellar): warm "
              "buff limestone in daylight-grey ruin, no crimson carpet, no brick."},
 {"job": "cl-tex-cave-dwelling", "pack": "cl_dwelling", "id": "cave_dwelling", "maps": "matoya-cave, sage-cave",
  "title": "a lived-in cave home (a witch's and a hermit sage's caves: a dry natural cave, swept and furnished, "
           "warm with hearth light)",
  "palette": "Warm sandy-brown and ochre rock, honey-coloured lamp light, dusty rose and teal of woven rugs, dark "
             "walnut wood, soft brown shadows",
  "ceiling": "the cave's natural rock roof seen from directly above: warm brown rock, smooth and dry, a few hanging "
             "roots and soot marks, clearly darker than the floor, impassable",
  "face": "a natural dry cave wall of warm brown rock seen from the front, smoothed by hand where people live, "
          "a soft ledge every 24 px, a niche-like hollow every 48 px (the repeat), lamp-warm highlights. The cap "
          "is the rounded rock overhang continuing the ceiling; the foot is a swept dusty base against the floor",
  "floor": "the cave's floor of swept, packed sandy earth, warm and dry, a few smooth flat stones",
  "g2": "the woven rugs and planks", "g2_desc": "a floor laid with overlapping woven rugs in dusty rose and teal "
        "and a few old planks; clearly a homely floor, plainly different from the earth, in the same light",
  "water": None, "rubble": "a pile of firewood and kindling, a basket of herbs and roots, a stack of old books "
           "and scrolls", "edges": {"kerb": False, "soft": True}, "g2_char": "+",
  "refs": [f"{UA}/cs2tex/08_den.png", f"{UA}/cs2tex/06_cavern.png"],
  "distinct": "Must look clearly different from both reference sets (an animal den and a wild cavern): this is a "
              "clean, warm, lived-in home cave."},
 {"job": "cl-tex-earth-cave", "pack": "cl_earth", "id": "earth_cave", "maps": "cavern-earth-b1 .. -b3, giant-tunnel",
  "title": "the Cavern of Earth, upper floors (a natural cave of ochre earth and rock, wide and dry, the rotting "
           "power of the Earth fiend slowly withering it)",
  "palette": "Ochre, sienna and tawny rock, dry dusty umber, a little sickly grey-green rot in the cracks, warm "
             "brown shadows",
  "ceiling": "the cave's natural rock seen from directly above: ochre and sienna rock in big rounded masses, dry "
             "cracks, a few stalactite tips, clearly darker than the floor, impassable",
  "face": "a natural cave wall of layered ochre and sienna rock seen from the front: strata bands every 24 px, a "
          "rounded rib of rock every 48 px (the repeat), dry cracks, warm brown shadows. The cap is the rounded "
          "rock overhang continuing the ceiling; the foot is a skirt of dry scree against the floor",
  "floor": "the cave floor of dry packed ochre earth, a few pebbles and dry cracks",
  "g2": "the loose dry gravel", "g2_desc": "a floor of loose tawny gravel and grit, small stones, plainly different "
        "from the packed earth, in the same light",
  "water": None, "rubble": "a heap of fallen ochre rocks, a dead grey-green root mass, a scatter of bones and dry "
           "earth", "edges": {"kerb": False, "soft": True}, "g2_char": "_",
  "refs": [f"{UA}/cs3tex/cs3-tex-mine.png", f"{UA}/cs2tex/06_cavern.png"],
  "distinct": "Must look clearly different from both reference sets (a timbered mine and a grey cavern): a natural "
              "ochre-earth cave, no timbers, no rails, no grey stone."},
 {"job": "cl-tex-earth-deep", "pack": "cl_earth", "id": "earth_deep", "maps": "cavern-earth-b4, -b5",
  "title": "the Cavern of Earth, deep floors (the same ochre earth cave as its upper floors, deeper down: darker "
           "rock threaded with veins of glowing amber and pale green crystal, the Earth fiend's lair)",
  "palette": "Dark sienna and umber rock, glowing amber and honey crystal, a little pale jade crystal, sickly "
             "grey-green rot, deep brown shadows",
  "ceiling": "the deep cave's rock seen from directly above: dark sienna rock with thin glowing amber crystal "
             "veins, clearly darker than the floor, impassable",
  "face": "a natural deep cave wall of dark layered sienna rock seen from the front: strata bands every 24 px, a "
          "cluster of amber crystals growing from the rock every 48 px (the repeat), thin glowing veins. The cap "
          "is the rock overhang continuing the ceiling; the foot is a skirt of dark scree and crystal grit against "
          "the floor",
  "floor": "the deep cave floor of dark packed earth with flecks of amber crystal grit",
  "g2": "the crystal floor", "g2_desc": "a floor of flat amber and jade crystal plates set in dark earth, faintly "
        "glowing, plainly different from the earth, in the same light (NOT ice, NOT blue)",
  "water": None, "rubble": "a heap of broken amber crystals, a dark rock with a jade vein, a rotting grey-green "
           "root mass", "edges": {"kerb": False, "soft": True}, "g2_char": "_",
  "refs": [f"{UA}/cs3tex/cs3-tex-mine.png", f"{UA}/cs4tex/cs4-tex-ember.png"],
  "distinct": "It is the deep part of the same ochre earth cave: warm dark rock and amber crystal, no ice and no "
              "blue anywhere. Clearly different from both references (a timbered mine and an ember shrine)."},
 {"job": "cl-tex-volcano", "pack": "cl_volcano", "id": "volcano", "maps": "gurgu-b1 .. -b5",
  "title": "the Gurgu Volcano (a natural volcano's interior: black basalt, cooling lava crust, rivers of molten "
           "lava)",
  "palette": "Black and charcoal basalt, dark red-brown cooled crust, glowing orange, yellow and white-hot lava, "
             "dull red glow on the rock, sulphur yellow flecks",
  "ceiling": "the volcano's rock seen from directly above: black basalt in rough columns and slabs, glowing red "
             "cracks, clearly darker than the floor, impassable",
  "face": "a natural basalt wall seen from the front: rough black hexagonal columns every 48 px (the repeat), "
          "red glow catching their edges from below, a seam of glowing crack every 24 px. The cap is the basalt "
          "overhang continuing the ceiling; the foot is a skirt of dark cinders against the floor",
  "floor": "the volcano floor of cooled dark grey-black lava rock, ropy pahoehoe ripples, cinder grit",
  "g2": "the ash and cinder ground", "g2_desc": "a floor of loose dark-red cinders and grey ash with a few glowing "
        "embers, plainly different from the rock, in the same light",
  "water": "molten LAVA: glowing orange and yellow, white-hot in the brightest cracks, a thin dark red crust "
           "drifting in plates on it; no water, no blue",
  "rubble": "a heap of cooled black lava bombs, a basalt column fallen in pieces, a cluster of sulphur crystals",
  "edges": {"kerb": False, "soft": True, "foam": "glint"}, "g2_char": "_",
  "refs": [f"{UA}/cs4tex/cs4-tex-ember.png", f"{UA}/cs3tex/cs3-tex-mine.png"],
  "distinct": "Must look clearly different from both reference sets (a built ember shrine and a mine): a NATURAL "
              "volcano, black basalt and lava, no masonry, no timbers."},
 {"job": "cl-tex-citadel", "pack": "cl_citadel", "id": "citadel", "maps": "citadel-1f .. -3f",
  "title": "the Citadel of Trials (a white marble citadel of the ancient trial-keepers: clean marble, gold, "
           "blue lapis, a solemn place of tests)",
  "palette": "White and pale grey marble with faint blue veins, bright gold trim, deep lapis blue, ivory, cool "
             "grey-blue shadows",
  "ceiling": "the citadel's roof and wall tops seen from directly above: big blocks of white marble with faint "
             "veins, a thin gold border inlay, clearly darker than the floor (shade it grey-blue), impassable",
  "face": "a built marble wall seen from the front: white marble panels framed in gold, a lapis-blue frieze band "
          "every 48 px (the repeat) with a simple gold key pattern, faint veining. The cap is a gold-edged marble "
          "cornice continuing the ceiling; the foot is a lapis plinth against the floor",
  "floor": "the citadel's floor of big polished white marble squares, faint blue veins, a thin gold line in "
           "every joint",
  "g2": "the lapis inlay floor", "g2_desc": "a floor of deep lapis-blue marble squares with gold star inlays, "
        "plainly different from the white marble, in the same light",
  "water": None, "rubble": "a heap of broken marble blocks, a toppled gold urn, a fallen trial banner in blue and "
           "gold", "edges": {"kerb": True, "soft": False}, "g2_char": "+",
  "refs": [f"{UA}/cs7tex/cs7-tex-vaults.png", f"{UA}/cs5tex/cs5-tex-storm.png"],
  "distinct": "Must look clearly different from both reference sets (night-blue star vaults and a storm tower): "
              "bright white marble and gold in clear light."},
 {"job": "cl-tex-dragon-warren", "pack": "cl_dragon", "id": "dragon_warren", "maps": "cardia-deep (the warrens)",
  "title": "the wild warrens of Cardia Deep (natural caves under the dragon isles, round the dragons' great "
           "village: the same rock as the village walls, but raw, scorched and scaled)",
  "palette": "The village's colours (see the top of the style reference: its wall and floor): warm red-brown and "
             "rust rock, scorched black, dull bronze, ember orange, a little sea green from the isles above",
  "ceiling": "the warrens' raw rock seen from directly above: red-brown rock scorched black in streaks, claw "
             "furrows, clearly darker than the floor, impassable",
  "face": "a natural cave wall of red-brown rock seen from the front, the SAME rock as the village wall in the "
          "reference but uncut: rough, scorched black streaks, deep claw marks every 48 px (the repeat), a ledge "
          "every 24 px. The cap is the rock overhang continuing the ceiling; the foot is a skirt of scorched grit "
          "against the floor",
  "floor": "the warrens' floor of rough red-brown rock and grit, scorch marks, a few shed scales",
  "g2": "the worn dragon paths", "g2_desc": "smooth worn rock polished by dragons' bellies, darker and glossier, "
        "plainly different from the rough floor, in the same light",
  "water": None, "rubble": "a heap of broken scorched rock, a pile of shed bronze dragon scales, an old gnawed "
           "bone", "edges": {"kerb": False, "soft": True}, "g2_char": "_",
  "refs": ["ref:drg", f"{UA}/cs5tex/cs5-tex-eyrie.png"],
  "distinct": "It must match the dragon village's own wall and floor (top of the style reference) in colour and "
              "pixel scale, as the raw caves round it, and look clearly different from the roc's eyrie (bottom)."},
 {"job": "cl-tex-waterfall-cave", "pack": "cl_waterfall", "id": "waterfall_cave", "maps": "waterfall-cave",
  "title": "the Waterfall Cave (a wet cave behind a great waterfall: dark wet stone, moss, spray, calm green "
           "pools)",
  "palette": "Dark wet slate and blue-grey stone, bright moss and fern greens, white spray, clear green-teal pool "
             "water, cool shadows",
  "ceiling": "the cave's rock seen from directly above: dark wet blue-grey stone with moss and ferns, drips, "
             "clearly darker than the floor, impassable",
  "face": "a natural cave wall of dark wet slate seen from the front, glistening, moss in its ledges every 24 px, "
          "a thin trickle line and fern clump every 48 px (the repeat). The cap is the mossy rock overhang "
          "continuing the ceiling; the foot is a wet mossy base against the floor",
  "floor": "the cave floor of wet flat blue-grey stone, puddle sheen, a little moss",
  "g2": "the moss carpet", "g2_desc": "a floor of thick bright moss and small ferns over stone, plainly different "
        "from the wet stone, in the same light",
  "water": "a calm clear pool, green-teal, pale ripple rings and a few white spray flecks; no waves",
  "rubble": "a heap of wet mossy stones, a rotten driftwood log, a clump of ferns and pebbles",
  "edges": {"kerb": False, "soft": True, "foam": "glint"}, "g2_char": "+",
  "refs": [f"{UA}/cs2tex/03_well_cave.png", f"{UA}/cs2tex/07_sea_cave.png"],
  "distinct": "Must look clearly different from both reference sets (a pale limestone well cave and a brown sea "
              "cave): dark wet slate and vivid moss, fresh-water pools."},
 {"job": "cl-tex-sea-shrine", "pack": "cl_shrine", "id": "sea_shrine", "maps": "sea-shrine-b1 .. -b5",
  "title": "the Sea Shrine (a great temple of the mermaids sunk under the sea, now drained to its knees: "
           "pale sea-green stone, shell motifs, barnacles, standing sea water)",
  "palette": "Pale sea-green and celadon stone, mother-of-pearl, white shell, a little coral pink, dark teal "
             "shadows, clear aquamarine water",
  "ceiling": "the shrine's roof and wall tops seen from directly above: big celadon stone blocks crusted with "
             "barnacles and small shells, clearly darker than the floor, impassable",
  "face": "a built temple wall of pale sea-green blocks seen from the front, a carved band of scallop shells and "
          "waves every 48 px (the repeat), a tide line of barnacles, wet streaks. The cap is a scalloped cornice "
          "continuing the ceiling; the foot is a plinth crusted with shells against the floor",
  "floor": "the shrine's floor of pale sea-green flagstones, wet sheen, small shells and sand in the joints",
  "g2": "the pearl mosaic", "g2_desc": "a mosaic path of white, pearl and pale coral tesserae in wave patterns; "
        "plainly different from the flagstones, in the same light",
  "water": "clear aquamarine sea water standing in the drowned halls, pale caustic light lines on it, a few "
           "bubbles; no waves",
  "rubble": "a heap of fallen shell-carved blocks, a broken coral branch with shells, a toppled pearl urn",
  "edges": {"kerb": True, "soft": False, "foam": "glint"}, "g2_char": "+",
  "refs": [f"{UA}/cs3tex/cs3-tex-temple.png", f"{UA}/cs6tex/cs6-tex-coral.png"],
  "distinct": "Must look clearly different from both reference sets (a dark sunken temple of the fen and a coral "
              "lagoon): a pale celadon mermaid temple with shell carvings."},
 {"job": "cl-tex-mirage", "pack": "cl_mirage", "id": "mirage", "maps": "mirage-1f .. -3f",
  "title": "the Mirage Tower (an ancient tower of sandstone rising out of the desert, its inside built of warm "
           "dressed sandstone with turquoise glazed tile)",
  "palette": "Warm sand, apricot and honey sandstone, turquoise and lapis glazed tile, a little terracotta, warm "
             "brown shadows",
  "ceiling": "the tower's wall tops seen from directly above: thick warm sandstone blocks, wind-scoured, a "
             "turquoise tile edging, clearly darker than the floor, impassable",
  "face": "a built sandstone wall seen from the front: big honey-coloured blocks, a band of turquoise glazed "
          "tiles with a star pattern every 48 px (the repeat), wind-worn edges, sand in the joints. The cap is a "
          "sandstone cornice continuing the ceiling; the foot is a sanded plinth against the floor",
  "floor": "the tower's floor of warm sandstone flags, sand drifted into the joints",
  "g2": "the glazed tile floor", "g2_desc": "a floor of turquoise and lapis glazed tiles in a star-and-cross "
        "pattern, a little worn; plainly different from the sandstone, in the same light",
  "water": "the tower's central shaft seen from above: a deep dark void falling away, the far walls fading to "
           "black, faint motes of dust in a shaft of light; no water",
  "rubble": "a heap of fallen sandstone blocks, a drift of sand with a broken tile, a toppled clay urn",
  "edges": {"kerb": True, "soft": False}, "g2_char": "+",
  "refs": [f"{UA}/cs6tex/cs6-tex-oasis.png", f"{UA}/cs6tex/cs6-tex-sandtomb.png"],
  "distinct": "Must look clearly different from both reference sets (an oasis ruin and a sand tomb): a built tower "
              "of honey sandstone with bright turquoise tile."},
 {"job": "cl-tex-sky-tech", "pack": "cl_sky", "id": "sky_tech", "maps": "sky-castle-1f .. -5f",
  "title": "the Sky Castle (the flying fortress of an ancient high-technology people: smooth metal panels, "
           "glowing conduits, glass, clouds outside)",
  "palette": "Cool silver-grey and gunmetal metal, white enamel, glowing cyan and pale green light lines, a little "
             "brass, deep blue-black shadows, sky blue",
  "ceiling": "the castle's hull and wall tops seen from directly above: smooth gunmetal panels with seams, "
             "rivets and thin cyan light lines, clearly darker than the floor, impassable",
  "face": "a built wall of smooth metal panels seen from the front: tall silver-grey plates, a band of glowing cyan "
          "conduit and small lit glyphs every 48 px (the repeat), recessed seams, a vent grille. The cap is a "
          "rounded metal coping continuing the ceiling; the foot is a dark kick-plate against the floor",
  "floor": "the castle's floor of large square brushed-metal deck plates, fine seams, tiny rivets",
  "g2": "the lit walkway", "g2_desc": "a walkway of white enamel tiles with a thin glowing cyan line between them; "
        "plainly different from the metal deck, in the same light",
  "water": "the open sky beneath the castle seen from above through a gap in the deck: soft blue sky with white "
           "clouds drifting far below; no water",
  "rubble": "a heap of broken metal panels and wire, a toppled dead robot's arm, a cracked glowing crystal core",
  "edges": {"kerb": True, "soft": False}, "g2_char": "+",
  "refs": [f"{UA}/cs7tex/cs7-tex-windworks.png", f"{UA}/cs7tex/cs7-tex-vaults.png"],
  "distinct": "Must look clearly different from both reference sets (a wooden-and-iron sky dock and star vaults): "
              "smooth ancient high technology, silver metal and cyan light, no wood, no stone."},
]
