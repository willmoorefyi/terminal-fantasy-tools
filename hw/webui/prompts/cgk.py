import base64, json, os
K=os.path.expanduser('~/personal/terminal-fantasy-wip/packs/gemini-knight')
OUT=os.path.expanduser('~/personal/terminal-fantasy-wip/packs/chatgpt-knight')
PM='/Users/wlmmoor/personal/terminal-fantasy/.playwright-mcp'
LOOK = """THE CHARACTER, WHICH MUST NOT CHANGE

Draw my KNIGHT exactly as in image 1, in every figure. Check each item:

- Helm: a round silver steel helm with a barred visor slit across the brow, open below so his face shows, and a tall curling WHITE plume (#D6D6DE, #DEDED6, shade #C6BDBD) rising from the top and sweeping back behind his head.
- Face: young adult, pale skin (#F7C69C), blue eyes, blond hair (#E7B56B, #CEA54A) showing under the helm's brim at the forehead and cheeks. No beard.
- Neck: a blue scarf (#2163B5, #1863AD, shade #183963).
- Armour: full silver plate (light #D6DEDE / #CED6D6, mid #A5ADB5 / #9CA5AD / #94A5A5, dark #6B7B8C / #5A6B73, darkest #424A52) with thin GOLD edging (#CE9C52, #CEA54A) on the pauldrons and plate rims: big round pauldrons on BOTH shoulders, a breastplate, round knee guards. The armour is silver, never gold-coloured, never blue.
- Arms: dark steel-grey mail sleeves (#525A6B, #424A52) between the plates; brown leather gloves (#946331, #8C5A31, shade #633921) on both hands.
- Waist: a brown leather belt (#634229) over a blue tabard (#2163B5 / #186BBD, shade #183963 / #102963) hanging in front to mid-thigh, with gold trim at its edges.
- Cape: a long BLUE cape (#2163B5, #426B94, dark #103163) hanging from his shoulders behind his back to about knee height. It never covers a hand, the weapon or the shield.
- Legs: dark grey (#424A52, #213142) under silver knee guards.
- Feet: brown leather boots up to the shin (#946331, #5A3929, dark #5A3921).
- Shield: his round steel shield (image 3): grey, a lighter rim, a raised round boss in the middle, highlight top-left.
- Outline: a 1-pixel near-black outline (#06040A) round every shape, as in image 1.
- Use only these colours (and the weapon's own colours from image 2). No new colours, gradients, glows or soft shading.

THE STYLE, WHICH MUST NOT CHANGE

- Crisp hand-placed pixel art at the SAME pixel size as images 1 and 5: every art pixel is a clean square block of one colour, no anti-aliasing, no blur, no painterly shading, no JPEG-like noise.
- Light from the upper left: highlights upper-left, shade lower-right.
- He faces LEFT (toward the left edge), body turned a little toward the viewer, as in image 5.
- The same proportions as image 1: about 5 heads tall to the helm top (the plume above that), big head, sturdy body. Every figure the same size as the figures in image 5.

"LEFT-side" always means the hand, arm, leg or foot nearer the LEFT edge of the image; "RIGHT-side" the one nearer the RIGHT edge."""
TAIL = """ANATOMY CHECK (do this for every figure before you finish)

- Exactly two arms, each coming out of its own shoulder under its own pauldron; exactly two legs and two boots, both boots visible.
- Each weapon and the shield are in the hand or on the arm this prompt names for that figure; nothing has changed hands.
- Helm and plume, face, blue scarf, silver plate with gold edging, blue tabard, blue cape, brown gloves and boots all match image 1.
- Every figure is a different drawing; none is a copy of another.

BACKGROUND AND OUTPUT

A flat pure magenta (#FF00FF) background filling the whole image, the same width-to-height shape as image 4. No text, labels, numbers, box lines, grid lines, ground line, shadows, motion lines, dust or effects: only the figures on plain magenta."""
def head(what, weapon_desc, wfile):
    return f"""I am making sprites for a 16-bit pixel-art RPG. Draw ONE image: {what}. Five images are attached; read every rule below before drawing.

ATTACHED IMAGES

1. `1_hero.png`, THE CHARACTER. My knight in five poses. This is the only authority for how he looks. Ignore what he holds in it.
2. `{wfile}`, THE WEAPON. {weapon_desc}
3. `3_shield.png`, THE SHIELD. His round steel shield.
4. `4_pose_guide.png`, THE POSES. A finished sheet of a DIFFERENT character (a red warrior with spiky brown hair). Copy from it ONLY the layout, where each figure stands, the body positions, the arms, the legs, the feet, the lean and where the weapon and shield are held. Copy NOTHING of his look: no brown hair, no red sleeves, no red tunic, no red scarf.
5. `5_knight_walk.jpeg`, MY KNIGHT IN THIS VIEW. The same knight already drawn walking. Use it to see how he looks from this angle: helm and plume, plate, cape, shield, legs and boots, and his size.

"""
SHEETS = {
 'slash': dict(w='2_sword.png', what='a three-figure SWORD SLASH of my KNIGHT, left to right, in one row',
   wd='A straight steel longsword: silver blade with a darker edge line, a gold crossguard, a brown grip and a gold pommel. Draw exactly this sword.',
   body="""THE THREE FIGURES (copy each figure of image 4)

The sword is in his LEFT-side hand in all three figures and the shield on his RIGHT-side forearm in all three. The sword never changes hands.

- Figure 1 (left), WIND-UP: legs wide in a firm stance, the LEFT-side foot forward and the RIGHT-side foot back, knees slightly bent. His LEFT-side arm is raised high and back beside his head, the fist above his helm, the sword pointing up and back over his shoulder at about 45 degrees, its tip up near the top of the image. The shield is held in front of his chest on the RIGHT-side arm.
- Figure 2 (middle), STRIKE: a deep lunge, the LEFT-side knee bent forward over its boot, the RIGHT-side leg stretched back. His body leans forward. His LEFT-side arm is swung down and forward across in front of him, the sword reaching out low to the LEFT, its tip pointing down-left toward the ground ahead of him. The shield stays tucked at his RIGHT side.
- Figure 3 (right), FOLLOW-THROUGH: a low crouched stance, both knees bent, feet apart. His LEFT-side arm has swung through and is now down and back by his RIGHT-side hip, the sword pointing back and down to the RIGHT behind him, its tip low near the right edge of the figure. The shield is raised in front of his chest on the RIGHT-side arm."""),
 'heavy': dict(w='2_axe.png', what='a three-figure two-handed AXE SMASH of my KNIGHT, left to right, in one row',
   wd='A heavy battle axe: a broad grey steel head with a pale edge, a long brown wooden haft. Draw exactly this axe.',
   body="""THE THREE FIGURES (copy each figure of image 4)

In all three figures he holds the axe in BOTH hands, the LEFT-side hand lower on the haft near its end and the RIGHT-side hand higher toward the head. The shield is slung on his BACK, its rim showing behind his RIGHT-side shoulder, not on his arm.

- Figure 1 (left), RAISE: a wide stance, the LEFT-side leg forward, the RIGHT-side leg back. Both arms are lifted high above his RIGHT-side shoulder, the axe raised up and back, its head up at the top of the image behind and above his helm.
- Figure 2 (middle), SMASH: a deep lunge, the LEFT-side knee bent forward, the RIGHT-side leg stretched far back. His body leans forward and down, both arms swung down in front of him, the axe head striking the ground ahead of him to the LEFT, the haft angled from his fists down to the head.
- Figure 3 (right), IMPACT: he has dropped onto one knee: the RIGHT-side knee on the ground, the LEFT-side foot planted ahead with that knee bent up. Both fists are low in front of his waist, the axe haft slanting down-left to the head resting on the ground ahead of him."""),
 'thrust': dict(w='2_rapier.png', what='a three-figure RAPIER THRUST of my KNIGHT, left to right, in one row',
   wd='A slim rapier: a long thin silver blade, a gold cup guard and a brown grip. Draw exactly this rapier.',
   body="""THE THREE FIGURES (copy each figure of image 4)

The rapier is in his LEFT-side hand in all three figures, pointing straight out to the LEFT, level with the ground. The shield is on his RIGHT-side forearm, held in front of his chest, in all three.

- Figure 1 (left), GUARD: a fencing stance, knees bent, the LEFT-side foot forward and the RIGHT-side foot back. The LEFT-side fist is drawn back at his waist, the rapier level and pointing left, its blade reaching out in front of him at waist height.
- Figure 2 (middle), LUNGE: a full lunge, the LEFT-side knee deeply bent forward over its boot, the RIGHT-side leg stretched straight back. His LEFT-side arm is fully extended straight out to the LEFT at chest height, the rapier level and reaching far out, its guard at his outstretched fist.
- Figure 3 (right), RECOVER: back up into the fencing stance, knees bent, feet apart, the LEFT-side arm bent and the fist in front of his chest, the rapier level and pointing left at chest height."""),
 'punch': dict(w='2_sword.png', what='a three-figure UNARMED PUNCH of my KNIGHT, left to right, in one row',
   wd='His sword, for reference only: in this sheet he holds NO weapon. Do not draw the sword anywhere.',
   body="""THE THREE FIGURES (copy each figure of image 4)

No weapon in any figure. Both hands are gloved fists. The shield is on his RIGHT-side forearm, held up in front of his chest, in all three.

- Figure 1 (left), GUARD: a boxer's stance, the LEFT-side foot forward and the RIGHT-side foot back, knees slightly bent. The LEFT-side fist is raised in front of his chest at shoulder height, elbow bent.
- Figure 2 (middle), PUNCH: a forward lunge, the LEFT-side knee bent forward, the RIGHT-side leg stretched back. His LEFT-side arm is thrown fully straight out to the LEFT at shoulder height, the fist at the end of it.
- Figure 3 (right), RECOIL: back in the boxer's stance, the LEFT-side fist pulled back up in front of his chest, as in figure 1 but with his weight shifted back."""),
}
ROD = {'sword':'sword','axe':'axe','rapier':'rapier'}
def rodtxt(weapon, hands):
    return f"""Now make a copy of the image you just drew with ONE change only. This copy is a placeholder for my game: the weapon will be drawn over it later by code, so the rod must sit exactly where the weapon was.

In every figure, replace the whole {weapon} (blade or head, guard, grip and pommel or haft) with a perfectly straight, flat pure green (#00FF00) rod running along the same line, from the same butt end to the same tip, at exactly the same length, position and angle. The rod is about 3 pixels thick, one flat colour, with no outline, shading or highlight. Make the last 3 pixels at its TIP end (the {"blade's point" if weapon!='axe' else "head end"}) pure cyan (#00FFFF).

The rod stays in exactly the same {hands} as the {weapon} in each figure. His gloved fingers stay drawn OVER the rod, so the rod passes through the fist and shows on both sides of it. Do not move it to the other hand, do not shorten it, do not bend it.

Change nothing else, pixel for pixel: the same figures in the same places, the same poses, the same colours, the shield exactly as it is, the same flat pure magenta (#FF00FF) background, no text or lines."""
def b64(p): return base64.b64encode(open(p,'rb').read()).decode()
def paste_js(name, files):
    items=[{'name':n,'type':'image/png' if n.endswith('png') else 'image/jpeg','b64':b64(p)} for n,p in files]
    js="""async (page) => { const p = page.context().pages().find(x=>x.url().includes('chatgpt'));
const items = %s;
const r = await p.evaluate(async (items) => { const dt = new DataTransfer();
 for (const it of items) { const bin = atob(it.b64); const u = new Uint8Array(bin.length); for (let i=0;i<bin.length;i++) u[i]=bin.charCodeAt(i); dt.items.add(new File([u], it.name, {type: it.type})); }
 const tb = document.querySelector('#prompt-textarea, [contenteditable=true]'); tb.focus();
 tb.dispatchEvent(new ClipboardEvent('paste', {clipboardData: dt, bubbles: true, cancelable: true})); return 'pasted '+dt.files.length; }, items);
await p.waitForTimeout(8000); await p.screenshot({path:'.playwright-mcp/cgk.png'}); return r; }""" % json.dumps(items)
    open(f'{PM}/cgk_paste_{name}.js','w').write(js)
