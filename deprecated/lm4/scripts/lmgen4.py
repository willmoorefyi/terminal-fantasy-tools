"""LM4: Bedrock renders (scratch, outside the repo). job = name:model:seed[:variant]  |  nobg:tag"""
import sys, json
sys.path.insert(0, '/Users/wlmmoor/personal/ff-game/assets-src')
from gen import bedrock as B
from PIL import Image
OUT = '/tmp/lm4/out'
P = json.load(open('/tmp/lm4/prompts4.json'))
TPL = ("Single game sprite on a pure white background: {obj}. One small isolated object only, like a sticker cut out, "
       "nothing around it, empty white space on every side. 16-bit SNES JRPG overworld map icon, pixel art, "
       "three-quarter top-down view, light from the top left, dark outline{extra}")
BTPL = ("Single game sprite on a pure white background: {obj}. One isolated boat only, like a sticker cut out, nothing "
        "around it, empty white space on every side, no water drawn, only a thin dark waterline along the bottom of the "
        "hull. 16-bit SNES JRPG town map sprite, detailed pixel art, three-quarter top-down view from a high angle, "
        "the hull seen from the side and above, light from the top left, dark outline, no people, no flags with symbols")
NEG = ("environment, surrounding terrain, other mountains, landscape, scenery, text, letters, label, watermark, "
       "signature, multiple objects, horizon, sky, background details, ground plane, frame, border, people, blurry, "
       "photo, photorealistic, 3d render")
BNEG = ", sea, ocean, waves, water surface, ripples, reflection, island, sand, pier, dock, skull, jolly roger"

def run(name, model, seed, variant='a'):
    spec = P[name][variant]
    if spec.get('boat'):
        pos, neg = BTPL.format(obj=spec['obj']), NEG + BNEG + spec.get('neg', '')
    else:
        extra = "" if spec.get('base') else ", no ground, no grass, no path, no base"
        pos, neg = TPL.format(obj=spec['obj'], extra=extra), NEG + spec.get('neg', '')
    purpose = spec.get('purpose', 'lm4_gen')
    body = {"prompt": pos, "negative_prompt": neg, "aspect_ratio": spec['aspect'], "seed": seed, "output_format": "png"}
    key = B.cache_key(model, body)
    img = B.invoke(model, body, paid=True, purpose=purpose)
    tag = f"{name}_{model}_{variant}_{seed}"
    img.save(f"{OUT}/{tag}_raw.png")
    json.dump({"name": name, "model": model, "seed": seed, "variant": variant, "prompt": pos, "negative_prompt": neg,
               "aspect": spec['aspect'], "key": key, "purpose": purpose}, open(f"{OUT}/{tag}_raw.json", 'w'), indent=1)
    print("ok", tag, key, img.size, flush=True)

def nobg(tag, purpose='lm4_nobg'):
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
            if p[0] == 'nobg': nobg(p[1], p[2] if len(p) > 2 else 'lm4_nobg')
            else: run(p[0], p[1], int(p[2]), p[3] if len(p) > 3 else 'a')
        except SystemExit as e: print("REFUSED", job, e, flush=True)
        except Exception as e: print("FAIL", job, repr(e)[:300], flush=True)
