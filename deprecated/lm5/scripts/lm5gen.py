"""LM5: Bedrock renders (scratch, outside the repo). job = name:model:seed[:variant]  |  nobg:tag"""
import sys, json
sys.path.insert(0, '/Users/wlmmoor/personal/ff-game/assets-src')
from gen import bedrock as B
from PIL import Image
OUT = '/tmp/lm5/out'
P = json.load(open('/tmp/lm5/prompts5.json'))
TPL = ("Single game sprite on a pure white background: {obj}. One small isolated object only, like a sticker cut out, "
       "nothing around it, empty white space on every side. 16-bit SNES JRPG overworld map icon, pixel art, "
       "three-quarter top-down view, light from the top left, dark outline{extra}")
CTPL = ("Single game character sprite on a pure white background: {obj}. One character only, full body from head to "
        "toe, {view}, standing still, nothing around it, empty white space on every side. 16-bit SNES JRPG field map "
        "NPC sprite, chibi proportions with a large head, pixel art, clean dark outline, flat cel shading, light from "
        "the top left")
TTPL = ("Character turnaround sheet on a pure white background: {obj}. The same character drawn three times in one "
        "row, evenly spaced and the same size: front view facing the viewer, back view facing away from the viewer, "
        "side view in profile facing left. Full body from head to toe, nothing else, empty white space around them. "
        "16-bit SNES JRPG field map NPC sprite sheet, chibi proportions with a large head, pixel art, clean dark "
        "outline, flat cel shading, light from the top left")
NEG = ("environment, surrounding terrain, other mountains, landscape, scenery, text, letters, label, watermark, "
       "signature, multiple objects, horizon, sky, background details, ground plane, frame, border, people, blurry, "
       "photo, photorealistic, 3d render")
CNEG = ("background, scenery, landscape, ground, floor, cast shadow, water, text, letters, label, watermark, "
        "signature, frame, border, blurry, photo, photorealistic, 3d render, extra limbs, cropped, cut off")

def run(name, model, seed, variant='a'):
    spec = P[name][variant]
    if spec.get('structure'):
        pos = ("Pixel art RPG field sprite sheet on a pure white background, nine frames in three rows of the same "
               "character: " + spec['obj'] + ". Top row facing the viewer, middle row seen from behind, bottom row side "
               "view facing right. 16-bit SNES JRPG town NPC, chibi proportions with a large head, clean dark outline, "
               "flat cel shading, light from the top left")
        if spec.get('row') == 'back':
            pos = ("Pixel art RPG field sprite strip on a pure white background, three walking frames in one row of the "
                   "same character seen from behind, back view facing away from the viewer, only the back of her head "
                   "and long hair visible, face not visible: " + spec['obj'] + ". 16-bit SNES JRPG town NPC, chibi "
                   "proportions with a large head, clean dark outline, flat cel shading, light from the top left")
        body = {"image": B.png_b64(Image.open(spec['guide']).convert('RGB')), "prompt": pos, "negative_prompt": CNEG,
                "control_strength": spec['strength'], "seed": seed, "output_format": "png", "style_preset": "pixel-art"}
        key = B.cache_key(model, body); img = B.invoke(model, body, paid=True, purpose='lm5_gen')
        tag = f"{name}_{model}_{variant}_{seed}"; img.save(f"{OUT}/{tag}_raw.png")
        json.dump({"name": name, "model": model, "seed": seed, "variant": variant, "prompt": pos, "guide": spec['guide'],
                   "strength": spec['strength'], "key": key, "purpose": "lm5_gen"}, open(f"{OUT}/{tag}_raw.json", 'w'), indent=1)
        print("ok", tag, key, img.size, flush=True); return
    if spec.get('turn'):
        pos, neg = TTPL.format(obj=spec['obj']), CNEG + spec.get('neg', '')
    elif spec.get('char'):
        pos, neg = CTPL.format(obj=spec['obj'], view=spec['view']), CNEG + ", other characters" + spec.get('neg', '')
    else:
        extra = "" if spec.get('base') else ", no ground, no grass, no path, no base"
        pos, neg = TPL.format(obj=spec['obj'], extra=extra), NEG + spec.get('neg', '')
    purpose = spec.get('purpose', 'lm5_gen')
    body = {"prompt": pos, "negative_prompt": neg, "aspect_ratio": spec['aspect'], "seed": seed, "output_format": "png"}
    key = B.cache_key(model, body)
    img = B.invoke(model, body, paid=True, purpose=purpose)
    tag = f"{name}_{model}_{variant}_{seed}"
    img.save(f"{OUT}/{tag}_raw.png")
    json.dump({"name": name, "model": model, "seed": seed, "variant": variant, "prompt": pos, "negative_prompt": neg,
               "aspect": spec['aspect'], "key": key, "purpose": purpose}, open(f"{OUT}/{tag}_raw.json", 'w'), indent=1)
    print("ok", tag, key, img.size, flush=True)

def nobg(tag, purpose='lm5_nobg'):
    raw = Image.open(f"{OUT}/{tag}_raw.png").convert('RGB')
    body = {"image": B.png_b64(raw), "output_format": "png"}
    img = B.invoke('remove_bg', body, paid=True, purpose=purpose)
    img.save(f"{OUT}/{tag}_nobg.png")
    json.dump({"tag": tag, "key": B.cache_key('remove_bg', body), "purpose": purpose}, open(f"{OUT}/{tag}_nobg.json", 'w'))
    print("ok nobg", tag, flush=True)

if __name__ == '__main__':
    for job in sys.argv[1:]:
        p = job.split(':')
        try:
            if p[0] == 'nobg': nobg(p[1], p[2] if len(p) > 2 else 'lm5_nobg')
            else: run(p[0], p[1], int(p[2]), p[3] if len(p) > 3 else 'a')
        except SystemExit as e: print("REFUSED", job, e, flush=True)
        except Exception as e: print("FAIL", job, repr(e)[:300], flush=True)
