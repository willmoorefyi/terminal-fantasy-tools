"""AR-W: Bedrock requests for the town themes (scratch; calls go through the main checkout's gate).

    python3 -I /tmp/ar-w/argen.py list
    python3 -I /tmp/ar-w/argen.py run <id> [<id> ...]      # paid, purpose ar_towns
    python3 -I /tmp/ar-w/argen.py used
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path("/Users/wlmmoor/personal/ff-game")
sys.path.insert(0, str(REPO / "assets-src"))
sys.path.insert(0, "/tmp/ar-w")

from gen import bedrock as B  # noqa: E402
import guides as G  # noqa: E402

OUT = Path.home() / "temp" / "ff-game" / "ar" / "towns"
PURPOSE = "ar_towns"
MY_CAP = 80

STYLE = ("16-bit SNES JRPG pixel art, crisp dark outline, flat cel shading, light from the top left, limited palette, "
         "an original design")
NEG = ("photo, photorealistic, 3d render, blurry, soft focus, text, letters, watermark, signature, logo, people, "
       "characters, frame, border, vanishing point perspective")
FACADE = ("a single building facade for a top-down 2D RPG town tileset, seen straight from the front: the roof seen "
          "from above at a steep angle fills the top, the front wall faces the viewer below it, on a plain white "
          "background, nothing around it. ")
SPRITE = ("Single game sprite on a pure white background, seen from the front at a high three-quarter angle, like a "
          "sticker cut out, nothing around it, empty white space on every side. ")
SHEET = ("Three separate game sprites spaced far apart in a row on a pure white background, each one small and "
         "isolated, seen from the front at a high three-quarter angle, nothing touching, empty white space between "
         "and around them: ")
BOARD = ("A screenshot of a 16-bit SNES JRPG town map, three-quarter top-down view from high above, a street of the "
         "town with several buildings, paved lanes and props, no characters, no text, no user interface. ")


def ultra(prompt, seed, aspect="1:1"):
    return "ultra", {"prompt": prompt + " " + STYLE, "negative_prompt": NEG, "seed": seed, "aspect_ratio": aspect,
                     "output_format": "png"}


def structure(prompt, guide_kw, seed, strength=0.8):
    img = G.house(**guide_kw)
    return "structure", {"prompt": FACADE + prompt + " " + STYLE, "negative_prompt": NEG + ", ground, grass, sky",
                         "image": B.png_b64(img), "control_strength": strength, "seed": seed, "output_format": "png",
                         "style_preset": "pixel-art"}, img


def i2i(prompt, guide_kw, seed, strength=0.6):
    img = G.house(**guide_kw)
    return "sd35", {"prompt": FACADE + prompt + " " + STYLE, "negative_prompt": NEG + ", ground, grass, sky, water",
                    "image": B.png_b64(img), "mode": "image-to-image", "strength": strength, "seed": seed,
                    "output_format": "png"}, img


H2 = dict(w=5, h=5, roof_rows=2)                 # the 2-storey 5x5 house of every town (door col 2, windows 1, 3)

REQ: dict[str, tuple] = {}


def add(rid, town, kind, *a, **k):
    REQ[rid] = (town, kind, a, k)


# ── Cornelia: a classic medieval village ──
add("cor_board", "cornelia", "ultra", BOARD + "A classic medieval village: half-timbered cottages with cream plaster "
    "and dark oak beams, steep red clay tile and golden thatch roofs, stone chimneys, flower boxes, a village green "
    "with a stone well, a timber market hall on posts, hay carts, wooden fences, cobbled lanes.", 11, "16:9")
add("cor_house", "cornelia", "i2i", "A medieval half-timbered two-storey townhouse: cream lime plaster between "
    "dark oak beams and diagonal braces, a steep red clay tile roof, small leaded windows with wooden flower boxes of "
    "red geraniums, a heavy oak plank door with iron straps, a grey fieldstone footing.",
    {**H2, "roof_kind": "tile", "timber": True, "fills": dict(roof=(175, 70, 50), wall=(232, 220, 190), trim=(120, 115, 110), window=(50, 40, 40), door=(100, 65, 40))}, 21, 0.76)
add("cor_hall", "cornelia", "ultra", SPRITE + "A medieval timber market hall: a steep red tile roof on thick oak "
    "posts over an open ground floor with market tables of bread and cloth, a small clock gable, stone steps.", 31)
add("cor_props", "cornelia", "ultra", SHEET + "a round stone village well under a little shingled hood with a rope and "
    "bucket; a wooden hay cart full of golden hay; a timber notice board with pinned parchments under a tiny roof.", 41)

# ── Pravoka: a port city of pirates and traders ──
add("pra_board", "pravoka", "ultra", BOARD + "A rough harbour port of pirates and traders: tarred dark timber houses "
    "on salt-stained stone, weathered blue-grey shingle roofs, porthole windows, rope and net trims, ship lanterns, "
    "striped canvas trade stalls of spices and silks, stacked cargo crates and barrels, a wooden quay with a crane, "
    "a pirate tavern with a ship's stern built into its front.", 12, "16:9")
add("pra_house", "pravoka", "i2i", "A harbour townhouse of tarred dark timber planks over a salt-stained stone "
    "ground floor, a weathered slate-blue shingle roof, round brass porthole windows, a thick rope coiled along the "
    "eave, a ship lantern by a plank door painted sea green.",
    {**H2, "roof_kind": "shingle", "win": "round", "fills": dict(roof=(80, 95, 115), wall=(70, 50, 40), trim=(130, 125, 115), window=(40, 55, 70), door=(60, 120, 110))}, 22, 0.76)
add("pra_tavern", "pravoka", "ultra", SPRITE + "A pirate tavern building: the carved stern of an old wrecked galleon "
    "built into the front of a tarred timber house, stern gallery windows glowing warm, a skull and crossed cutlasses "
    "sign board, rum barrels stacked by the door, a ragged black flag on the roof.", 32)
add("pra_stalls", "pravoka", "ultra", SHEET + "a trader's market stall with a red and cream striped canvas awning and "
    "sacks of colourful spices; a wooden dockside crane hoist with a rope and a hanging cargo net; a pile of cargo "
    "crates, barrels and a coil of rope.", 42)

# ── Elfheim: the elf city ──
add("elf_board", "elfheim", "ultra", BOARD + "An elegant elf city in a forest: houses of pale moonstone with sweeping "
    "curved roofs of verdigris green copper whose eaves curl up like leaves, slender pointed leaf-arch windows of "
    "stained glass, round moon doors, silver filigree, living trees grown into the buildings, glowing flower "
    "lanterns, a reflecting pool, white stone paths among moss.", 13, "16:9")
add("elf_house", "elfheim", "i2i", "An elven house of pale moonstone with silver filigree trim, a sweeping "
    "curved roof of verdigris green copper leaf-shaped shingles with upturned corners and a silver finial, slender "
    "pointed leaf-arch windows of soft violet and green stained glass, a round carved wooden moon door, ivy at the "
    "corners.", {**H2, "roof_kind": "curved", "win": "leaf", "door_kind": "round", "fills": dict(roof=(70, 150, 130), wall=(225, 225, 210), trim=(190, 195, 200), window=(120, 90, 170), door=(140, 100, 60))}, 23, 0.76)
add("elf_tree", "elfheim", "ultra", SPRITE + "An elven great-tree shrine: an ancient silver-barked tree whose roots "
    "wrap a small moonstone shrine with a green copper curved roof, a spiral stair of pale wood round the trunk, "
    "hanging glowing lantern flowers in the canopy.", 33)
add("elf_props", "elfheim", "ultra", SHEET + "a tall slender silver lamp post shaped like a lily holding a glowing "
    "pale blue flower lantern; a round moonstone moon-gate arch wrapped in ivy; a small round reflecting pool edged "
    "in white stone with lily pads.", 43)

# ── Melmond: the village under the vampire's siege ──
add("mel_board", "melmond", "ultra", BOARD + "A grim farming village under siege by a vampire, at dusk: sagging grey "
    "timber houses with missing shingles, windows boarded up with crossed planks, braids of garlic over the doors, "
    "barricades of overturned carts, crates and sharpened stakes across the lanes, a graveyard of crooked headstones "
    "and fresh graves, dead trees, crows, braziers, candles in a few windows, withered fields.", 14, "16:9")
add("mel_house", "melmond", "i2i", "A grim village house under siege: grey weathered timber walls, a sagging "
    "dark shingle roof with missing shingles and gaps, windows boarded up with crossed rough planks, a braid of "
    "white garlic and a painted holy sun sign on the battered door, scorch marks.",
    {**H2, "roof_kind": "shingle", "win": "square", "boards": True, "fills": dict(roof=(70, 65, 70), wall=(120, 110, 100), trim=(80, 75, 70), window=(40, 35, 35), door=(90, 60, 45))}, 24, 0.76)
add("mel_barricade", "melmond", "ultra", SPRITE + "A village barricade blocking a lane: an overturned hay cart, "
    "stacked crates and sacks, a row of sharpened wooden stakes pointing outward, a braid of garlic hanging from a "
    "stake, a torch.", 34)
add("mel_props", "melmond", "ultra", SHEET + "a crooked graveyard plot of three weathered headstones and a fresh dirt "
    "grave mound; an iron watch-fire brazier with flames on a tripod; a wooden coffin on a small hand cart.", 44)

# ── Crescent Lake: a canal city like Venice ──
add("cre_board", "crescent", "ultra", BOARD + "A canal city on a lake in the style of Venice: canals of green water "
    "between the streets, tall narrow palazzi in ochre, terracotta and rose stucco with pointed gothic arched windows "
    "and loggias, small balconies with stone balustrades, low terracotta roofs with funnel chimneys, striped mooring "
    "poles, black gondolas, arched stone footbridges, a brick bell tower, a paved piazza.", 15, "16:9")
add("cre_house", "crescent", "structure", "A Venetian canal palazzo: warm rose and ochre stucco walls with white "
    "Istrian stone trim, pointed gothic ogee arched windows with white tracery, a small stone balcony with a "
    "balustrade on the upper floor, a low terracotta tile roof behind a white cornice, an arched water door.",
    {**H2, "roof_kind": "lowtile", "win": "ogee", "door_kind": "ogee", "balcony": True}, 25)
add("cre_bridge", "crescent", "ultra", SPRITE + "A small humpbacked stone footbridge in the style of Venice, seen "
    "from above at a high angle, crossing from left to right: one arch of pale Istrian stone with low white "
    "balustrades, worn steps.", 35)
add("cre_gondola", "crescent", "ultra", SHEET + "a sleek black gondola boat with a red cushion seat seen from above at "
    "a high angle; two blue and white striped wooden mooring poles with gilded tops; a stone wellhead with a carved "
    "lion relief.", 45)

add("cre_house_i", "crescent", "i2i", REQ["cre_house"][2][0],
    {**REQ["cre_house"][2][1], "fills": dict(roof=(190, 90, 60), wall=(205, 120, 120), trim=(230, 225, 210),
                                              window=(60, 40, 35), door=(110, 70, 40))}, 25, 0.6)
add("cre_house_i2", "crescent", "i2i", REQ["cre_house"][2][0], REQ["cre_house_i"][2][1], 26, 0.76)

# ── the Cave of the Dwarves: the dwarves' grand hall ──
add("dwf_board", "dwarf-hall", "ultra", "A screenshot of a 16-bit SNES JRPG dungeon interior map, three-quarter "
    "top-down view: the grand hall of the dwarves carved inside a mountain, walls of dark granite carved with "
    "geometric rune knotwork bands and inlaid gold, massive square pillars with bronze capitals, statues of "
    "bearded dwarf kings holding hammers, a glowing forge with an anvil, mine carts on rails, hanging braziers, "
    "long stone tables, no characters, no text.", 16, "16:9")
add("dwf_wall", "dwarf-hall", "ultra", "A flat seamless texture swatch, front view, filling the whole frame: a "
    "carved dwarven hall wall of dark charcoal granite blocks with a band of geometric angular rune knotwork inlaid "
    "with gold, bronze rivets, a carved stone cornice.", 26)
add("dwf_statue", "dwarf-hall", "ultra", SPRITE + "A stone statue of a bearded dwarf king in armour, standing on a "
    "square carved plinth, both hands resting on a great war hammer, a gold inlaid crown, dark granite.", 36)
add("dwf_props", "dwarf-hall", "ultra", SHEET + "a massive square dwarven pillar of dark granite with a bronze "
    "capital and rune bands; a stone forge with glowing orange coals, a chimney hood and an anvil; an iron mine cart "
    "full of ore on a short rail track.", 46)

# ── Lufenia: a techno-futuristic Roman town ──
add("luf_board", "lufenia", "ultra", BOARD + "A techno-futuristic Roman town: white marble villas with domed roofs of "
    "white metal and gold ribs, colonnades of fluted columns with glowing cyan light panels in their capitals, "
    "laurel wreath motifs, glowing cyan circuit lines inlaid in the marble paving, a forum with a holographic "
    "obelisk fountain, an aqueduct carrying a glowing energy conduit, brass sliding doors.", 17, "16:9")
add("luf_house", "lufenia", "i2i", "A techno-futuristic Roman villa: white marble walls with fluted pilasters, "
    "thin glowing cyan circuit lines inlaid along the frieze, a low white metal dome roof with gold ribs and a "
    "small glowing cupola, narrow arched windows of blue glass, a brass sliding door under a lit lintel with a "
    "laurel wreath emblem.", {**H2, "roof_kind": "dome", "win": "arch", "door_kind": "slide", "columns": True, "fills": dict(roof=(196, 202, 220), wall=(236, 232, 220), trim=(210, 180, 90), window=(60, 120, 190), door=(190, 150, 70))}, 27, 0.76)
add("luf_forum", "lufenia", "ultra", SPRITE + "A futuristic Roman forum fountain: a round marble basin of glowing "
    "cyan water, a slender white and gold obelisk at the centre wrapped in floating holographic rings of light, "
    "laurel reliefs on the basin.", 37)
add("luf_props", "lufenia", "ultra", SHEET + "a white marble statue of a laurel-crowned mechanical legionary with a "
    "glowing cyan visor; a slender light pylon lamp post of white metal and gold with a glowing cyan orb; a short "
    "section of a marble aqueduct arch carrying a glowing energy channel.", 47)

# ── Onrac (proposal): a tidal pilgrim harbour bound to the Water Shrine ──
add("onr_board", "onrac", "ultra", BOARD + "A tidal pilgrim harbour town: whitewashed coral-stone houses raised on "
    "wooden stilts over wet tidal sand flats and shallow pools, round sea-glass windows in teal and green, shell, "
    "wave and mermaid carvings, teal lanterns, a white bell tower, small pilgrim shrines facing the sea, a stone "
    "quay with a submarine pen.", 18, "16:9")
add("onr_alt", "onrac", "ultra", BOARD + "A harbour town built inside the ruins of a drowned ancient civilisation: "
    "huge weathered columns and broken arches of blue-green stone rising from shallow sea water, humble houses and "
    "wooden walkways built between and on top of them, coral, barnacles, teal lanterns.", 19, "16:9")
add("onr_house", "onrac", "i2i", "A whitewashed coral-stone pilgrim house raised on dark wooden stilts over "
    "wet tidal sand, a pale sea-green roof of rounded clay tiles, round sea-glass windows in teal and green, carved "
    "shell and wave reliefs over a teal door, a teal lantern.",
    {**H2, "roof_kind": "tile", "win": "round", "door_kind": "arch", "stilts": True, "fills": dict(roof=(120, 180, 170), wall=(240, 240, 232), trim=(90, 70, 55), window=(70, 170, 170), door=(40, 140, 150))}, 28, 0.76)
add("onr_props", "onrac", "ultra", SHEET + "a small white stone pilgrim shrine with a carved mermaid relief and a "
    "teal lantern, facing the sea; a pile of giant shells and a fishing net drying on a pole rack; a teal glass "
    "lantern post shaped like a wave crest.", 48)

# ── Gaia (proposal): a highland wind town of weather-watchers ──
add("gai_board", "gaia", "ultra", BOARD + "A highland wind town of weather watchers on grassy terraces: stone houses "
    "with thick green turf roofs, wooden windmills, lines of colourful prayer flags strung between poles, wind "
    "chimes, tall wooden kite towers with kites, weather vanes, a small stone observatory with a glass dome, dry "
    "stone walls, heather.", 20, "16:9")
add("gai_alt", "gaia", "ultra", BOARD + "A cliffside aerie town: wooden houses clinging to a high cliff, roofs of "
    "stretched sailcloth like wind sails, rope bridges between ledges, kites and prayer flags, wind chimes, "
    "clouds below.", 29, "16:9")
add("gai_house", "gaia", "i2i", "A highland stone house of grey fieldstone, a thick green turf roof with "
    "wildflowers, small deep-set windows with blue painted shutters, a wooden door under a tiny lintel, a brass "
    "weather vane and a string of wind chimes at the eave.",
    {**H2, "roof_kind": "turf", "win": "square", "shutters": True, "fills": dict(roof=(90, 140, 60), wall=(140, 135, 125), trim=(110, 100, 90), window=(40, 40, 50), door=(120, 85, 55))}, 30, 0.76)
add("gai_props", "gaia", "ultra", SHEET + "a tall wooden kite tower with a red and yellow kite on a line; a pole "
    "strung with a line of colourful prayer flags; a small round stone observatory with a glass storm dome and a "
    "weather vane.", 49)


# ── round 2: retries and the themed inns (a 4 x 5 prefab, door column 2, the inn sign on the eave) ──
INN = dict(w=4, h=5, roof_rows=2, door_col=2, windows=(1,))
add("cor_hall2", "cornelia", "ultra", SPRITE + "A small medieval timber market hall standing alone: a steep red clay "
    "tile roof with a tiny clock gable, carried on thick dark oak posts over an open ground floor with two market "
    "tables of bread and cloth, a stone base, the whole building small in the middle of the white space.", 51)
add("pra_house2", "pravoka", "i2i", "A rough harbour townhouse of overlapping tarred black-brown ship planks with "
    "visible nails over a salt-stained grey stone ground floor, a weathered slate-blue shingle roof patched with "
    "boards, round brass porthole windows with thick frames, a coil of ship rope along the eave, a hanging ship "
    "lantern, a sea-green plank door with iron bands.", {**REQ["pra_house"][2][1]}, 52, 0.82)
add("elf_props2", "elfheim", "ultra", SHEET.replace("Three", "Two") + "a round moon-gate arch of pale moonstone "
    "wrapped in flowering ivy, standing upright; a small elven shrine of white stone with a curved verdigris "
    "green copper roof and a glowing pale blue crystal inside.", 53)
add("cre_bridge2", "crescent", "ultra", "Single game sprite on a pure white background, a top-down 2D RPG tile seen "
    "from straight above with the front slightly visible, axis aligned, not isometric, not diagonal: a small "
    "humpbacked stone footbridge crossing a canal from left to right, pale Istrian stone with low white stone "
    "balustrades on its near and far sides, steps at both ends, nothing around it.", 54, "3:2")
add("luf_props2", "lufenia", "ultra", SHEET.replace("Three", "Two") + "a white marble statue of a laurel-crowned "
    "mechanical legionary with a glowing cyan visor and a gold shield on a plinth; a short section of a white marble "
    "aqueduct with two arches carrying a glowing cyan energy channel on top.", 55)
add("dwf_props2", "dwarf-hall", "ultra", SHEET + "an iron mine cart full of glittering ore on a short straight rail "
    "track; a hanging iron brazier on a chain with glowing coals; a long carved stone feast table with a bronze "
    "tankard.", 56)
FI = {
    "cornelia": ("A medieval village inn: a stone ground floor, a half-timbered cream plaster upper floor with dark "
                 "oak beams, a steep red tile roof, leaded windows with flower boxes, a heavy oak door, a hanging "
                 "lantern.", dict(roof=(175, 70, 50), wall=(232, 220, 190), trim=(120, 115, 110), window=(50, 40, 40),
                                  door=(100, 65, 40)), {"roof_kind": "tile", "timber": True}),
    "pravoka": ("A harbour sailors' inn: tarred dark ship-plank walls over grey stone, a slate-blue shingle roof, a "
                "ship's wheel mounted over the door, round porthole windows, a red and cream striped awning over the "
                "door, rope coils.", dict(roof=(80, 95, 115), wall=(70, 50, 40), trim=(130, 125, 115),
                                          window=(40, 55, 70), door=(60, 120, 110)),
                {"roof_kind": "shingle", "win": "round", "awning": True}),
    "elfheim": ("An elven inn of pale moonstone with silver filigree, a sweeping curved verdigris green copper roof "
                "with upturned leaf-shaped eaves, pointed leaf-arch stained glass windows glowing warm, a round moon "
                "door, a hanging flower lantern.", dict(roof=(70, 150, 130), wall=(225, 225, 210), trim=(190, 195, 200),
                                                       window=(120, 90, 170), door=(140, 100, 60)),
                {"roof_kind": "curved", "win": "leaf", "door_kind": "round"}),
    "melmond": ("A village inn under siege: grey weathered timber, a sagging dark shingle roof with gaps, one window "
                "boarded with crossed planks and one glowing with a candle, a braid of garlic and a painted holy sun "
                "on the battered door, a lantern.", dict(roof=(70, 65, 70), wall=(120, 110, 100), trim=(80, 75, 70),
                                                         window=(40, 35, 35), door=(90, 60, 45)),
                {"roof_kind": "shingle", "boards": True}),
    "crescent": ("A Venetian canal inn: ochre stucco with white Istrian stone trim, pointed gothic arched windows, a "
                 "small balcony with a balustrade, a low terracotta roof behind a white cornice, an arched door with "
                 "a striped mooring pole beside it.", dict(roof=(190, 90, 60), wall=(220, 170, 90), trim=(230, 225, 210),
                                                          window=(60, 40, 35), door=(110, 70, 40)),
                 {"roof_kind": "lowtile", "win": "ogee", "door_kind": "ogee", "balcony": True}),
    "lufenia": ("A techno-futuristic Roman inn: white marble with fluted pilasters, a low white metal dome with gold "
                "ribs, glowing cyan circuit lines in the frieze, narrow arched blue glass windows, a brass sliding "
                "door under a lit lintel.", dict(roof=(196, 202, 220), wall=(236, 232, 220), trim=(210, 180, 90),
                                                window=(60, 120, 190), door=(190, 150, 70)),
                {"roof_kind": "dome", "win": "arch", "door_kind": "slide", "columns": True}),
    "onrac": ("A whitewashed coral-stone pilgrims' inn on dark wooden stilts over wet tidal sand, a pale sea-green "
              "rounded tile roof, round sea-glass windows, a carved scallop shell over a teal arched door, a teal "
              "lantern.", dict(roof=(120, 180, 170), wall=(240, 240, 232), trim=(90, 70, 55), window=(70, 170, 170),
                               door=(40, 140, 150)), {"roof_kind": "tile", "win": "round", "door_kind": "arch",
                                                      "stilts": True}),
    "gaia": ("A highland inn of grey fieldstone with a thick green turf roof full of wildflowers, deep-set windows "
             "with blue shutters, a wooden door, a string of wind chimes and a small weather vane.",
             dict(roof=(90, 140, 60), wall=(140, 135, 125), trim=(110, 100, 90), window=(40, 40, 50),
                  door=(120, 85, 55)), {"roof_kind": "turf", "shutters": True}),
}
for _i, (_t, (_p, _f, _kw)) in enumerate(FI.items()):
    add(f"{_t[:3]}_inn", _t, "i2i", _p, {**INN, **_kw, "fills": _f}, 60 + _i, 0.78)

add("pra_house3", "pravoka", "i2i", REQ["pra_house2"][2][0], {**REQ["pra_house"][2][1]}, 57, 0.78)
add("mel_house2", "melmond", "i2i", "A grim village house under a vampire's siege: grey weathered timber and "
    "cracked plaster walls, a sagging dark shingle roof with missing shingles, every window boarded up with two "
    "rough crossed planks nailed over it, a braid of white garlic over the battered door with a painted holy sun "
    "sign, claw scratches.", {**REQ["mel_house"][2][1], "boards": "all"}, 58, 0.8)


def used() -> int:
    return sum(r.get("event") == "request" and r.get("pass") == "AR" and r.get("purpose") == PURPOSE
               for r in B.read_br_ledger())


def body(rid):
    town, kind, a, k = REQ[rid]
    if kind == "ultra":
        return town, *ultra(*a, **k), None
    m, b, img = (i2i if kind == "i2i" else structure)(*a, **k)
    return town, m, b, img


def run(rid):
    town, model, b, guide = body(rid)
    key = B.cache_key(model, b)
    if not B.is_cached(key) and used() >= MY_CAP:
        raise SystemExit(f"AR-W cap of {MY_CAP} reached")
    d = OUT / town / "raw"; d.mkdir(parents=True, exist_ok=True)
    if guide is not None:
        guide.save(d / f"{rid}_guide.png")
    img = B.invoke(model, b, paid=True, purpose=PURPOSE)
    img.save(d / f"{rid}.png")
    (d / f"{rid}.json").write_text(json.dumps({"id": rid, "model": model, "key": key, "seed": b.get("seed"),
                                               "prompt": b["prompt"], "size": img.size}, indent=2))
    print(rid, model, key, img.size)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "list":
        for r, (t, k, a, kw) in REQ.items():
            print(r, t, k)
    elif cmd == "used":
        print(used())
    elif cmd == "guides":
        for r in sys.argv[2:]:
            t, m, b, g = body(r); g.save(f"/tmp/ar-w/{r}_guide.png")
    elif cmd == "run":
        for r in sys.argv[2:]:
            try:
                run(r)
            except SystemExit:
                raise
            except Exception as e:  # noqa: BLE001
                print(r, "FAILED", str(e)[:300])