def type_js(name, text):
    js="""async (page) => { const p = page.context().pages().find(x=>x.url().includes('chatgpt')); await p.evaluate((t)=>{ const e=document.querySelector('[contenteditable=true]'); e.focus(); document.execCommand('insertText', false, t); }, %s); await p.waitForTimeout(1200); await p.waitForTimeout(1500); await p.locator('button[data-testid="send-button"], button[aria-label*="Send"]').first().click(); await p.waitForTimeout(3000); await p.screenshot({path:'.playwright-mcp/cgk.png'}); return 'sent'; }""" % json.dumps(text)
    open(f'{PM}/cgk_type_{name}.js','w').write(js)
for s,d in SHEETS.items():
    t = head(d['what'], d['wd'], d['w']) + LOOK + "\n\nTHE LAYOUT\n\nThree figures in one row, left to right, exactly where the three figures stand in image 4, the same size, their feet on the same ground line.\n\n" + d['body'] + "\n\n" + TAIL + "\n"
    open(f'{OUT}/PROMPT_{s}.md','w').write(t); type_js(s,t)
    paste_js(s,[('1_hero.png',f'{K}/1_hero.png'),(d['w'],f'{K}/{d["w"]}'),('3_shield.png',f'{K}/3_shield.png'),('4_pose_guide.png',f'{K}/guides/g_{s}.png'),('5_knight_walk.jpeg',f'{K}/out/walk.jpeg')])
for w,h in [('sword','hand'),('axe','two hands'),('rapier','hand')]:
    t=rodtxt(w,h); open(f'{OUT}/PROMPT_rod_{w}.md','w').write(t); type_js('rod_'+w,t)
# run rod: from the attached Gemini run
t="The attached image is a finished four-frame run cycle of my knight (2 x 2 grid). "+rodtxt('sword','hand').replace('Now make a copy of the image you just drew','Make a copy of this attached image')
open(f'{OUT}/PROMPT_run_rod.md','w').write(t); type_js('run_rod',t); paste_js('run_rod',[('knight_run.jpeg',f'{K}/out/run.jpeg')])
print('ok', len(open(f'{OUT}/PROMPT_slash.md').read().split()),'words')
