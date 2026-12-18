import subprocess
HEAD = ("Draw the same black wizard you drew above, at the same size and in the same style (purple pointed hat with the silver band, black shadowed face with two yellow eyes, deep-purple robe with silver trim, BARE tan hands, dark purple boots). "
        "The attached image is another FINISHED sheet of the blue black mage: {what}. Redraw it as the black wizard, in exactly the same way as before.\n\n"
        "1. Keep every figure exactly where it is in the attached image, at the same size, with the same body pose, leg positions, lean and feet on the same ground positions.\n"
        "2. Keep the {weapon} in exactly the same hand, at the same angle and in the same place as in the attached image, figure by figure. \"Left-side\" means the hand nearer the LEFT edge of the image; \"right-side\" means the hand nearer the RIGHT edge.\n"
        "3. Change only his looks: the blue coat becomes his purple robe with silver trim, the brown gloves become bare tan hands, the brown boots become dark purple boots, the hat becomes his purple hat with the silver band.{wnote}\n"
        "4. Figure by figure:\n{figs}\n"
        "5. Every figure has exactly two arms, each from its own shoulder, and exactly two legs and two boots. No figure is a copy of another unless I say so.\n"
        "6. Crisp pixel art in the same pixel size, on a flat pure magenta (#FF00FF) background, with no text, labels, boxes, lines, shadows or effects.")
STAFF = " The staff becomes his staff from image 2 above (dark-red shaft, tan bands, diamond head with a red gem)."
SHEETS = {
 "s2": ("eight figures in three rows (3, 3, 2): his walk, chant, item and evade poses", "staff", STAFF, [
   "Row 1, figure 1: walking left, staff held diagonally across his body in both hands, head end at the upper left.",
   "Row 1, figure 2: the next walking step: the other leg forward, staff held the same way across his body.",
   "Row 1, figure 3 (OFFHAND): the left-side hand pushed out open toward the enemy; the staff upright in the right-side hand, head at the top.",
   "Row 2, figure 1 (CHANT B): leaning in, the left-side hand spread open toward the enemy; the staff upright in the right-side hand, its foot on the ground.",
   "Row 2, figure 2 (ITEM): the left-side hand holds up a small round potion bottle; the staff low in the right-side hand, slanting up to the right.",
   "Row 2, figure 3 (EVADE): dodging back, one foot lifted; the staff in the left-side hand, slanting with its head up to the left.",
   "Row 3, figure 1 (RUN A): running, staff held across his body in both hands, head end at the left.",
   "Row 3, figure 2 (RUN B): the next running stride with the other leg forward, staff across his body, head end at the RIGHT."]),
 "s3": ("three figures: a staff swing", "staff", STAFF, [
   "Figure 1 (WIND-UP): weight back, the staff raised high in both hands above the right shoulder, head end at the top right.",
   "Figure 2 (STRIKE): lunging left in a wide stance, the staff swung down in both hands, head end low at the left near the ground.",
   "Figure 3 (FOLLOW): low crouch, the staff carried through level across his body in both hands, head end at the right."]),
 "walk": ("a walk cycle", "staff", STAFF, ["Keep every figure's legs exactly as in the attached image: in each figure the same leg is forward as in the attached image, so the feet still alternate step by step. Copy the staff in each figure exactly."]),
 "run": ("a run cycle", "staff", STAFF, ["Keep every figure's legs exactly as in the attached image: in each figure the same leg is forward and the same foot is lifted, so the strides still alternate. Copy the staff and the free arm in each figure exactly."]),
 "knife": ("three figures: a dagger thrust", "dagger", " The dagger stays a short steel dagger with a brass crossguard and a brown grip.", [
   "Figure 1 (DRAW): the dagger held low in the LEFT-side hand beside his body, blade pointing DOWN; the right-side hand an empty fist at the chest.",
   "Figure 2 (LUNGE): lunging left, the LEFT-side arm straight out, the dagger level, point leading to the left; the right-side hand an empty fist at the chest.",
   "Figure 3 (RECOVER): stepping back upright, the LEFT-side arm out at chest height, the dagger level with its point to the left; the right-side hand an empty fist at the chest. This figure stands taller than figure 2 and its feet are closer together."]),
 "slash": ("three figures: a katana cut", "katana", " The katana stays a long slightly curved steel blade with a dark wrapped grip, held in both hands as in the attached image.", [
   "Figure 1 (WIND-UP): copy the attached image's first figure exactly: the katana raised back over the shoulder in both hands.",
   "Figure 2 (STRIKE): copy the attached image's second figure exactly: lunging left, the blade swept down and forward.",
   "Figure 3 (FOLLOW): copy the attached image's third figure exactly: the blade carried through low across the front."]),
 "punch": ("three figures: an unarmed punch", "fists", "", [
   "Figure 1 (CHAMBER): the LEFT-side fist pulled back to the hip, the right-side fist guarding the chest.",
   "Figure 2 (JAB): lunging left, the LEFT-side arm straight out, bare fist leading; the right-side fist at the chest.",
   "Figure 3 (GUARD): stepping back upright, BOTH fists raised in guard at chest height. This figure is not a copy of figure 1."]),
}
for k, (what, weapon, wnote, figs) in SHEETS.items():
    t = HEAD.format(what=what, weapon=weapon, wnote=wnote, figs="\n".join("   - " + f for f in figs))
    open(f"bw_{k}.txt", "w").write(t)
ROD = ("Now make a copy of the image you just drew with one change only. In every figure, replace the {w} with a perfectly straight, flat pure green (#00FF00) rod of exactly the same length, position and angle, about 3 pixels thick, with no outline, shading or highlight. "
       "Make the last few pixels of its {end} end pure cyan (#00FFFF). The rod stays in exactly the same hand as the {w} in each figure; the fingers stay drawn over the rod, so it passes through the fist. Do not move the rod to the other hand and do not draw it across the waist. "
       "Change nothing else: the same figures, poses, colours and magenta background, pixel for pixel.")
for k, w, end in [("staff", "staff", "head (the staff's top)"), ("knife", "dagger", "point"), ("slash", "katana", "point")]:
    open(f"bw_rod_{k}.txt", "w").write(ROD.format(w=w, end=end))
print("ok")
