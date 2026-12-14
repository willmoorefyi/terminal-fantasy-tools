"""AR-N renders (scratch). jobs: name:seed[:strength]  — every paid call goes through gen/bedrock.py invoke (purpose ar_npc)."""
import sys, json, os
sys.path.insert(0, '/Users/wlmmoor/personal/ff-game/assets-src'); sys.path.insert(0, '/tmp/ar-n')
from gen import bedrock as B
from PIL import Image
from prompts import P
OUT = '/tmp/ar-n/out'
CNEG = ("background, scenery, landscape, ground, floor, cast shadow, water, text, letters, label, watermark, "
        "signature, frame, border, blurry, photo, photorealistic, 3d render, extra limbs, cropped, cut off")
POS = ("Pixel art RPG field sprite sheet on a pure white background, nine frames in three rows of the same "
       "character: {obj}. Top row facing the viewer, middle row seen from behind, bottom row side view facing right. "
       "16-bit SNES JRPG town NPC, chibi proportions with a large head, clean dark outline, flat cel shading, light "
       "from the top left")
BACK = ("Pixel art RPG field sprite strip on a pure white background, three walking frames in one row of the same "
        "character seen from behind, back view facing away from the viewer, only the back of the head visible, face "
        "not visible: {obj}. 16-bit SNES JRPG town NPC, chibi proportions with a large head, clean dark outline, flat "
        "cel shading, light from the top left")
SIDE = ("Pixel art RPG field sprite strip on a pure white background, three walking frames in one row of the same "
        "character in side view, profile facing right: {obj}. 16-bit SNES JRPG town NPC, chibi proportions with a "
        "large head, clean dark outline, flat cel shading, light from the top left")
def run(name, seed, strength=None, guide=None, mode=None):
    s = P[name]; st = float(strength) if strength else s['strength']; g = guide or s['guide']
    if mode == 'back' and not g.endswith('_up.png'): g = g[:-4] + '_up.png'
    if mode == 'side' and not g.endswith('_side.png'): g = g[:-4] + '_side.png'
    pos = {'back': BACK, 'side': SIDE}.get(mode, POS).format(obj=s.get('back_obj', s['obj']) if mode == 'back' else s['obj'])
    body = {"image": B.png_b64(Image.open(g).convert('RGB')), "prompt": pos, "negative_prompt": CNEG,
            "control_strength": st, "seed": seed, "output_format": "png", "style_preset": "pixel-art"}
    key = B.cache_key('structure', body); img = B.invoke('structure', body, paid=True, purpose='ar_npc')
    tag = f"{name}_{dict(back='b', side='d').get(mode, 's')}{int(st*100)}_{seed}" + (f"_{os.path.basename(g)[:-4]}" if guide else ""); img.save(f"{OUT}/{tag}.png")
    json.dump({"name": name, "seed": seed, "strength": st, "guide": g, "prompt": body['prompt'], "key": key,
               "model": "structure", "purpose": "ar_npc"}, open(f"{OUT}/{tag}.json", 'w'), indent=1)
    print("ok", tag, key, img.size, flush=True)
if __name__ == '__main__':
    for job in sys.argv[1:]:
        p = job.split(':')
        try: run(p[0], int(p[1]), p[2] or None if len(p) > 2 else None, (p[3] or None) if len(p) > 3 else None, p[4] if len(p) > 4 else None)
        except SystemExit as e: print("REFUSED", job, e, flush=True)
        except Exception as e: print("FAIL", job, repr(e)[:300], flush=True)
