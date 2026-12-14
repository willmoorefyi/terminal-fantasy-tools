"""LM pilot: Bedrock renders for overworld landmarks (scratch, outside the repo)."""
import sys, json, argparse
sys.path.insert(0, '/Users/wlmmoor/personal/ff-game/assets-src')
from gen import bedrock as B
from PIL import Image
OUT = '/tmp/lm-pilot/out'
REF = '/Users/wlmmoor/personal/ff-game/assets-src/gen/approved/overworld/landmarks.png'
ASPECT = {'volcano': '3:2', 'windmill': '2:3', 'cave_mouth': '1:1', 'buried_hull': '3:2'}
OBJ = json.load(open('/tmp/lm-pilot/prompts.json'))
STYLE = ("isolated game asset, 16-bit SNES JRPG world map icon, detailed pixel art, three-quarter top-down view, "
         "light from the top left, clean dark outline, limited color palette, single object centered with empty space "
         "around it, on a plain flat solid white background")
STYLE2 = ("Single game sprite on a pure white background: {obj}. One small isolated object only, like a sticker cut out, "
          "nothing around it, empty white space on every side. 16-bit SNES JRPG overworld map icon, pixel art, "
          "three-quarter top-down view, light from the top left, dark outline")
NEG = ("environment, surrounding terrain, other mountains, landscape, scenery, " "text, letters, label, watermark, signature, multiple objects, landscape, scenery, horizon, sky, background "
       "details, ground plane, frame, border, people, blurry, photo, photorealistic, 3d render")

def ref_image():
    im = Image.open(REF).convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
    return bg.convert('RGB').resize((768, 768), Image.NEAREST)

def run(name, model, seed, variant='a', fidelity=0.5):
    pos = STYLE2.format(obj=OBJ[name][variant])
    if model in ('ultra', 'core'):
        body = {"prompt": pos, "negative_prompt": NEG, "aspect_ratio": ASPECT[name], "seed": seed, "output_format": "png"}
    elif model == 'style_guide':
        body = {"image": B.png_b64(ref_image()), "prompt": pos, "negative_prompt": NEG, "aspect_ratio": ASPECT[name],
                "fidelity": fidelity, "seed": seed, "output_format": "png"}
    key = B.cache_key(model, body)
    img = B.invoke(model, body, paid=True, purpose='lm_gen')
    tag = f"{name}_{model}_{variant}_{seed}" + (f"_f{int(fidelity*100)}" if model == 'style_guide' else '')
    img.save(f"{OUT}/{tag}_raw.png")
    json.dump({"name": name, "model": model, "seed": seed, "variant": variant, "prompt": pos, "negative_prompt": NEG,
               "key": key, "fidelity": fidelity if model == 'style_guide' else None},
              open(f"{OUT}/{tag}_raw.json", 'w'), indent=1)
    print("ok", tag, key, img.size, flush=True)

def nobg(tag):
    raw = Image.open(f"{OUT}/{tag}_raw.png").convert('RGB')
    body = {"image": B.png_b64(raw), "output_format": "png"}
    img = B.invoke('remove_bg', body, paid=True, purpose='lm_nobg')
    img.save(f"{OUT}/{tag}_nobg.png"); print("ok nobg", tag, flush=True)

if __name__ == '__main__':
    for job in sys.argv[1:]:
        p = job.split(':')
        try:
            if p[0] == 'nobg': nobg(p[1])
            else: run(p[0], p[1], int(p[2]), p[3] if len(p) > 3 else 'a', float(p[4]) if len(p) > 4 else 0.5)
        except SystemExit as e: print("REFUSED", job, e, flush=True)
        except Exception as e: print("FAIL", job, repr(e)[:300], flush=True)
