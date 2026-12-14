"""PA: airship back / front views on Bedrock (purpose ar_airship). job = <view>:<method>:<seed>[:<knob>]
views: back30 front30 back30y20 front30y20 (the proxy renders in /tmp/pa/in/)
methods: st (style_transfer init=proxy, style=b_7 raw), cs (control_structure on the proxy),
         i2i (sd35 image-to-image on the proxy), sk (control_sketch on the proxy's edges)
"""
import sys, json, os
sys.path.insert(0, '/Users/wlmmoor/personal/ff-game/assets-src')
from gen import bedrock as B
from PIL import Image

IN, OUT = '/tmp/pa/in', '/tmp/pa/out'
REF = '/Users/wlmmoor/personal/ff-game/assets-src/gen/cache/69e3567ec103ea54407cc0e7.png'   # LM2 b_7's raw render
SHIP = ("an original steampunk airship: a long cream canvas zeppelin envelope with brown panel seams and small brass "
        "rivets, a brass ring cap on its nose, a tapered tail with a grey-brown sail on a brass spar on top; hanging "
        "under it on brass struts, a brown wooden boat hull with a brass rail, a wooden deck with a small wooden cabin "
        "and two short brass funnels, and a curled brass pipe rising at the stern")
VIEW = {
    "back": "seen from behind and above, flying away from the viewer: the long envelope recedes into the picture, its "
            "tapered tail and the stern of the hull nearest to us, the deck visible from above",
    "front": "seen from in front and above, flying toward the viewer: the brass nose cap of the envelope nearest to "
             "us, the long envelope stretching back into the picture, the pointed bow of the hull below it, the deck "
             "visible from above",
}
TPL = ("Single game sprite on a pure white background: pixel art of {ship}, {view}. One isolated vehicle only, nothing "
       "around it, empty white space on every side. 16-bit SNES JRPG field vehicle sprite, detailed pixel art, high "
       "three-quarter view from above, light from the top left, dark outline, flying, no ground, no shadow, no people")
NEG = ("side view, profile, round hot air balloon, balloon basket, multiple airships, environment, landscape, sky, "
       "clouds, ground, shadow, text, letters, logo, watermark, people, characters, blurry, photo, photorealistic, "
       "3d render, smooth gradient")


def body(view, method, seed, knob):
    v = 'back' if view.startswith('back') else 'front'
    prompt = TPL.format(ship=SHIP, view=VIEW[v])
    base = {"prompt": prompt, "negative_prompt": NEG, "seed": seed, "output_format": "png"}
    img = B.png_b64(Image.open(f'{IN}/{view}.png').convert('RGB'))
    if method == 'st':
        cs = float(knob or 0.55)
        return 'style_transfer', {**base, "init_image": img, "style_image": B.png_b64(Image.open(REF).convert('RGB')),
                                  "change_strength": cs, "style_strength": 1.0, "composition_fidelity": 0.9}
    if method == 'cs':
        return 'control_structure', {**base, "image": img, "control_strength": float(knob or 0.75)}
    if method == 'i2i':
        return 'sd35', {**base, "mode": "image-to-image", "image": img, "strength": float(knob or 0.55)}
    if method == 'sk':
        sk = B.png_b64(Image.open(f'{IN}/{view}_sketch.png').convert('RGB'))
        return 'control_sketch', {**base, "image": sk, "control_strength": float(knob or 0.8)}
    raise SystemExit(method)


def run(job, dry=False):
    parts = job.split(':'); view, method, seed = parts[0], parts[1], int(parts[2]); knob = parts[3] if len(parts) > 3 else None
    model, b = body(view, method, seed, knob)
    key = B.cache_key(model, b)
    tag = f"{view}_{method}{knob or ''}_{seed}"
    if dry:
        print('dry', tag, model, key, 'cached' if B.is_cached(key) else 'NEW'); return
    img = B.invoke(model, b, paid=True, purpose='ar_airship')
    os.makedirs(OUT, exist_ok=True)
    img.save(f'{OUT}/{tag}.png')
    json.dump({"job": job, "model": model, "key": key, "seed": seed, "knob": knob, "prompt": b["prompt"],
               "negative_prompt": NEG}, open(f'{OUT}/{tag}.json', 'w'), indent=1)
    print('ok', tag, key, img.size, flush=True)


if __name__ == '__main__':
    dry = '--dry' in sys.argv
    for j in [a for a in sys.argv[1:] if a != '--dry']:
        try:
            run(j, dry)
        except SystemExit as e:
            print('REFUSED/ERR', j, e, flush=True)
        except Exception as e:  # noqa: BLE001 - report and keep going (the ledger records the failure)
            print('FAIL', j, repr(e)[:300], flush=True)
