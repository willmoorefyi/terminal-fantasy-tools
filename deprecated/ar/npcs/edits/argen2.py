"""AR-N2 renders (scratch): the ancient robot's side strips. Every paid call goes through the main checkout's
gen/bedrock.py invoke(..., paid=True, purpose='ar_npc')."""
import sys, json, os
sys.path.insert(0, '/Users/wlmmoor/personal/ff-game/assets-src')
from gen import bedrock as B
from PIL import Image
OUT = '/tmp/ar-n2/out'
CNEG = ("background, scenery, landscape, ground, floor, grass, cast shadow, water, text, letters, label, watermark, "
        "signature, frame, border, blurry, photo, photorealistic, 3d render, extra limbs, extra arms, cropped, cut off, "
        "front view, facing the viewer, orange, red, yellow-green")
SIDE = ("Pixel art RPG field sprite strip on a pure white background, three walking frames in one row of the same "
        "character in side view, profile facing right, walking to the right: {obj}. 16-bit SNES JRPG field sprite, "
        "chibi proportions with a large head, clean dark outline, flat cel shading, light from the top left")
OBJ = {
 'v1': ("an original ancient robot of a forgotten sky fortress, seen from the side: a round verdigris-green metal head "
        "with one dim yellow eye and a bent bronze antenna loop on top, a verdigris-green chest plate with dark bronze "
        "rivets, both arms hanging straight down at its sides close to the body, verdigris-green arm plates with dark "
        "bronze elbow joints, thick verdigris-green legs with dark bronze knee joints, dark bronze feet; only "
        "verdigris green, teal and dark rusted bronze in every frame"),
 'v2': ("a heavy humanoid robot walking in profile: a round teal-green verdigris head with a single small glowing "
        "yellow eye facing right and a brass ring antenna, a barrel-shaped verdigris body, one arm visible at its "
        "side swinging slightly, thick legs taking a step, rusted brown-bronze joints and feet, the same verdigris "
        "teal and bronze colours in all three frames"),
}
def run(var, seed, strength, guide):
    body = {"image": B.png_b64(Image.open(guide).convert('RGB')), "prompt": SIDE.format(obj=OBJ[var]),
            "negative_prompt": CNEG, "control_strength": float(strength), "seed": int(seed), "output_format": "png",
            "style_preset": "pixel-art"}
    key = B.cache_key('structure', body); img = B.invoke('structure', body, paid=True, purpose='ar_npc')
    tag = f"robot_ancient3_{var}_d{int(float(strength)*100)}_{seed}_{os.path.basename(guide)[:-4]}"
    img.save(f"{OUT}/{tag}.png")
    json.dump({"var": var, "seed": int(seed), "strength": float(strength), "guide": guide, "prompt": body['prompt'],
               "negative_prompt": CNEG, "key": key, "model": "structure", "purpose": "ar_npc"},
              open(f"{OUT}/{tag}.json", 'w'), indent=1)
    print("ok", tag, key, img.size, flush=True)
if __name__ == '__main__':
    for job in sys.argv[1:]:
        var, seed, st, g = job.split(':')
        try: run(var, seed, st, g)
        except SystemExit as e: print("REFUSED", job, e, flush=True)
        except Exception as e: print("FAIL", job, repr(e)[:300], flush=True)
