"""AR-W3: Bedrock requests for Lufenia (scratch; through the main checkout's gate, purpose ar_towns)."""
import json, sys
from pathlib import Path
REPO = Path("/Users/wlmmoor/personal/ff-game")
sys.path.insert(0, str(REPO / "assets-src")); sys.path.insert(0, "/tmp/ar-w3")
from gen import bedrock as B
import lguides as L
OUT = Path.home() / "temp/ff-game/ar/towns/lufenia2/raw"
STYLE = ("16-bit SNES JRPG pixel art, crisp dark outline, flat cel shading, light from the top left, limited palette, "
         "clean smooth surfaces, an original design")
NEG = ("photo, photorealistic, 3d render, blurry, soft focus, text, letters, watermark, signature, logo, people, "
       "characters, frame, border, vanishing point perspective, ground, grass, sky, water, cracks, cracked stone, "
       "damage, ruins, marble veins, stains, dirt, glowing cracks")
FACADE = ("a single building facade for a top-down 2D RPG town tileset, seen straight from the front: the roof seen "
          "from above at a steep angle fills the top, the front wall faces the viewer below it, on a plain white "
          "background, nothing around it. ")
WALL = ("smooth clean polished white marble walls with fluted pilasters and gilded capitals, narrow arched windows of "
        "blue glass with gold keystones, a brass sliding door under a glowing cyan light lintel, a gold plinth, "
        "a white marble cornice with a thin glowing cyan light strip and a gold band")
WALL2 = ("smooth clean flawless white stucco walls painted plain white, fluted white pilasters with gilded capitals, "
         "narrow arched windows of blue glass with gold keystones, a brass sliding door under a glowing cyan light "
         "lintel, a gold plinth, a white cornice with a thin glowing cyan light strip and a gold band")
P = {
 "modular": ("A techno-futuristic Roman townhouse: a roof of rows of red terracotta Roman half-round tiles with a "
             "gilded ridge and small gold antefixes, " + WALL + ".", L.modular),
 "villa_t": ("A techno-futuristic Roman domed villa: a large terracotta dome with bold gold ribs and a gold finial "
             "holding a glowing cyan orb, on a white drum with a cyan light band, a small marble pediment porch with "
             "two columns over the door, " + WALL + ".", L.villa),
 "villa_m": ("A techno-futuristic Roman domed villa: a large white marble dome with bold gold ribs and a gold finial "
             "holding a glowing cyan orb, on a white drum with a cyan light band, a small marble pediment porch with "
             "two columns over the door, " + WALL + ".", lambda: L.villa(dome="marble")),
 "rotunda": ("A techno-futuristic Roman rotunda inn: a big white marble dome with bold gold ribs and a gold finial "
             "with a glowing cyan orb, a ring of fluted marble columns, " + WALL + ".", L.rotunda),
 "rotunda2": ("A techno-futuristic Roman rotunda inn: a big smooth glossy white enamel metal dome with bold gold "
             "ribs and a gold finial with a glowing cyan orb, a ring of fluted columns, " + WALL2 + ".", L.rotunda),
 "villa_m2": ("A techno-futuristic Roman domed villa: a large smooth glossy white enamel metal dome with bold gold "
             "ribs and a gold finial holding a glowing cyan orb, on a white drum with a cyan light band, a small "
             "pediment porch with two columns over the door, " + WALL2 + ".", lambda: L.villa(dome="marble")),
 "modular2": ("A techno-futuristic Roman townhouse: a roof of rows of red terracotta Roman half-round tiles with a "
             "gilded ridge and small gold antefixes, " + WALL2 + ".", L.modular),
 "villa_t2": ("A techno-futuristic Roman domed villa: a large red terracotta dome with bold gold ribs and a gold "
             "finial holding a glowing cyan orb, on a white drum with a cyan light band, a small pediment porch with "
             "two columns over the door, " + WALL2 + ".", L.villa),
 "hall":    ("A techno-futuristic Roman hall of the elders: a long red terracotta Roman tile roof with a gilded "
             "ridge, a small terracotta dome with gold ribs at its centre, a white marble temple pediment with a gold "
             "medallion over the door, " + WALL + ".", L.hall),
}
def body(name, seed, strength):
    prompt, fn = P[name]
    g = fn()
    return g, {"prompt": FACADE + prompt + " " + STYLE, "negative_prompt": NEG, "image": B.png_b64(g),
               "mode": "image-to-image", "strength": strength, "seed": seed, "output_format": "png"}
def run(name, seed, strength):
    g, b = body(name, seed, strength)
    key = B.cache_key("sd35", b)
    rid = f"luf3_{name}_{seed}_{int(strength*100)}"
    OUT.mkdir(parents=True, exist_ok=True)
    g.save(OUT / f"{rid}_guide.png")
    img = B.invoke("sd35", b, paid=True, purpose="ar_towns")
    img.save(OUT / f"{rid}.png")
    (OUT / f"{rid}.json").write_text(json.dumps({"id": rid, "model": "sd35", "key": key, "seed": seed,
        "strength": strength, "prompt": b["prompt"], "size": img.size}, indent=2))
    print(rid, key, img.size, flush=True)
if __name__ == "__main__":
    for a in sys.argv[1:]:
        n, s, st = a.split(":")
        try: run(n, int(s), float(st))
        except Exception as e: print(a, "FAILED", str(e)[:300], flush=True)
