"""LM3: airship front / back views matching LM2 b_7 (scratch). job = view:method:seed  (method ultra | sg | sketch)"""
import sys, json
sys.path.insert(0, '/Users/wlmmoor/personal/ff-game/assets-src')
from gen import bedrock as B
from PIL import Image, ImageDraw
OUT = '/tmp/lm-pilot/r3/out'
REF = '/tmp/lm-pilot/r2/out/airship_ultra_b_7_raw.png'
SHIP = ("an original steampunk airship: a fat cream canvas balloon envelope with brown panel seams and small brass rivets, "
        "a brass rod at its front tip, a brass ring hub at its rear end, a grey-brown triangular tail sail on top near the rear; "
        "under the envelope, joined by brass struts and thin ropes, a brown wooden boat hull with brass trim along its rail, "
        "a small wooden cabin with a round brass porthole, short brass funnels, and a curled brass pipe rising at the prow")
VIEW = {"back": "seen from directly behind (stern view), flying away from the viewer: we see the round rear end of the envelope "
                "with its brass ring hub and the tail sail, and the flat wooden stern of the hull below it",
        "front": "seen from directly in front (bow view), flying toward the viewer: we see the round front of the envelope with "
                 "its brass tip rod, and the pointed bow of the hull with the curled brass prow pipe below it"}
TPL = ("Single game sprite on a pure white background: pixel art of {ship}, {view}. One isolated vehicle only, nothing "
       "around it, empty white space on every side. 16-bit SNES JRPG field vehicle sprite, three-quarter top-down view from "
       "slightly above, symmetrical, light from the top left, dark outline, flying, no ground, no shadow, no people")
NEG = ("side view, profile, multiple airships, environment, landscape, sky, clouds, ground, shadow, text, letters, logo, "
       "watermark, people, characters, blurry, photo, photorealistic, 3d render")

