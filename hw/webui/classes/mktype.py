"""mktype.py <class> <sheet> <type> <image> [--base WEAPON]: fix.js = a new chat with the adopted drawing pasted and the
rod prompt of one weapon type (D-HW42: body once, grips many). Types: sword (the base copy), knife, fencing, heavy, pole,
nunchaku. --base names the weapon the drawing holds (default "sword"; "katana", "staff")."""
import subprocess, sys, os
a = sys.argv[1:]; base = "sword"
if "--base" in a: i = a.index("--base"); base = a[i + 1]; del a[i:i + 2]
cls, sheet, typ, img = a
B = f"the {base}"
SAME = f"The rod runs along the same line and at the same angle as {B} did"
T = {
 "sword": f"that stands for a SWORD. {SAME}, from the same butt end to the same tip, at exactly the same length.",
 "knife": f"that stands for a KNIFE (a short dagger). {SAME}, starting at the same butt end just behind the fist, but it is SHORT: its tip is only about one third of the way along where {B} reached, so the part beyond the fist is about as long as the forearm.",
 "fencing": f"that stands for a RAPIER (a long thin thrusting sword). {SAME}, from the same butt end just behind the fist, and it is slightly LONGER: its tip is about one tenth further out than {B}'s point was.",
 "heavy": f"that stands for a HEAVY weapon (a great sword, war axe or war hammer with a long grip). {SAME}, through the same fist, but it is LONGER: about one and a third times {B}'s length. Its butt end sticks out behind the fist about twice as far as {B}'s did, and its tip is about one quarter further out than {B}'s point was.",
 "pole": f"that stands for a STAFF (a long pole). {SAME}, through the same fist, but it is LONG and is held near its middle: it is about as long as the standing figure is tall, with about one third of its length sticking out behind the fist and about two thirds beyond the fist on the side where {B}'s point was. The cyan TIP is at the far end on that side.",
 "nunchaku": f"that stands for the held stick of a NUNCHAKU. {SAME}, starting at the same butt end just behind the fist, but it is SHORT: its tip is only about one quarter of the way along where {B} reached, so the part beyond the fist is about as long as the hand is wide twice over.",
}
if base == "staff":   # a staff is held mid-shaft: the shorter types start at the fist
    T["sword"] = f"that stands for a SWORD. The rod runs along the same line and at the same angle as the staff did, through the same fist: its butt end is just behind the fist (about one hand's width), and its tip is on the side where the staff's head was, about as far beyond the fist as the figure's arm is long."
    T["knife"] = f"that stands for a KNIFE (a short dagger). The rod runs along the same line and at the same angle as the staff did, through the same fist: its butt end is just behind the fist, and it is SHORT: the part beyond the fist, on the side where the staff's head was, is about as long as the forearm."
    T["heavy"] = f"that stands for a HEAVY weapon (a war hammer or great sword with a long grip). The rod runs along the same line and at the same angle as the staff did, through the same fist: its butt end sticks out behind the fist about two hands' widths, and its tip is on the side where the staff's head was, about one and a third arm's lengths beyond the fist."
    T["pole"] = "that stands for the STAFF. The rod runs along the same line, from the same butt end to the same head end, at exactly the same length."
txt = f"""Make a copy of the attached image with ONE change only. This copy is a placeholder for my game: a weapon will be drawn over it later by code, so the rod must sit exactly where that weapon would be held.

In every figure that holds {B}, remove the whole {base} (every part of it) and draw in its place a perfectly straight, flat pure green (#00FF00) rod {T[typ]} The rod is about 3 pixels thick, one flat colour, with no outline, shading or highlight. Make ONLY the last 3 pixels at its TIP end pure cyan (#00FFFF); the rest of the rod is green. No part of the old {base} may remain anywhere, including any part that showed behind the head, body or clothes: where the removed {base} was, fill in what was behind it (the body, the clothes, or flat magenta).

A {base} lying on the ground (not held) is replaced the same way, by a plain rod of the same new length lying along the same line, with NO hand or fist drawn on it.

The rod stays in exactly the same hand or hands as {B} in each figure, and that hand does not move. The fingers stay drawn OVER the rod, so the rod passes through the fist and shows on both sides of it. Do not move it to the other hand, do not bend it. Every rod in the image is the same length.

Change nothing else, pixel for pixel: the same figures in the same places and at the same size, the same poses, the same colours, the same flat pure magenta (#FF00FF) background, no text or lines. Output the image at the same size as the attached image."""
o = os.path.expanduser(f"~/personal/terminal-fantasy-wip/packs/chatgpt-{cls}/PROMPT_{sheet}_rod_{typ}.md"); open(o, "w").write(txt)
subprocess.run([sys.executable, os.path.dirname(os.path.abspath(__file__)) + "/mkfix.py", "--new", txt, img], check=True)
