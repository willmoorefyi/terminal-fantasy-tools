import os
D='/Users/wlmmoor/personal/terminal-fantasy/.playwright-mcp/'
LOOK=("full silver plate armour with gold edging; a round steel helm with a tall white plume, the face showing under the brim (blond hair, blue eyes); "
"a blue scarf at the neck; a long blue cape hanging behind him; a blue tabard at the waist; brown leather gloves; brown boots")
RULES=lambda n:f"""
1. Keep every figure exactly where it is in the attached sheet, at the same size, with the same body pose, the same leg positions, the same lean and the same feet on the same ground positions.
2. Keep every weapon and the shield in exactly the same hand, at the same angle and in the same place, figure by figure. "Left-side" means the hand or arm nearer the LEFT edge of the image; "right-side" means the one nearer the RIGHT edge. Do not move anything to the other hand.
3. Change only his looks: the warrior's spiky brown hair becomes the knight's plumed steel helm; the red sleeves, red tunic and red scarf become the knight's silver plate, blue scarf and blue tabard; add the knight's long blue cape behind him (it must never cover a hand, the weapon or the shield); keep the brown gloves and brown boots.
4. Every figure has exactly two arms, each from its own shoulder, and exactly two legs and two boots. No figure is a copy of another: there are {n} different figures.
5. Crisp pixel art in the same pixel size as the attached sheet, on a flat pure magenta (#FF00FF) background, with no text, labels, boxes, lines, shadows or effects."""
FIRST=f"""I am making battle sprites for a pixel-art RPG. I attached four images.

Image 1 is my hero, the KNIGHT. This is how he must look in every figure: {LOOK}. Ignore what he holds in image 1.
Image 2 is his sword: a long straight steel blade, a gold crossguard, a dark wrapped grip and a gold pommel.
Image 3 is his round steel shield (look at the shield only).
Image 4 is a FINISHED sheet of a different character, a warrior with spiky brown hair and red clothes, drawn in nine poses in a 3 x 3 grid. This is the layout, the poses and the sword and shield positions I want.

Redraw image 4 as the knight of image 1, with the sword of image 2 and the shield of image 3, the sword the same length as the warrior's. Rules:"""
S1_FIG="""
6. Figure by figure, in reading order (row 1 left to right, then row 2, then row 3). The sword is in the LEFT-side hand and the shield on the RIGHT-side arm in every figure but DEFEND:
   - Row 1, figure 1 (READY): battle stance, the sword held forward and up to the upper left in the left-side hand; the shield on the right-side arm before his chest.
   - Row 1, figure 2 (CAST): the right-side arm with the shield raised high above his head; the sword low in the left-side hand, its point down to the lower left.
   - Row 1, figure 3 (HURT): recoiling back to the right, head thrown back, one foot lifted; the sword slanting down to the lower left in the left-side hand; the shield arm out to the right.
   - Row 2, figure 1 (DOWN): lying flat on his front, limp; the shield lies on his back; the sword lies on the ground in front of him and no hand holds it.
   - Row 2, figure 2 (VICTORY): standing tall, the sword thrust straight up overhead in the left-side hand; the shield at his right side.
   - Row 2, figure 3 (KNEEL): down on one knee, head low; the sword planted point down in the ground at the left, his left-side hand on the hilt; the shield before his knee.
   - Row 3, figure 1 (READY GAUGE): stepping forward, the sword raised up to the upper left above his head in the left-side hand; the shield before his body.
   - Row 3, figure 2 (VICTORY B): relaxed, the sword resting back on his shoulder, held in the left-side hand at the shoulder, blade to the upper right; the shield at his right side.
   - Row 3, figure 3 (DEFEND): crouched behind the shield, which he holds up before his face on the LEFT-side arm; the sword low at the right in the right-side hand, point to the lower left. (This one figure swaps hands, exactly as in image 4.)"""
