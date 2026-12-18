import sys
CLS = sys.argv[1]
LOOK = {
 "warrior": "a young swordsman with spiky brown hair and no helmet; a polished steel breastplate and pauldrons over a red tunic; red cloth at the waist with a brown belt; brown leather gloves; dark grey trousers; tall brown boots; a round steel shield",
 "knight": "a young knight in full silver plate armour; a round steel helm with a visor slit and a tall white plume; a blue scarf and a long blue cape; a blue tabard at the waist; brown leather gloves; brown boots; a round steel shield",
}[CLS]
NAME = CLS.upper()
SIDES = ("\"Left-side\" means the hand or arm nearer the LEFT edge of the image; \"right-side\" means the one nearer the RIGHT edge. "
         "He faces LEFT, toward the enemies.")
RULES = ("Every figure has exactly two arms, each from its own shoulder, two legs and two boots. Every figure is a different pose: never copy one figure into another box. "
         "Draw it as crisp pixel art on a flat pure magenta (#FF00FF) background, with no text, labels, box lines, ground lines, shadows or effects.")
S1 = f"""I am making battle sprites for a pixel-art RPG. I attached four images.

Image 1 is my hero, the {NAME}: {LOOK}. This is how he must look in every figure. Ignore what he holds in image 1.
Image 2 is his sword: a long straight steel blade, a gold crossguard and a dark wrapped grip with a gold pommel. Draw exactly this sword, about as long as his leg.
Image 3 is his round steel shield (look at the shield only).
Image 4 is a pose model: the same hero drawn in nine labelled boxes with the pose written under each box. It shows the body position and where the shield is.

Draw the {NAME} of image 1 in each box of image 4: copy the model's body position, lean and legs exactly, follow the note under the box, keep each figure the same size and in the same place as the model in its box, its feet on the box's ground line. {SIDES}

THE HAND RULE (most important): the SWORD is always in his LEFT-side hand. The SHIELD is always strapped to his RIGHT-side arm. They never swap, in any box.

1. READY: battle stance, knees bent; the sword in the left-side hand held forward at chest height, point up and toward the enemy; the shield on the right-side arm raised in front of his chest.
2. CAST: the right-side arm, with the shield on it, raised high above his head; the sword lowered in the left-side hand, point down near the ground.
3. HURT: recoiling backward to the right, head thrown back, one foot lifted; the sword gripped low in the left-side hand; the shield arm flung out behind him.
4. DOWN: lying flat on his front on the ground, limp, face down; the sword lies flat on the ground in front of him and NO hand holds it; the shield is still on his arm, lying on the ground.
5. VICTORY: standing tall; the sword thrust straight up overhead in the left-side hand, point to the sky; the shield arm lowered at his side.
6. KNEEL: down on one knee, head low, panting; the sword point planted in the ground in front of him, his left-side hand on the hilt, leaning on it; the shield resting against his knee.
7. READY GAUGE: a step forward, weight on the front foot; the sword raised in the left-side hand above the shoulder, ready to strike; the shield up in front.
8. VICTORY B: relaxed and upright; the sword resting on his shoulder in the left-side hand, blade pointing back behind him; the shield arm at his side.
9. DEFEND: crouched low behind the shield, held up in front of his face on the right-side arm; the sword low behind it in the left-side hand.

{RULES}"""
ROD = ("Now make a copy of the image you just drew with one change only. In every figure, replace the {w} with a perfectly straight, flat pure green (#00FF00) rod of exactly the same length, position and angle, about 3 pixels thick, with no outline, shading or highlight. "
       "Make the last few pixels of its {end} end pure cyan (#00FFFF). The rod stays in exactly the same hand as the {w} in each figure; the fingers stay drawn over the rod, so it passes through the fist. Do not move the rod to the other hand. "
       "The shield stays exactly as it is: do NOT turn the shield into a rod. Change nothing else: the same figures, poses, colours and magenta background, pixel for pixel.")
def same(what, boxes, extra):
    return (f"Draw the same {NAME} you drew above, at the same size and in the same style, with the same sword and the same round shield. The attached image is a new pose model: {what}. "
            f"Draw him in each box with the model's body position, lean and legs exactly, the note under each box, each figure the same size and in the same place as the model, feet on the box's ground line. {SIDES}\n\n"
            f"{extra}\n\n" + "\n".join(f"{i+1}. {b}" for i, b in enumerate(boxes)) + f"\n\n{RULES}")
HAND = "THE HAND RULE: the {w} is always in his LEFT-side hand; the shield is always on his RIGHT-side arm. They never swap."
S2 = same("four boxes in a 2 x 2 grid", [
  "OFFHAND (top-left): a shield bash: lunging left, the RIGHT-side arm thrust forward across his body so the shield faces the enemy at the far left; the sword pulled back low in the left-side hand.",
  "CHANT B (top-right): casting, leaning in; the RIGHT-side hand, with the shield on that arm, pushed out open toward the enemies; the sword held upright in the left-side hand, point up.",
  "ITEM (bottom-left): standing; holding up a small red potion bottle in the RIGHT-side hand (the shield still on that forearm); the sword low in the left-side hand, point down.",
  "EVADE (bottom-right): dodging back to the right, one foot lifted off the ground; the sword held out to the side in the left-side hand; the shield raised."], HAND.format(w="sword"))
