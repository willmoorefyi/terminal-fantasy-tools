"""CD-P: Bedrock concept boards and candidate cells for the Cardia dragon great village (scratch).
    python3 -I /tmp/cd-p/_tools/cdgen.py list | run <id>... | used
Calls go through the main checkout's gate (gen/bedrock.invoke, purpose ar_dragon)."""
from __future__ import annotations
import json, sys
from pathlib import Path
REPO = Path("/Users/wlmmoor/personal/ff-game")
sys.path.insert(0, str(REPO / "assets-src"))
from gen import bedrock as B  # noqa: E402

OUT = Path.home() / "temp" / "ff-game" / "cardia" / "raw"
PURPOSE, MY_CAP = "ar_dragon", 24
STYLE = ("16-bit SNES JRPG pixel art, crisp dark outline, flat cel shading, light from the top left, limited palette, "
         "an original design")
NEG = ("photo, photorealistic, 3d render, blurry, soft focus, text, letters, watermark, signature, logo, people, "
       "characters, frame, border, vanishing point perspective")
SPRITE = ("Single game sprite on a pure white background, seen from the front at a high three-quarter angle, like a "
          "sticker cut out, nothing around it, empty white space on every side. ")
BOARD = ("A screenshot of a 16-bit SNES JRPG dungeon interior map, three-quarter top-down view from high above, "
         "no characters, no text, no user interface: ")
REQ: dict[str, tuple] = {}
def add(rid, prompt, seed, aspect="1:1", neg=NEG):
    REQ[rid] = ("ultra", {"prompt": prompt + " " + STYLE, "negative_prompt": neg, "seed": seed, "aspect_ratio": aspect,
                          "output_format": "png"})

# ── concept boards ──
add("cd_board_hall", BOARD + "the great hall of an underground dragon city carved beneath a volcanic sea island: walls "
    "of black basalt carved with overlapping dragon-scale relief under a thin band of gold, a vaulted gateway shaped "
    "like two folded dragon wings, rows of basalt pillars coiled by carved dragons, tall ember braziers on clawed iron "
    "feet, a glowing lava channel in a stone trough crossing the floor under a small stone bridge, a raised dais at the "
    "far wall with a great horned throne and crimson banners, heaps of gold.", 201, "16:9")
add("cd_board_roost", BOARD + "the hatchery and roost galleries of an underground dragon city: round nests of dark "
    "stone ringed with glowing embers holding large speckled dragon eggs, warm vents with wisps of steam, tiers of "
    "carved basalt ledges and claw-worn stone perches along the walls, shafts of pale daylight falling from openings "
    "high in the rock, black basalt walls with dragon-scale carving, jade green moss.", 202, "16:9")
add("cd_board_grotto", BOARD + "a sea grotto quarter under an island inside an underground dragon city: a pool of "
    "glowing teal sea water lapping at black basalt steps, coral, shells and kelp, a small market of carved stone "
    "counters with baskets of fish, pearls and gems, a round bronze vault door with a dragon head boss guarding a "
    "treasure hoard of gold coins and goblets, ember lanterns.", 203, "16:9")
add("cd_board_cutaway", "A cross-section cutaway illustration in 16-bit SNES JRPG style: a cluster of small green "
    "islands in a dark blue sea seen from the side, and beneath the sea floor one vast carved underground dragon city "
    "of black basalt halls lit by orange ember light, wide tunnels and stairways rising from the city up into every "
    "island, a great central hall with a throne, glowing lava channels, nests of dragon eggs, a sea grotto.", 204,
    "16:9", NEG.replace(", frame, border", ""))
# ── candidate theme cells ──
add("cd_wall", "A flat seamless texture swatch, front view, filling the whole frame: a carved wall of black basalt "
    "blocks covered in overlapping dragon-scale relief, a thin inlaid band of dull gold along the top, faint ember-red "
    "glow in the deep joints.", 211)
add("cd_floor", "A flat seamless texture swatch seen from directly above, filling the whole frame: a floor of dark "
    "grey-violet obsidian flagstones cut as interlocking hexagonal dragon scales, worn smooth, thin lines of warm amber "
    "light in the seams.", 212)
add("cd_statue", SPRITE + "A black basalt statue of a winged dragon sitting upright on a square carved plinth, wings "
    "folded against its back, head raised proudly, gold inlaid eyes and horns.", 213)
add("cd_pillar", SPRITE + "A tall massive round pillar of black basalt with a carved dragon coiling around it from the "
    "square plinth up to the capital, a dull gold band at the capital.", 214)
