"""AR-N back-row recolour by Stability style transfer: init = a back strip (the pose), style = the front render.
job: name:seed:init_tag:style_tag[:change[:fidelity]]   (purpose ar_npc, through gen/bedrock.py invoke)"""
import sys, json, os
sys.path.insert(0, '/Users/wlmmoor/personal/ff-game/assets-src'); sys.path.insert(0, '/tmp/ar-n')
from gen import bedrock as B
from PIL import Image
from prompts import P
OUT = '/tmp/ar-n/out'
NEG = ("face, front view, facing the viewer, eyes, new colours, background, scenery, ground, text, watermark, blurry, "
       "photo, 3d render, extra limbs, cropped")
BACK = ("Pixel art RPG field sprite strip on a pure white background, three walking frames of the same character "
        "seen from behind, back view facing away, face not visible: {obj}. The same colours and costume as the "
        "reference. 16-bit SNES JRPG town NPC, chibi proportions, clean dark outline, flat cel shading")
def run(name, seed, init, style, change=0.7, fid=0.9):
    body = {"prompt": BACK.format(obj=P[name]['obj']), "negative_prompt": NEG, "seed": seed, "output_format": "png",
            "init_image": B.png_b64(Image.open(f'{OUT}/{init}.png').convert('RGB')),
            "style_image": B.png_b64(Image.open(f'{OUT}/{style}.png').convert('RGB')),
            "change_strength": float(change), "style_strength": 1.0, "composition_fidelity": float(fid)}
    key = B.cache_key('style_transfer', body); img = B.invoke('style_transfer', body, paid=True, purpose='ar_npc')
    tag = f"{name}_t{int(float(change)*100)}_{seed}"; img.save(f'{OUT}/{tag}.png')
    json.dump({k: v for k, v in body.items() if 'image' not in k} | {"init": init, "style": style, "key": key,
              "model": "style_transfer"}, open(f'{OUT}/{tag}.json', 'w'), indent=1)
    print('ok', tag, key, img.size, flush=True)
if __name__ == '__main__':
    for job in sys.argv[1:]:
        p = job.split(':')
        try: run(p[0], int(p[1]), p[2], p[3], *p[4:])
        except SystemExit as e: print('REFUSED', job, e, flush=True)
        except Exception as e: print('FAIL', job, repr(e)[:300], flush=True)