WALK = same("a walk pose model: a grey mannequin in four labelled boxes in a 2 x 2 grid", [
  "CONTACT (top-left): his front leg a full stride forward, heel down; his back leg behind, heel up, toe on the ground. Both feet on the ground line, legs apart, so his head is lower than in boxes 2 and 4.",
  "PASSING (top-right): standing on his straight front leg, foot flat; the other knee bent forward, that foot lifted off the ground passing the ankle. His head is higher than in boxes 1 and 3.",
  "CONTACT (bottom-left): the OTHER leg a full stride forward from box 1, heel down; the first leg behind, heel up. Legs apart, head lower.",
  "PASSING (bottom-right): standing on the other straight leg; the first knee bent forward, that foot lifted. Head higher."],
  "Copy the mannequin's legs in each box exactly: the four boxes are four different moments of one walking step, so the feet alternate. The grey mannequin is only a pose diagram: draw the hero in his own colours. " + HAND.format(w="sword") +
  " While walking the sword is carried low beside him in the left-side hand, point down and forward, and the shield is held at his side on the right-side arm. His far leg and boot are a little darker, partly behind the body.")
RUN = same("a run pose model: a grey mannequin in four labelled boxes in a 2 x 2 grid", [
  "LANDING (top-left): leaning forward; his front foot lands flat on the ground line under him, knee bent; the back leg kicked up behind, foot off the ground.",
  "FLIGHT (top-right): both feet off the ground, with magenta under both boots; one knee driven high and forward, the other leg stretched back. His body is higher than in boxes 1 and 3.",
  "LANDING (bottom-left): the OTHER foot lands flat under him; the first leg kicked up behind.",
  "FLIGHT (bottom-right): both feet off the ground; the OTHER knee driven high from box 2."],
  "Copy the mannequin's legs in each box exactly, so the strides alternate. The grey mannequin is only a pose diagram: draw the hero in his own colours. " + HAND.format(w="sword") +
  " He runs with the sword in the left-side hand tilted forward, the shield held in front of his body on the right-side arm. Do not squash or stretch him: he keeps the same proportions in every box.")
SLASH = same("three boxes in a row: a one-handed sword slash", [
  "SLASH WIND: the wind-up: weight back on the rear foot, the sword raised back high over his shoulder in the left-side hand; the shield held forward.",
  "SLASH STRIKE: the cut at impact: lunging far left, the front knee bent, the blade swept down and forward to the left at waist height; the shield pulled in to his chest.",
  "SLASH FOLLOW: the follow-through: the blade carried on past, low across the front of his body and pointing down to the right; the shield still on the right-side arm."], HAND.format(w="sword"))
HEAVY = same("three boxes in a row: a heavy two-handed axe chop", [
  "HEAVY RAISE: the axe raised high overhead in BOTH hands, the head at the top behind him, weight back.",
  "HEAVY STRIKE: the axe brought down hard in front, lunging left, both hands on the handle, the head level with his knees at the far left.",
  "HEAVY FOLLOW: the follow-through: bent forward, the axe head low near the ground in front at the left."],
  "Instead of the sword he now holds the attached image 2 axe: a heavy steel axe head on a long wooden handle. He grips it in BOTH hands, the left-side hand nearer the head. The round shield stays strapped to his RIGHT-side forearm in every box.")
THRUST = same("three boxes in a row: a one-handed thrust", [
  "THRUST DRAW: drawing back: the rapier pulled back beside his ribs in the left-side hand, elbow bent, the point aimed left at the enemy; the shield forward.",
  "THRUST LUNGE: the stab at full reach: lunging far left, the left-side arm straight out, the rapier level with its point leading.",
  "THRUST RECOVER: stepping back upright, feet closer together than in box 2, the rapier pulled in at chest height, point still toward the enemy. This box is NOT a copy of box 1: he stands taller and the blade is level, not drawn back."],
  "Instead of the sword he now holds the attached image 2 rapier: a slim straight steel blade with a gold cup guard. " + HAND.format(w="rapier"))
PUNCH = same("three boxes in a row: an unarmed punch", [
  "PUNCH CHAMBER: the left-side fist pulled back to his hip; the shield arm guarding in front.",
  "PUNCH JAB: lunging left, the left-side arm straight out, bare fist leading; the shield arm held in.",
  "PUNCH RECOVER: stepping back upright, the left-side fist raised in guard at chest height beside the shield. This box is NOT a copy of box 1: the fist is up at the chest, not at the hip."],
  "He holds NO weapon now: his left-side hand is a bare gloved fist. The round shield stays on his RIGHT-side arm.")
for k, t in dict(s1=S1, s2=S2, walk=WALK, run=RUN, slash=SLASH, heavy=HEAVY, thrust=THRUST, punch=PUNCH).items():
    open(f"{CLS[0]}k_{k}.txt" if False else f"{CLS}_{k}.txt", "w").write(t)
for k, w, end in [("sword", "sword", "point"), ("axe", "axe", "head"), ("rapier", "rapier", "point")]:
    open(f"{CLS}_rod_{k}.txt", "w").write(ROD.format(w=w, end=end))
