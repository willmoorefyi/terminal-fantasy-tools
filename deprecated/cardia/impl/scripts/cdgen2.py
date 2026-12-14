"""CD re-rolls (scratch): python3 -I /tmp/cd/cdgen2.py run <id>... ; every paid call through gen/bedrock.invoke (ar_dragon)."""
import json, sys
from pathlib import Path
REPO = Path("/Users/wlmmoor/personal/ff-game")
sys.path.insert(0, str(REPO / "assets-src"))
from gen import bedrock as B
OUT = Path.home() / "temp/ff-game/cardia/impl/raw"
STYLE = ("16-bit SNES JRPG pixel art, crisp dark outline, flat cel shading, light from the top left, limited palette, "
         "an original design")
NEG = ("dragon, creature, animal, monster, photo, photorealistic, 3d render, blurry, soft focus, text, letters, watermark, signature, logo, people, "
       "characters, frame, border, vanishing point perspective, floor, ground, wall, shadow, vignette, chest, box")
SPRITE = ("Single game sprite on a plain pure white background, seen from the front at a high three-quarter angle, like a "
          "sticker cut out, nothing around it, no floor, no wall, empty white space on every side. ")
REQ = {}
def add(rid, prompt, seed):
    REQ[rid] = ("ultra", {"prompt": SPRITE + prompt + " " + STYLE, "negative_prompt": NEG, "seed": seed,
                          "aspect_ratio": "1:1", "output_format": "png"})
add("cd_hoard3", "A dragon's treasure hoard: a wide low mound of spilled gold coins with two golden goblets, a small "
    "crown and a few red and blue gems, on a plain pure white background, no floor, no wall, no chest.", 231)
add("cd_hoard4", "A pile of treasure only, no creature, no animal: a wide low mound of spilled gold coins with two golden goblets, a small "
    "crown and a few red and blue gems, on a plain pure white background, no floor, no wall, no chest.", 232)
add("cd_perch2", "A dragon roost perch: a tall black basalt post carved with scales, topped by a thick curved horizontal "
    "stone bar like a bird perch with deep claw marks, one end of the bar carved as a small dragon head, a round "
    "stone base.", 233)
add("cd_hoard5", "A flat wide heap of loose spilled gold coins lying in a low mound, two golden goblets and a few red and "
    "blue gems mixed in, nothing else.", 234)
def run(rid):
    model, b = REQ[rid]; key = B.cache_key(model, b)
    img = B.invoke(model, b, paid=True, purpose="ar_dragon")
    OUT.mkdir(parents=True, exist_ok=True); img.save(OUT / f"{rid}.png")
    (OUT / f"{rid}.json").write_text(json.dumps({"id": rid, "model": model, "key": key, "seed": b["seed"],
                                                 "prompt": b["prompt"], "size": img.size}, indent=2))
    print(rid, key, img.size, flush=True)
if __name__ == "__main__":
    for r in sys.argv[2:]:
        try: run(r)
        except SystemExit: raise
        except Exception as e: print(r, "FAILED", str(e)[:300], flush=True)
