"""CD-N renders (scratch; AR-N's argen.py method). jobs: name:seed:strength:mode (mode: s | back | side).
Every paid call goes through gen/bedrock.invoke(..., paid=True, purpose='ar_dragon') from the main checkout."""
import sys, json
sys.path.insert(0, '/Users/wlmmoor/personal/ff-game/assets-src')
from gen import bedrock as B
from PIL import Image
GREY = True  # from round 2: greyscale guides (the shape, not the green)
G = '/tmp/cd/npc/guides/'; OUT = '/tmp/cd/npc/out'
CNEG = ("background, scenery, landscape, ground, floor, cast shadow, water, text, letters, label, watermark, "
        "signature, frame, border, blurry, photo, photorealistic, 3d render, extra limbs, cropped, cut off, human face")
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
P = {
 'bahamut': dict(guide='dragon_guard', obj=(
   "Bahamut, the ancient king of the dragon-kin, a lizardfolk dragon, not human: a gold-white scaled reptile head "
   "with a long dragon snout instead of a human face, a crown of six swept-back golden horns, glowing amber eyes, "
   "two folded golden dragon wings on his back, a long crimson mantle with gold trim over gold scale armour, a long "
   "gold-white scaled tail reaching the ground"),
   back=("Bahamut the dragon king seen from behind: the back of a gold-white scaled reptile head with a crown of "
         "swept-back golden horns, two folded golden dragon wings over a long crimson mantle with gold trim, a long "
         "gold-white scaled tail hanging to the ground; crimson and gold only")),
 'dragon_sage': dict(guide='dragon_elder', obj=(
   "an original very old dragon-kin sage, a lizardfolk dragon, not human: a pale snow-white scaled wrinkled reptile head, white scales all over the body "
   "with a long dragon snout instead of a human face, long drooping white whisker barbels, two long curling grey "
   "horns, half-closed pale blue eyes, a hunched back, a plain long grey-blue robe with a dark blue sash, leaning on a "
   "tall crooked staff topped with a small pale blue flame, a white tail to the ground"),
   back=("a very old dragon-kin sage seen from behind: the back of a pale white-scaled head with two long curling "
         "grey horns, a hunched back in a long grey-blue robe with a jade sash, a white scaled tail to the ground, a "
         "tall crooked staff; grey-blue and white only")),
 'dragon_matron': dict(guide='dragon_elder', obj=(
   "an original motherly dragon-kin woman, a lizardfolk dragon, not human: an amber-orange scaled reptile head with "
   "a rounded dragon snout instead of a human face, two short curved cream horns, kind amber eyes, a long brown "
   "dress with a cream apron, a woven basket of eggs on one arm, a thick amber tail to the ground"),
   back=("a dragon-kin woman seen from behind: the back of an amber-orange scaled head with two short curved cream "
         "horns, a long brown dress with the cream apron strings tied at the back, a thick amber scaled tail to the "
         "ground, a woven basket on one arm; amber, brown and cream only")),
 'dragon_hatchling': dict(guide='dragon_youth', obj=(
   "an original baby dragon hatchling, a tiny round lizardfolk dragon child, not human: a big round coral-pink scaled "
   "head with a short snout instead of a human face, huge round golden eyes, two tiny nub horns, two small stubby "
   "wings on its back, a round cream belly, a short stubby pink tail, a bit of white eggshell still on its head, "
   "bare clawed feet"),
   back=("a baby dragon hatchling seen from behind: the back of a big round coral-pink scaled head with two tiny nub "
         "horns, two small stubby pink wings on its back, a round pink body, a short stubby pink tail; coral pink "
         "only")),
}
NOGREEN = {'bahamut', 'dragon_sage', 'dragon_matron'}   # round 3: the model's dragons default to green
def run(name, seed, st, mode):
    s = P[name]; g = G + s['guide'] + ('_grey' if GREY else '') + {'s': '', 'back': '_up', 'side': '_side'}[mode] + '.png'
    pos = {'back': BACK, 'side': SIDE}.get(mode, POS).format(obj=s['back'] if mode == 'back' else s['obj'])
    body = {"image": B.png_b64(Image.open(g).convert('RGB')), "prompt": pos, "negative_prompt": CNEG + (", green, green scales, green skin, green robe" if name in NOGREEN and seed >= 3 else ""),
            "control_strength": st, "seed": seed, "output_format": "png", "style_preset": "pixel-art"}
    key = B.cache_key('structure', body); img = B.invoke('structure', body, paid=True, purpose='ar_dragon')
    tag = f"{name}_{dict(back='b', side='d').get(mode, 's')}{int(st*100)}_{seed}"; img.save(f"{OUT}/{tag}.png")
    json.dump({"name": name, "seed": seed, "strength": st, "guide": g, "prompt": pos, "key": key, "model": "structure",
               "purpose": "ar_dragon"}, open(f"{OUT}/{tag}.json", 'w'), indent=1)
    print("ok", tag, key, img.size, flush=True)

# round 4 (back / side strips): the colours of the picked fronts (bahamut s40_3: gold with blue under-armour;
# matron s40_3, its green dress shifted to brown in the cut; hatchling s50_1: coral pink, teal tunic, gold pads)
P['bahamut']['obj'] = ("Bahamut, the ancient king of the dragon-kin, a golden dragon, not human: a gold scaled reptile head "
   "with a long dragon snout, a crown of swept-back golden horns, gold plate armour on the shoulders and chest over a "
   "deep blue scaled body, a white scaled belly, a long gold tail reaching the ground")
P['bahamut']['back'] = ("Bahamut the golden dragon king seen from behind: the back of a gold scaled reptile head with a crown "
   "of swept-back golden horns and a ridge of gold spines down the neck, gold shoulder armour over a deep blue back, "
   "a long gold scaled tail hanging to the ground; gold and blue only")
P['dragon_matron']['obj'] = ("an original motherly dragon-kin woman, not human: an amber-orange scaled reptile head with a "
   "rounded dragon snout, two short curved cream horns, orange shoulder pads, a long brown dress with a long cream "
   "apron, a thick amber-orange tail to the ground")
P['dragon_matron']['back'] = ("a dragon-kin woman seen from behind: the back of an amber-orange scaled head with two short "
   "curved cream horns and orange spines, orange shoulder pads, a long brown dress with cream apron strings tied at "
   "the back, a thick amber-orange scaled tail to the ground; amber, brown and cream only")
P['dragon_sage']['back'] = ("a very old dragon-kin sage seen from behind: the back of a snow-white scaled head with two long "
   "curling grey horns and white spines, a hunched back in a long cream robe with a brown belt, a white scaled tail to "
   "the ground; white, cream and brown only")
P['dragon_hatchling']['back'] = ("a baby dragon hatchling seen from behind: the back of a big round coral-pink scaled head "
   "with two small curved horns, gold shoulder pads, a teal tunic, a round coral-pink body, a short coral-pink tail; "
   "coral pink, teal and gold only")
NOGREEN = {'bahamut', 'dragon_sage', 'dragon_matron', 'dragon_hatchling'}

if __name__ == '__main__':
    for job in sys.argv[1:]:
        n, seed, st, mode = job.split(':')
        try: run(n, int(seed), float(st), mode)
        except SystemExit as e: print("REFUSED", job, e, flush=True); raise
        except Exception as e: print("FAIL", job, repr(e)[:300], flush=True)