def nxt(what,n,figs,extra=""):
    return f"""Draw the same KNIGHT you drew above, at the same size and in the same style ({LOOK}), with the same sword and the same round steel shield{extra}. The attached image is another FINISHED sheet of the red warrior: {what}. Redraw it as the knight, in exactly the same way as before. Rules:"""+RULES(n)+"\n6. Figure by figure:\n"+figs
P={}
P['s1']=FIRST+RULES(9)+S1_FIG
P['s2']=nxt("four poses in a 2 x 2 grid",4,"""   - Top-left (OFFHAND): lunging left, the shield thrust forward to the far left on the LEFT-side arm; the sword raised high behind his head in the right-side hand, blade up to the upper right. Nothing crosses in front of his legs.
   - Top-right (CHANT B): standing, the sword held upright in the LEFT-side hand, point up; the shield on the right-side arm at his right side. No hand is drawn on the shield's face.
   - Bottom-left (ITEM): standing, a small red potion bottle held up in the right-side hand with the shield on that forearm; the sword point down at the left in the left-side hand.
   - Bottom-right (EVADE): dodging back to the right, one foot lifted; the sword held out to the left in the left-side hand; the shield raised at the right.""")
P['walk']=nxt("a walk cycle of four figures in a 2 x 2 grid",4,"""   - In all four he walks toward the LEFT, the sword held low in the LEFT-side hand slanting down to the lower left, the shield on the RIGHT-side arm.
   - Copy the legs and boots of every figure from the attached sheet exactly, so the steps alternate: the boot in front in one figure is the boot behind in the next.""")
P['run']=nxt("a run cycle of four figures in a 2 x 2 grid",4,"""   - In all four he runs toward the LEFT, leaning forward, the sword held low in the LEFT-side hand, slanting down to the lower left; the shield on the RIGHT-side arm.
   - Top-left (STRIDE A) and bottom-left (STRIDE B): one foot planted, the other kicked up behind him; STRIDE B has the OTHER leg in front, exactly as in the sheet.
   - Top-right (FLIGHT A) and bottom-right (FLIGHT B): both feet off the ground; FLIGHT B has the OTHER boot higher, exactly as in the sheet.
   - Copy every boot from the attached sheet exactly, so the strides alternate.""")
P['slash']=nxt("a three-figure sword slash, left to right",3,"""   - Copy each figure's arms, sword angle and legs exactly: the sword is in the LEFT-side hand in all three, the shield on the RIGHT-side arm.""")
P['heavy']=nxt("a three-figure two-handed axe chop, left to right",3,"""   - Draw the axe of the newly attached axe image in place of the warrior's axe, held in both hands at the same angle in each figure; the shield is slung on his back as in the sheet.""", extra="; and I also attach his battle axe")
P['thrust']=nxt("a three-figure rapier thrust, left to right",3,"""   - Draw the rapier of the newly attached rapier image in place of the warrior's, in the LEFT-side hand at the same angle in each figure; the shield on the RIGHT-side arm.""", extra="; and I also attach his rapier")
P['punch']=nxt("a three-figure unarmed punch, left to right",3,"""   - No sword in any figure. Copy each figure's fists and legs exactly; the shield stays on the RIGHT-side arm.""")
ROD="Now make a copy of the image you just drew with one change only. In every figure, replace the {w} with a perfectly straight, flat pure green (#00FF00) rod of exactly the same length, position and angle, about 3 pixels thick, with no outline, shading or highlight. Make the last few pixels of its point end pure cyan (#00FFFF). The rod stays in exactly the same hand{h} as the {w} in each figure; the fingers stay drawn over the rod, so it passes through the fist. Do not move the rod to the other hand. Keep the shield exactly as it is. Change nothing else: the same figures, poses, colours and magenta background, pixel for pixel."
P['rod_sword']=ROD.format(w="sword",h="")
P['rod_axe']=ROD.format(w="axe (blade end cyan)",h="s")
P['rod_rapier']=ROD.format(w="rapier",h="")
for k,v in P.items():
    open(D+f'kn2_{k}.txt','w').write(v)
    os.system(f"cd {D} && python3 mk_type.py type_kn2_{k}.js kn2_{k}.txt")