add("cd_arch", SPRITE + "A grand stone gateway arch seen straight from the front, made of black basalt carved as two "
    "huge dragon wings meeting at the top over an open dark passage, a dragon head keystone with gold horns, two "
    "crimson banners hanging on either side.", 215)
add("cd_throne", SPRITE + "A great throne dais for a dragon king: a wide stepped platform of black basalt, a huge "
    "horned throne carved like a dragon skull, gold trim, a crimson cloth runner down the steps.", 216)
add("cd_hoard", SPRITE + "A dragon's treasure hoard: a wide low mound of gold coins with goblets, a crown, red and "
    "blue gems and a jewelled sword stuck in the top.", 217)
add("cd_nest", SPRITE + "A dragon nest: a low ring of dark stone filled with glowing orange embers, holding three large "
    "speckled dragon eggs, cream with teal and crimson spots.", 218)
add("cd_brazier", SPRITE + "A tall iron brazier standing on three dragon claw feet, holding a bowl of bright orange "
    "fire, a small dragon head cast on the bowl's rim.", 219)
add("cd_perch", SPRITE + "A dragon roost perch: a tall carved black basalt post with a curved stone crossbar worn smooth "
    "by claws, a shallow stone water bowl at its foot.", 220)


# ── round 2: retries ──
add("cd_board_hall2", BOARD + "the throne hall of a dragon king deep under a sea island, red, black and gold: a long "
    "hall floored with dark hexagonal scale tiles, a crimson carpet running up wide basalt steps to a huge throne "
    "carved as a seated dragon with spread wings, two rows of black dragon statues on plinths, pillars coiled by carved "
    "dragons, tall iron braziers of orange fire, a lava channel along both side walls, a gateway shaped like two "
    "folded dragon wings, heaps of gold coins in alcoves.", 205, "16:9")
add("cd_board_roost2", BOARD + "the hatchery of an underground dragon village: a warm cavern of black basalt with "
    "round stone nests full of glowing orange embers each holding three large speckled dragon eggs, a lava stream in a "
    "carved trough with a stone bridge, claw-worn stone perches, jade moss, steam vents, a high gallery with a carved "
    "dragon frieze, iron braziers.", 206, "16:9")
add("cd_board_cutaway2", "A side-view cross-section diagram in 16-bit SNES JRPG pixel art: the sea surface across the "
    "middle with five small grassy islands poking above it, and below the waterline and the rock one huge underground "
    "dragon city cut open like an ant farm, many chambers of black basalt lit orange, connected by tunnels, a separate "
    "spiral stair rising from the city up into each island, a great throne hall in the middle.", 207, "16:9",
    NEG.replace(", frame, border", ""))
add("cd_wall2", "A flat seamless texture swatch, front view, filling the whole frame: a carved wall of black basalt "
    "whose surface is relief-carved into rows of large overlapping dragon scales like roof tiles, a thin band of dull "
    "gold inlay running along the top, deep shadows between the scales.", 221)
add("cd_pillar2", SPRITE + "A short massive square pillar of black basalt as wide as it is half tall, a carved dragon "
    "coiled around its shaft with its head resting on the capital, a band of dull gold at the capital, a broad square "
    "plinth.", 222)
add("cd_hoard2", SPRITE + "A dragon's treasure hoard on a pure white background: a wide low mound of spilled gold coins "
    "with golden goblets, a crown, red and blue gems and a jewelled sword stuck upright in the top, nothing behind it.",
    223)

def used() -> int:
    return sum(r.get("event") == "request" and r.get("pass") == "AR" and r.get("purpose") == PURPOSE
               for r in B.read_br_ledger())

def run(rid):
    model, b = REQ[rid]
    key = B.cache_key(model, b)
    if not B.is_cached(key) and used() >= MY_CAP:
        raise SystemExit(f"CD-P cap of {MY_CAP} reached")
    img = B.invoke(model, b, paid=True, purpose=PURPOSE)
    OUT.mkdir(parents=True, exist_ok=True)
    img.save(OUT / f"{rid}.png")
    (OUT / f"{rid}.json").write_text(json.dumps({"id": rid, "model": model, "key": key, "seed": b.get("seed"),
                                                 "prompt": b["prompt"], "size": img.size}, indent=2))
    print(rid, model, key, img.size, flush=True)

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "list":
        print("\n".join(REQ))
    elif cmd == "used":
        print(used())
    elif cmd == "run":
        for r in (sys.argv[2:] or list(REQ)):
            try:
                run(r)
            except SystemExit:
                raise
            except Exception as e:  # noqa: BLE001
                print(r, "FAILED", str(e)[:300], flush=True)
