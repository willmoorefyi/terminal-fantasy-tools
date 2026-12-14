"""LM2: Bedrock renders (scratch, outside the repo). job = name:model:seed[:variant]  |  nobg:tag[:purpose]"""
import sys, json
sys.path.insert(0, '/Users/wlmmoor/personal/ff-game/assets-src')
from gen import bedrock as B
from PIL import Image
OUT = '/tmp/lm-pilot/r2/out'
REF = '/Users/wlmmoor/personal/ff-game/assets-src/gen/approved/overworld/landmarks.png'
P = json.load(open('/tmp/lm-pilot/r2/prompts2.json'))
BG = {"white": "on a pure white background", "magenta": "on a plain flat solid magenta (#FF00FF) background"}
TPL = ("Single game sprite {bg}: {obj}. One small isolated object only, like a sticker cut out, nothing around it, "
       "empty {bgw} space on every side. 16-bit SNES JRPG overworld map icon, pixel art, three-quarter top-down view, "
       "light from the top left, dark outline{extra}")
VTPL = ("Single game sprite on a pure white background: {obj}. One isolated vehicle only, like a sticker cut out, "
        "nothing around it, empty white space on every side. 16-bit SNES JRPG field vehicle sprite, detailed pixel art, "
        "three-quarter side view facing right, light from the top left, dark outline{extra}")
NEG = ("environment, surrounding terrain, other mountains, landscape, scenery, text, letters, label, watermark, "
       "signature, multiple objects, horizon, sky, background details, ground plane, frame, border, people, blurry, "
       "photo, photorealistic, 3d render")

def ref_town():
    im = Image.open(REF).convert('RGBA').crop((0, 48, 96, 96))
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
    return bg.convert('RGB').resize((768, 384), Image.NEAREST)

def run(name, model, seed, variant='a'):
    spec = P[name][variant]
    bg = spec.get('bg', 'white')
    extra = "" if spec.get('base') else ", no ground, no grass, no path, no base"
    pos = TPL.format(bg=BG[bg], obj=spec['obj'], bgw='white' if bg == 'white' else 'magenta', extra=extra)
    if 'full' in spec: pos = VTPL.format(obj=spec['obj'], extra=spec['full'])
    purpose = spec.get('purpose', 'lm_gen')
    body = {"prompt": pos, "negative_prompt": NEG + spec.get('neg', ''), "aspect_ratio": spec['aspect'], "seed": seed,
            "output_format": "png"}
    if model == 'style_guide':
        body = {"image": B.png_b64(ref_town()), **body, "fidelity": spec.get('fidelity', 0.6)}
    key = B.cache_key(model, body)
    img = B.invoke(model, body, paid=True, purpose=purpose)
    tag = f"{name}_{model}_{variant}_{seed}"
    img.save(f"{OUT}/{tag}_raw.png")
    json.dump({"name": name, "model": model, "seed": seed, "variant": variant, "prompt": pos,
               "negative_prompt": body["negative_prompt"], "aspect": spec['aspect'], "key": key, "purpose": purpose,
               "fidelity": body.get("fidelity")}, open(f"{OUT}/{tag}_raw.json", 'w'), indent=1)
    print("ok", tag, key, img.size, flush=True)

def nobg(tag, purpose='lm_nobg'):
    src = f"{OUT}/{tag}_raw.png"
    raw = Image.open(src).convert('RGB')
    img = B.invoke('remove_bg', {"image": B.png_b64(raw), "output_format": "png"}, paid=True, purpose=purpose)
    img.save(f"{OUT}/{tag}_nobg.png"); print("ok nobg", tag, flush=True)

if __name__ == '__main__':
    for job in sys.argv[1:]:
        p = job.split(':')
        try:
            if p[0] == 'nobg': nobg(p[1], p[2] if len(p) > 2 else 'lm_nobg')
            else: run(p[0], p[1], int(p[2]), p[3] if len(p) > 3 else 'a')
        except SystemExit as e: print("REFUSED", job, e, flush=True)
        except Exception as e: print("FAIL", job, repr(e)[:300], flush=True)