def sketch(view):
    """A rough line sketch of the front or back silhouette from b_7's proportions (envelope circle over a narrower hull)."""
    W, H = 832, 1040; im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
    cx = W // 2; ew = 470; et, eb = 150, 150 + 470                       # envelope: a circle seen end-on
    d.ellipse([cx - ew // 2, et, cx + ew // 2, eb], outline='black', width=8)
    for k in (0.35, 0.7):                                                   # panel seams as concentric rings
        r = int(ew / 2 * k); d.ellipse([cx - r, (et + eb) // 2 - r, cx + r, (et + eb) // 2 + r], outline='black', width=4)
    d.ellipse([cx - 40, (et + eb) // 2 - 40, cx + 40, (et + eb) // 2 + 40], outline='black', width=8)   # hub / tip
    d.polygon([(cx - 10, et + 5), (cx + 10, et + 5), (cx + 4, et - 90), (cx - 4, et - 90)], outline='black', width=6)   # tail sail edge-on
    ht, hb = eb + 70, eb + 330                                              # hull
    if view == 'back':
        d.polygon([(cx - 190, ht), (cx + 190, ht), (cx + 150, hb), (cx - 150, hb)], outline='black', width=8)   # flat transom
        for y in range(ht + 50, hb, 50): d.line([(cx - 180, y), (cx + 180, y)], fill='black', width=3)
    else:
        d.polygon([(cx - 190, ht), (cx + 190, ht), (cx + 60, hb - 40), (cx, hb), (cx - 60, hb - 40)], outline='black', width=8)  # pointed bow
        d.line([(cx, ht), (cx, hb)], fill='black', width=4)
        d.arc([cx - 50, ht - 130, cx + 50, ht - 30], 180, 0, fill='black', width=10); d.line([(cx, ht - 80), (cx, ht)], fill='black', width=10)  # curled pipe
    for sx in (-150, 150):                                                  # struts and ropes
        d.line([(cx + sx, eb - 40), (cx + sx * 0.9, ht)], fill='black', width=6)
        d.line([(cx + sx * 1.2, eb - 120), (cx + sx * 0.6, ht)], fill='black', width=2)
    d.rectangle([cx - 80, ht - 60, cx + 80, ht], outline='black', width=6)   # cabin
    return im

VIEW2 = {"back": "pixel art of the stern of an original steampunk airship, seen from directly behind and slightly above: a huge "
                 "round cream canvas balloon envelope seen end-on as a big circle, brown seams radiating from a brass ring hub "
                 "near its centre, small brass rivets; hanging below it on brass struts and thin ropes, a small dark-brown "
                 "wooden boat hull seen from behind with a flat square stern, brass trim along the rail and a small wooden "
                 "cabin roof; a small grey-brown fin on top of the balloon",
         "front": "pixel art of the bow of an original steampunk airship, seen from directly in front and slightly above: a "
                  "huge round cream canvas balloon envelope seen end-on as a big circle, brown seams radiating from a brass "
                  "nose cap with a short brass rod at its centre, small brass rivets; hanging below it on brass struts and thin "
                  "ropes, a small dark-brown wooden boat hull seen from the front with a pointed bow, brass trim along the rail "
                  "and a curled brass pipe rising at the prow; a small grey-brown fin on top of the balloon"}
TPL2 = ("Single game sprite on a pure white background: {view}. One isolated vehicle only, nothing around it, empty white "
        "space on every side. 16-bit SNES JRPG field vehicle sprite, symmetrical, light from the top left, dark outline, "
        "flying, no ground, no shadow, no people, no sails")

def sketch2(view, planks=True):
    import math
    W, H = 832, 1040; im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
    cx, cy, r = W // 2, 400, 250; hx, hy = cx, cy + 40                       # hub a little low: seen from slightly above
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline='black', width=8)
    for k in range(12):                                                       # longitudinal seams seen end-on: spokes
        a = 2 * math.pi * k / 12; ex, ey = cx + r * math.cos(a), cy + r * math.sin(a)
        mx, my = (hx + ex) / 2 + 18 * math.sin(a), (hy + ey) / 2 - 18 * math.cos(a)
        d.line([(hx, hy), (mx, my), (ex, ey)], fill='black', width=3)
    d.ellipse([hx - 45, hy - 45, hx + 45, hy + 45], outline='black', width=8)
    if view == 'front': d.line([(hx, hy), (hx, hy + 70)], fill='black', width=8)
    d.polygon([(cx - 8, cy - r + 5), (cx + 8, cy - r + 5), (cx + 3, cy - r - 70), (cx - 3, cy - r - 70)], outline='black', width=5)
    ht, hb = cy + r + 60, cy + r + 290
    if view == 'back':
        d.polygon([(cx - 170, ht), (cx + 170, ht), (cx + 130, hb), (cx - 130, hb)], outline='black', width=8)
        for y in (range(ht + 40, hb, 40) if planks else [ht + 22]): d.line([(cx - 165 + (y - ht) * 0.17, y), (cx + 165 - (y - ht) * 0.17, y)], fill='black', width=3)
    else:
        d.polygon([(cx - 170, ht), (cx + 170, ht), (cx + 50, hb - 30), (cx, hb), (cx - 50, hb - 30)], outline='black', width=8)
        for y in (range(ht + 40, hb - 30, 40) if planks else [ht + 22]): d.line([(cx - 160 + (y - ht) * 0.5, y), (cx + 160 - (y - ht) * 0.5, y)], fill='black', width=3)
        d.arc([cx - 45, ht - 120, cx + 45, ht - 30], 180, 0, fill='black', width=10); d.line([(cx + 45, ht - 75), (cx + 45, ht)], fill='black', width=10)
    d.rectangle([cx - 90, ht - 55, cx + 90, ht], outline='black', width=6)
    for sx in (-140, 140):
        d.line([(cx + sx, cy + r - 60), (cx + sx * 0.95, ht)], fill='black', width=6)
        d.line([(cx + sx * 1.35, cy + r - 150), (cx + sx * 0.7, ht)], fill='black', width=2)
    return im

def run(view, method, seed):
    pos = TPL.format(ship=SHIP, view=VIEW[view])
    if method.endswith('2'): pos = TPL2.format(view=VIEW2[view])
    if method == 'sketch4':
        pos = TPL2.format(view=VIEW2[view]) + (", the hull is solid dark brown wood with brass trim, no white, no stripes; "
              "the balloon is warm cream with brown seams and a soft brown shade on its lower half, like a canvas zeppelin")
    if method == 'sketch5':
        pos = TPL2.format(view=VIEW2[view]) + (", the hull is solid dark brown wood with brass trim, no white, no stripes, "
              "no cloth; the balloon is plain warm cream canvas with thin brown seams, all one cream colour")
    if method == 'sketch3':
        pos = TPL2.format(view=VIEW2[view]) + (", the hull is built of dark brown wooden planks like a rowing boat with "
              "brass rivets, not white, the balloon is warm cream with brown seams")
    if method in ('ultra', 'ultra2'):
        model, body = 'ultra', {"prompt": pos, "negative_prompt": NEG, "aspect_ratio": "4:5", "seed": seed, "output_format": "png"}
    elif method in ('sg', 'sg2'):
        ref = Image.open(REF).convert('RGB')
        model, body = 'style_guide', {"image": B.png_b64(ref), "prompt": pos, "negative_prompt": NEG, "aspect_ratio": "4:5",
                                      "fidelity": 0.8 if method == "sg" else 0.55, "seed": seed, "output_format": "png"}
    elif method in ('sketch', 'sketch2', 'sketch3', 'sketch4', 'sketch5'):
        sk = sketch(view) if method == 'sketch' else sketch2(view, planks=method not in ('sketch4', 'sketch5'))
        method_img = method; sk.save(f"{OUT}/{method}_{view}.png")
        model, body = 'control_sketch', {"image": B.png_b64(sk), "prompt": pos, "negative_prompt": NEG,
                                         "control_strength": {"sketch": 0.6, "sketch2": 0.7, "sketch5": 0.85}.get(method, 0.75), "seed": seed, "output_format": "png"}
    key = B.cache_key(model, body)
    img = B.invoke(model, body, paid=True, purpose='airship_view_gen')
    tag = f"airship_{view}_{method}_{seed}"
    img.save(f"{OUT}/{tag}_raw.png")
    json.dump({"view": view, "method": method, "model": model, "seed": seed, "prompt": pos, "negative_prompt": NEG,
               "key": key, "fidelity": body.get("fidelity"), "control_strength": body.get("control_strength")},
              open(f"{OUT}/{tag}_raw.json", 'w'), indent=1)
    print("ok", tag, key, img.size, flush=True)

if __name__ == '__main__':
    for job in sys.argv[1:]:
        if job.startswith('nobg:'):
            nobg(job[5:]); continue
        v, m, s = job.split(':')
        try: run(v, m, int(s))
        except SystemExit as e: print("REFUSED", job, e, flush=True)
        except Exception as e: print("FAIL", job, repr(e)[:300], flush=True)


def nobg(tag):
    raw = Image.open(f"{OUT}/{tag}_raw.png").convert('RGB')
    img = B.invoke('remove_bg', {"image": B.png_b64(raw), "output_format": "png"}, paid=True, purpose='airship_view_nobg')
    img.save(f"{OUT}/{tag}_nobg.png"); print("ok nobg", tag, flush=True)
