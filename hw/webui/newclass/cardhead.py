"""The header comment of a card (card.py new writes it at the top of cards/<base>.yaml): what each field means."""

HEAD = """# The action plan of one pair (docs/REMIX_ATTACK_PLAN.md 3, 4, 5.1 over docs/HERO_NEW_CLASS_ART_PLAN.md 5), agreed with
# the user before its renders. Written by `card.py new`; lines starting with TODO are for a person. Check it with
# `card.py check <base>`.
#   families          the class's weapon families (a list, or the word any)
#   groups            the hold groups that get a rod (sword knife fencing heavy pole nunchaku longgun bow object float
#                     mount; fist has no rod); every group but base_group is a copy of each sheet's rod drawing
#   base_group        the group of every sheet's first rod drawing (the same for both classes of the pair); fist (with
#                     fist in `groups`): a class with NO rest rod (the jester pair): sheets A, W and D are drawn with
#                     nothing in the hand, one render each and no bare copy; each move's row keeps its own rod
#   regroup           {family: group}: a family held in another group than its default (axe: sword)
#   moves             ordered; one row of three keys MV_<ID>_K1..K3 each on sheet C (three rows), then sheet E (three
#                     rows), then sheet F (three rows: a class of seven to nine moves); sheet G (three rows) holds
#                     only the moves that say `sheet: G`; a move of four to six keys is
#                     two rows, a 3 x 2 block read left to right, top row then bottom row:
#     id              snake_case; the game's frames are mv_<id>_k1..k<n>
#     families        the families that play it (a family is in one move only), or any
#     path            lunge | dash | leap | place        place: held | dual | float | mount
#     groups          the hold groups the move serves; its row is drawn with base_group when that is one of them, else
#                     with the first listed, and copied for the others
#     guide_from      slash | heavy | thrust | punch | flail: the classic profile whose model poses seed the guide's
#                     three figures; null: a pose of the card's own (the guide shows only the place and the size)
#     k1, k2, k3      the wind-up, the contact and the follow-through, in words; they are the prompt's pose paragraphs
#     keys            (in place of k1, k2, k3) a list of 3 to 6 pose paragraphs, one per key in order: a move with
#                     more than three keys (two swings, one per hand). Each paragraph says which rod moves
#     guide_cells     (optional, with keys) per key, which of the three cells (1, 2, 3) of `guide_from` seeds its
#                     guide figure; default 1, 2, 3, 3, 3, 3
#     guide_keys      (optional) per key, null or a cell of the model (READY, VICTORY...) that stands in the guide in
#                     place of the profile's cell: for a key this card poses upright where the profile's frame
#                     crouches. The figure takes that cell's size in the guide and the layout (`card.py check` notes
#                     such a key; a crouched guide figure is drawn smaller than sheet A's standing figures)
#     hands           (optional) one | both: default both when every group of the move is heavy or longgun
#     off_group       (optional, place: dual) the group of the second rod; default the row's own group
#     no_rod          (optional) [k2] or [k3]...: the keys of this move on which the rod is gone (thrown, vanished)
#     sheet           (optional) E: the move goes on sheet E although sheet C has room: a move added to a class
#                     whose sheet C is accepted, so that sheet's guide and layout stay as rendered; the moves after
#                     it go on sheet E too. F: the move goes on sheet F although sheet E has room (a class whose
#                     sheet E is accepted too), and so do the moves after it. G: the move goes on sheet G (a class
#                     whose sheets E and F are both accepted, the necromancer's `lash`); only that move, the moves
#                     after it plan as if it were not there. Only E, F and G are read
#   fallback          the move for a family no move lists; fallback_group: the group whose grips that weapon then uses
#   second_rod        (optional, a class with a dual move) {shaft: '#RRGGBB', tip: '#RRGGBB', names: [orange, blue],
#                     group: <group>, keys: [KEY, ...]}: the other hand's rod; default orange #FF8000 with a blue
#                     #0000FF tip, the base group, on READY VICTORY READY_GAUGE VICTORY_B DEFEND EVADE and the walk.
#                     Override the colours (and their names, used in the prompts) when `card.py check` finds an
#                     outfit colour within 120 of one of them
#   group_names       (optional) {group: "what its rod stands for"} in this class's prompts (nunchaku: the handle of a WHIP)
#   rod_notes         (optional) lines added to the prompt's THE ROD section
#   rod_hand          LEFT or RIGHT (screen side): only where the pose guide cannot say (a pose of the card's own)
#   hand_rule         (optional) one sentence that names the rod's hand for every figure in the hero's own terms; it
#                     replaces the screen-side hand sentences read from the pose guide
#   personality       READY and walk: one line each; they go into the prompt's pose paragraphs
#   props_painted     props that stay painted, not the equipped weapon: [{prop: "...", keys: all | [KEY, ...]}];
#                     optional per prop: `model_shield: true` (it takes the place of the model's shield, on the same
#                     arm), `walk: "..."` (how its arm is held on the walk sheet, in place of the free arm's swing),
#                     `rod_rule: "..."` (how the rod and its fist stay in view beside it), `notes: [{keys: [KEY, ...],
#                     text: "..."}]` (a sentence about the prop that holds only on those keys: it joins the prop's
#                     line on a sheet or a fix that draws one of them), `away: "..."` (what THE CHARACTER says of the
#                     prop on a sheet that draws none of its keys: where it is put away; without it the prop's own
#                     line is given there too). A prop with `walk` or `model_shield` is spoken of as carried only on
#                     its own keys
#   signature_weapon  keep_on: the keys where the pair sheet's painted weapon stays as a prop ([] = dropped everywhere);
#                     what: none for a pair sheet that paints no weapon (what the hero holds there is a prop)
#   pose_overrides    {KEY: "the pose in words"}: replaces the pose guide's figure for that key. A class whose base
#                     group is bow or longgun must give KNEEL one (README, "The KNEEL rule")
#   corrections       (optional) {KEY: "sentence"}: what an earlier render got wrong on that key; it ends the key's
#                     paragraph in a sheet's prompt and in a fix's, marked CORRECTION
#   prompt_name       (optional) the name the prompts call the class by, in place of `name` (a provider refused a
#                     sheet whose name and look together read as a known character)
#   long_garment      (optional) {name, reaches, legs}: an outfit piece that reaches below the hip (robe, long coat,
#                     skirt, cape). Sheet W then states its length for the sheet and in every walk figure's
#                     paragraph in place of the "hem above the hip join" rule: name "the robe", reaches "to the
#                     ankles", legs "the legs show only below its hem" (what of the legs is in view)
#   sheet_notes       (optional) {all | A | W | C | D | E | F | G: [lines]}: a CORRECTIONS section of that sheet's prompt (headed
#                     POINTS TO GET RIGHT while the sheet has no accepted render; and
#                     of a fix of that sheet)
#   copy_notes        (optional) {group: "sentence"}: added to that group's copy prompt
#   live              (optional) {C: C7}: the name the sheet's accepted files carry in the pack (a second version made
#                     with prompt.py --as); fix.py and a promoted class's guide read the sheet under it
#   main_arm          far | near: the arm that holds the main weapon (far = the arm farther from the viewer, the classic
#                     models' weapon arm; the shield arm is near). One arm per sequence (stand, walk, cast, victory,
#                     action, each move): `card.py check` refuses a card whose weapon changes arms inside one
#   arm_by_sequence   (optional) {<sequence>: near | far}: a whole sequence played with the other arm, said outright
#   skeleton_keys     (optional) {KEY: {...}}: the stick figure of a non-attack key the card poses itself (a key with a
#                     `pose_overrides` line); fields as a move's `skeleton` entries. An entry without `main` is added
#                     to the model's own figure (the other hand, the second rod)
#   moves[].skeleton  one entry per key, in order: the stick figure of that key in the 80 x 80 cell, the hero facing
#                     left (x grows to the right, y down, the ground at y 76): {pose: <stock pose>, lean, drop, air,
#                     main: [x, y], other: [x, y], foot_n, foot_f, knee_n, knee_f, rod: <degrees> | none, rod2,
#                     float: [x, y], joints: {name: [x, y]}}. main = the weapon hand, other = the other hand; rod: 0 =
#                     the tip points left, 90 = up, 180 = right, 270 = down; float: where a rod no hand holds hovers
#                     (its middle). Stock poses and defaults: skeleton_poses.yaml. Preview: skeleton.py <class>
#   own_pose          (promoted) keys drawn from the model's pose, not from the base class's accepted drawing
"""
