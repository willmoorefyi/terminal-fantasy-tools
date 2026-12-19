"""Family eval harness: the (class, weapon) units of every weapon family, their frames, animations, the plain-language
action sentence of each frame and one sentence saying what the weapon is.

  python3 -I -B units.py --worktree W --out units.json [--families hammer,axe,...] [--full]

Generalised from tools/units.py (the sword harness, untouched). `--families` takes family names (items.yaml `family`:
hammer, axe, great_sword, staff, rapier, knife, claw, nunchaku; also sword, katana) or the design's group names
(haft = hammer + axe, great = great_sword) or `all` (default: the eight families other than sword and katana).

Units (design `handoff/oracle-families.md` section 5; PLAN below). Without `--full` the MINIMUM set (40 units over
the eight families), with it every art shape and every class that can equip it (52). A unit is named
`<class>__<art shape>` (weapons-ai.json `shape`). Which classes can equip an item is read from items.yaml; PLAN only
says which item stands for a shape and which classes are in the minimum set.

Frames of a unit: the 17 common keys, the 7 derived frames (idle_b, the cast and kneel bridges), and the 3 drawn keys
and 3 bridges of the attack the family PLAYS (heroProfiles.resolveProfile: the family's profile, `bludgeon` = the slash
keys, else weapon-motion.yaml `fallback`): 30. `ready@walk` is added where the walk places the weapon on READY
differently from the idle (31), and the nunchaku gets `flail_whirl@b`, the second of the two pictures the game
alternates while the whirl key holds (gripPlacement.namedFrame).

The action sentences state the ACTION only. They never say where the weapon is or should be, which hand holds it,
its angle or its layer (BANNED is checked on every sentence). What the weapon IS (which end is the head) is a
separate sentence per unit (`weapon_sentence`), shown to the judge as "This weapon".
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import yaml

import compose as C

ALL, REST = "all", "rest"      # every class that can equip the item / those not in the minimum set
# family -> [(item id that stands for an art shape, classes in the minimum set, classes added by --full)]
PLAN: dict[str, list[tuple[str, object, object]]] = {
    "hammer": [("hammer", ALL, ()), ("thor_hammer", (), ("knight",))],
    "axe": [("hand_axe", ALL, ()), ("great_axe", (), ("ninja",)), ("light_axe", (), ("warrior",))],
    "staff": [("staff", ALL, ()), ("mage_staff", ("black_mage",), ()), ("heal_staff", (), ("white_wizard",))],
    "knife": [("small_knife", ALL, ()), ("large_dagger", (), ("thief", "black_wizard"))],
    "rapier": [("rapier", ("thief", "red_mage", "knight"), REST)],
    "great_sword": [("giant_sword", ("warrior", "red_wizard"), REST)],
    "claw": [("cat_claw", ALL, ())],
    "nunchaku": [("wooden_nunchaku", ALL, ())],
    # the sword harness's own units, so this harness can be cross-checked against it (not in the default set)
    "sword": [("long_sword", ALL, ())],
    "katana": [("masamune", ALL, ())],
}
GROUPS = {"haft": ["hammer", "axe"], "great": ["great_sword"],
          "all": ["hammer", "axe", "staff", "knife", "rapier", "great_sword", "claw", "nunchaku"]}
GROUP_OF = {"hammer": "haft", "axe": "haft", "great_sword": "great"}       # else the family's own name

# What the weapon IS, by item id, then by art shape: one sentence, so a judge knows which end is which. No placement.
WEAPON = {
    "hammer": "a war hammer: a brown wooden haft with a heavy grey metal head at one end; the other end of the haft is bare",
    "thor_hammer": "a great war hammer: a brown wooden haft with a large gold-banded metal head at one end; the other end of the haft is bare",
    "axe": "a battle axe: a brown wooden haft with a grey axe blade at one end; the other end of the haft is bare",
    "great_axe": "a great axe: a long dark haft with a wide double-bladed grey axe head at one end; the other end of the haft is bare",
    "light_axe": "a light axe: a thin metal haft with a pale double-bladed head at one end; the other end of the haft is a bare brown butt",
    "great_sword": "a great sword: a broad grey blade, a gold cross-guard and a long brown handle; the blade is the far end",
    "staff": "a wooden staff: one long thin brown pole about as long as the hero is tall; its head end has a small round knob, its foot end two thin bands",
    "mage_staff": "a mage's staff: one long thin dark pole about as long as the hero is tall; its head end carries a gold ornament with a red gem, the other end is the foot",
    "heal_staff": "a healer's staff: one long thin grey pole about as long as the hero is tall; its head end carries a gold ornament with a red gem, the other end is the foot",
    "wizard_staff": "a wizard's staff: one long thin pole about as long as the hero is tall; its head end carries a gold ornament with a gem, the other end is the foot",
    "rapier": "a rapier: a thin white needle blade, an ornate guard and a short dark handle; the blade is the far end",
    "knife": "a small knife: a short grey blade, a tiny gold guard and a short brown handle; the whole knife is only about 16 pixel squares long, and the blade is the far end",
    "dagger": "a dagger: a short pale blade, a small cross-guard and a short handle; the whole dagger is only about 21 pixel squares long, and the blade is the far end",
    "claw": "a claw: a brown leather piece worn over the fist with three short grey metal tines sticking out past the knuckles; the tines are the far end",
    "nunchaku": "a nunchaku: two short brown wooden handles joined end to end by a short grey chain; one handle is held and the other swings free, so the game draws it in a few fixed shapes (folded and hanging, bent in mid-swing, or stretched out straight)",
    "long_sword": "a sword: a steel blade, a cross-guard and a handle; the blade is the far end",
    "masamune": "a long curved sword: a slim blade, a small guard and a long handle; the blade is the far end",
}
# family -> (the noun in the sentences, the attack's name, "holding" | "wearing", the word for what lands)
WORDS = {
    "hammer": ("hammer", "Hammer swing", "holding", "blow"), "axe": ("axe", "Axe swing", "holding", "blow"),
    "great_sword": ("great sword", "Great sword swing", "holding", "blow"),
    "staff": ("staff", "Staff strike", "holding", "blow"),
    "rapier": ("rapier", "Rapier thrust", "holding", "point"), "knife": ("knife", "Knife thrust", "holding", "point"),
    "claw": ("claw", "Claw punch", "wearing", "punch"), "nunchaku": ("nunchaku", "Nunchaku attack", "holding", "blow"),
    "sword": ("sword", "Sword slash", "holding", "cut"), "katana": ("sword", "Sword slash", "holding", "cut"),
}

PROFILE_KEYS = {"slash": ("wind", "strike", "follow"), "heavy": ("raise", "strike", "follow"),
                "thrust": ("draw", "lunge", "recover"), "flail": ("wind", "whirl", "snap"),
                "punch": ("chamber", "jab", "recover")}
KEYS_FROM = {"bludgeon": "slash"}             # types/weapons.ts KEYS_FROM: bludgeon plays the slash keys

# Playback order (the runtime's): idle attackChoreography.idlePose; walk / run hero_hw_review.sequences (ATB keys);
# the attack profileChoreography.profileSequence (ready, b1, k1, k2 = contact, b2, k3, b3); cast castAt + castReturnAt;
# kneel kneelChoreography (in1, in2, hold kneel / kneel_b, out in2, in1); victory hero_hw_review.sequences.
ANIMS_BEFORE = [("idle", ["ready", "idle_b"]), ("walk", ["walk_a", "ready", "walk_b", "ready"]), ("run", ["run_a", "run_b"])]
ANIMS_AFTER = [("cast", ["ready", "cast_gather", "cast_rise", "cast", "cast_release"]),
               ("kneel", ["ready", "kneel_in1", "kneel_in2", "kneel", "kneel_b", "kneel_in2", "kneel_in1"]),
               ("victory", ["victory", "victory_b"])]
POSES = ["hurt", "down", "ready_gauge", "defend", "offhand", "chant_b", "item", "evade"]   # one-frame animations
COMMON = ["ready", "cast", "hurt", "down", "victory", "kneel", "ready_gauge", "victory_b", "defend", "walk_a", "walk_b",
          "offhand", "chant_b", "item", "evade", "run_a", "run_b"]
DERIVED = ["idle_b", "cast_gather", "cast_rise", "cast_release", "kneel_in1", "kneel_in2", "kneel_b"]
ALIASES = ["attack", "atk_wind1", "atk_wind2", "atk_mid", "atk_follow"]
ALIAS_ANIM = "attack_core"
WHIRL_B = "flail_whirl@b"       # the whirl key's second picture (tick 3)

# The ACTION of each frame, one sentence. {w} the weapon noun, {A} the attack's name, {holding} holding | wearing,
# {hit} what lands. "left" is where the enemies are; the hero faces left unless the action says otherwise.
# The common and slash sentences are the sword harness's (tools/units.py DESC) with the nouns opened up.
DESC = {
    "ready": "Idle battle stance: standing on guard, facing the enemies off-screen to the left.",
    "idle_b": "Idle battle stance, the breathing frame (the body sinks very slightly); enemies off-screen to the left.",
    "ready@walk": "Walking toward the enemies on the left: the upright moment between the two steps of the walk.",
    "walk_a": "Walking toward the enemies on the left: first step of the walk cycle.",
    "walk_b": "Walking toward the enemies on the left: second step of the walk cycle (the other foot forward).",
    "run_a": "Fleeing the battle: turned around and running away to the right, first step.",
    "run_b": "Fleeing the battle: turned around and running away to the right, second step (the other foot forward).",
    "slash_b1": "{A}, start: leaving the idle stance and beginning to draw the {w} back for the wind-up.",
    "slash_wind": "{A}, wind-up: weight back, the {w} drawn back ready to swing at an enemy to the left.",
    "slash_strike": "{A}, impact: the moment the {hit} lands on an enemy to the left.",
    "slash_b2": "{A}, just after impact: the swing carrying on past the enemy to the left.",
    "slash_follow": "{A}, follow-through: the swing has been carried past the enemy.",
    "slash_b3": "{A}, recovery: coming out of the follow-through back toward the idle stance.",
    "heavy_b1": "{A}, start: leaving the idle stance.",
    "heavy_raise": "{A}, wind-up: the {w} hauled back for a heavy blow, about to be brought down on an enemy to the left.",
    "heavy_strike": "{A}, impact: the moment the {w} comes down on an enemy to the left.",
    "heavy_b2": "{A}, just after impact: the blow carrying on downward.",
    "heavy_follow": "{A}, follow-through: the blow has landed and spent its force.",
    "heavy_b3": "{A}, recovery: returning to the idle stance.",
    "thrust_b1": "{A}, start: leaving the idle stance.",
    "thrust_draw": "{A}, wind-up: coiled back, about to stab at an enemy to the left.",
    "thrust_lunge": "{A}, impact: lunging forward, the moment the point reaches an enemy to the left.",
    "thrust_b2": "{A}, just after impact: starting to pull back.",
    "thrust_recover": "{A}: stepping back out of the lunge.",
    "thrust_b3": "{A}, recovery: returning to the idle stance.",
    "flail_b1": "{A}, start: leaving the idle stance.",
    "flail_wind": "{A}, wind-up: swinging the nunchaku to build up speed.",
    "flail_whirl": "{A}: whirling the nunchaku in fast circles (the game alternates two pictures; this is the first).",
    WHIRL_B: "{A}: whirling the nunchaku in fast circles (the game alternates two pictures; this is the second).",
    "flail_b2": "{A}: the whirl opening out toward an enemy to the left.",
    "flail_snap": "{A}, impact: the moment the free handle snaps out at an enemy to the left.",
    "flail_b3": "{A}, recovery: returning to the idle stance.",
    "punch_b1": "{A}, start: leaving the idle stance.",
    "punch_chamber": "{A}, wind-up: coiled to punch an enemy to the left with the clawed fist.",
    "punch_jab": "{A}, impact: the moment the clawed fist reaches an enemy to the left.",
    "punch_b2": "{A}, just after impact: starting to pull the fist back.",
    "punch_recover": "{A}: recovering after the punch.",
    "punch_b3": "{A}, recovery: returning to the idle stance.",
    "cast_gather": "Casting a spell, start: leaving the idle stance and beginning to raise the free hand, still {holding} the {w}.",
    "cast_rise": "Casting a spell, rising: the free hand almost fully raised, still {holding} the {w}.",
    "cast": "Casting a spell with the free hand raised, while still {holding} the {w}.",
    "cast_release": "Casting a spell, release: the spell is cast and the free hand starts to come back down, still {holding} the {w}.",
    "kneel_in1": "Weakened: starting to sink from the idle stance down to one knee (also shown in reverse when getting back up).",
    "kneel_in2": "Weakened: almost down on one knee (also shown in reverse when getting back up).",
    "kneel": "Kneeling on one knee, weakened and exhausted (a status effect, not defeat), still {holding} the {w}.",
    "kneel_b": "Kneeling on one knee, weakened: the breathing frame (the body sinks very slightly), still {holding} the {w}.",
    "victory": "Victory: the battle is won, standing tall and cheering with the {w}.",
    "victory_b": "Victory, second pose: relaxed and grinning after the battle is won, still {holding} the {w}.",
    "hurt": "Hit by an enemy attack: flinching and recoiling away to the right, still {holding} the {w}.",
    "down": "Knocked out: collapsed on the ground, the {w} dropped and lying on the ground.",
    "ready_gauge": "Ready to act: weight forward, stepping toward the enemies on the left, about to attack.",
    "defend": "Defending: crouched and guarding against an attack coming from the left, still {holding} the {w}.",
    "offhand": "Off-hand strike: lunging forward and hitting an enemy to the left with the free hand or the shield, not with the {w}.",
    "chant_b": "Chanting a spell: concentrating with the arms half raised (a second casting pose), still {holding} the {w}.",
    "item": "Using an item: holding a small potion bottle up with the free hand, still {holding} the {w}.",
    "evade": "Dodging an enemy attack: leaning back and away to the right, one foot lifted, still {holding} the {w}.",
}
# Words an action sentence may not use: they would tell the judge the placement it has to judge.
BANNED = ("angle", "degree", "layer", "behind", "in front", "lead hand", "rear hand", "near hand", "far hand",
          "left hand", "right hand", "both hands", "two hands", "pointing", "control", "planted",
          "above", "below", "overhead", "over the", "on the ground line", "shoulder", "hip", "waist")


def describe(fid: str, family: str) -> str:
    w, attack, holding, hit = WORDS[family]
    return DESC[fid].format(w=w, A=attack, holding=holding, hit=hit)


def kind_of(name: str, table: dict) -> str:
    t = table.get(name)
    return {"bridge": "bridge", "drop": "derived", "alias": "alias"}.get(t[0], "drawn") if t else "drawn"


def resolve(motion: dict, cls: str, fam: str, poses: list[str]) -> tuple[str, str]:
    """heroProfiles.resolveProfile: (the drawn keys the family plays, or 'attack'; the profile it asked for)."""
    have = [p for p, ks in PROFILE_KEYS.items()
            if all(f"{p}_{k}" in poses for k in ks) and all(f"{p}_b{i}" in poses for i in (1, 2, 3))]
    want = ((motion["classes"].get(cls) or {}).get("override") or {}).get(fam, motion["families"][fam])
    for step in [*(want if isinstance(want, list) else [want]), *motion["fallback"]]:  # D-HW43: a profile or an ordered list
        if step == "attack":
            return "attack", want
        k = KEYS_FROM.get(step, step)
        if k in have:
            return k, want
    return "attack", want


def families_of(arg: str | None) -> list[str]:
    out: list[str] = []
    for n in (arg or "all").split(","):
        for f in GROUPS.get(n.strip(), [n.strip()]):
            if f not in PLAN:
                raise SystemExit(f"--families: unknown family {f!r} (known: {sorted(PLAN)}, groups {sorted(GROUPS)})")
            if f not in out:
                out.append(f)
    return out


def build(comp: C.Composer, families: list[str], full: bool) -> dict:
    wt = comp.wt
    items = yaml.safe_load((wt / "assets/data/items.yaml").read_text())
    motion = yaml.safe_load((wt / "assets/data/weapon-motion.yaml").read_text())
    watlas = json.loads((wt / "assets/sprites/weapons-ai.json").read_text())["weapons"]
    by_id = {w["id"]: w for w in items if w.get("type") == "weapon"}
    sheets = json.loads((wt / "assets/sprites/battle-characters-ai.json").read_text())["sheets"]
    classes = [k[:-3] for k in sheets if k.endswith("@hw")]          # atlas order
    hands = motion["weaponHands"]["animations"]
    from gen import hero_drawn as HDR                                   # the worktree's (Composer set sys.path)

    units, problems, notes = [], [], []
    for n in POSES:
        if hands.get(n) != [n]:
            problems.append(f"one-frame pose {n}: weaponHands.animations.{n} is {hands.get(n)}")
    for fam in families:
        for wid, mini, more in PLAN[fam]:
            if wid not in by_id or wid not in watlas:
                problems.append(f"{fam}: item {wid} is not in items.yaml / weapons-ai.json")
                continue
            if by_id[wid].get("family") != fam:
                problems.append(f"{wid}: items.yaml family {by_id[wid].get('family')}, the plan says {fam}")
            can = [c for c in classes if c in by_id[wid].get("usableBy", [])]
            first = can if mini == ALL else [c for c in can if c in mini]
            bad = [c for c in (() if mini == ALL else mini) if c not in can] + \
                  [c for c in (() if more in (ALL, REST) else more) if c not in can]
            if bad:
                problems.append(f"{wid}: the plan names {bad}, which cannot equip it (items.yaml usableBy)")
            extra = [c for c in can if c not in first] if more == REST else [c for c in can if c in more and c not in first]
            shape = watlas[wid]["shape"]
            for cls in first + (extra if full else []):
                poses = comp.poses(cls)
                drawn = json.loads((wt / "assets-src/gen/approved" / cls / "hw/battle.json").read_text())["poses"]
                table = HDR.table(drawn)
                keys, want = resolve(motion, cls, fam, poses)
                unit = f"{cls}__{shape}"
                if keys == "attack":
                    problems.append(f"{unit}: the sheet draws no profile for {want}: it would play the core attack")
                    continue
                if keys != KEYS_FROM.get(want, want):
                    notes.append(f"{unit}: profile {want} is not drawn on the sheet, it plays the {keys} keys")
                k1, k2, k3 = (f"{keys}_{x}" for x in PROFILE_KEYS[keys])
                attack = ["ready", f"{keys}_b1", k1, k2, f"{keys}_b2", k3, f"{keys}_b3"]
                named = comp.is_named(wid)
                if named and keys == "flail":
                    attack.insert(attack.index(k2) + 1, WHIRL_B)         # the whirl's second picture, right after the first
                anim_list = ANIMS_BEFORE + [(f"attack_{keys}", attack)] + ANIMS_AFTER
                for an, names in anim_list:              # the orders may only name frames weapon-motion.yaml puts there
                    off = [n for n in names if n.split("@")[0] not in hands.get(an, []) and n != "ready"]
                    if off:
                        problems.append(f"{unit}: animation {an}: {off} not in weaponHands.animations.{an}")
                want_frames = COMMON + DERIVED + attack[1:]
                missing = [n for n in want_frames if n.split("@")[0] not in poses]
                if missing:
                    problems.append(f"{unit}: frames missing from the atlas: {missing}")
                # READY inside the walk: its own frame only when the game places the weapon differently there
                pw, pi = comp.placement(cls, "ready", wid, "walk"), comp.placement(cls, "ready", wid, "idle")
                split = (pw.sig() if pw else None) != (pi.sig() if pi else None)
                anims = {an: [("ready@walk" if (n == "ready" and an == "walk" and split) else n)
                              for n in names if n.split("@")[0] in poses] for an, names in anim_list}
                frames, seen = [], set()

                def add(fid: str, pose: str, anim: str) -> None:
                    if fid in seen or pose not in poses:
                        return
                    seen.add(fid)
                    member = [an for an, ids in anims.items() if fid in ids]
                    f = {"id": fid, "pose": pose, "anim": anim, "kind": kind_of(pose, table),
                         "animations": member or [fid],            # a one-frame pose is its own animation
                         "description": describe(fid, fam)}
                    if fid == WHIRL_B:
                        f["tick"] = C.WHIRL_STEP                   # the render frame the second picture starts at
                    frames.append(f)
                for an, ids in anims.items():                 # animation frames first, in playback order
                    for fid in ids:
                        pose = fid.split("@")[0]
                        # READY opening an attack / cast / kneel plays as the idle frame (weaponHands.handAnimationOf)
                        add(fid, pose, "walk" if fid == "ready@walk" else ("idle" if pose == "ready" else an))
                for n in POSES:
                    add(n, n, n)
                left = [n for n in want_frames if n not in seen and n.split("@")[0] in poses]
                if left:
                    problems.append(f"{unit}: frames in no animation: {left}")
                ids = {f["id"] for f in frames}
                # the core-attack aliases copy the slash keys: they belong to a unit only when it plays those keys
                aliases = [{"alias": al, "source": table[al][1], "anim": ALIAS_ANIM,
                            "source_anim": next(f["anim"] for f in frames if f["id"] == table[al][1])}
                           for al in ALIASES if al in poses and table.get(al, ("",))[0] == "alias" and table[al][1] in ids]
                sentence = WEAPON.get(wid) or WEAPON.get(shape)
                if not sentence:
                    problems.append(f"{unit}: no weapon sentence for item {wid} / shape {shape}")
                units.append({"unit": unit, "class": cls, "weapon": wid, "shape": shape, "family": fam,
                              "group": GROUP_OF.get(fam, fam), "profile": want, "keys": keys, "named": named,
                              "noun": WORDS[fam][0], "weapon_sentence": f"This weapon is {sentence}.",
                              "minimum": cls in first, "frames": frames, "animations": anims,
                              "poses": [n for n in POSES if n in poses], "aliases": aliases})
    dup = sorted({u["unit"] for u in units if sum(v["unit"] == u["unit"] for v in units) > 1})
    if dup:
        problems.append(f"unit names used twice: {dup}")
    for u in units:                                       # no sentence may leak placement words
        for f in u["frames"]:
            hit = [b for b in BANNED if b in f["description"].lower()]
            if hit:
                problems.append(f"{u['unit']}: description of {f['id']} uses {hit}")
    head = subprocess.run(["git", "-C", str(wt), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    return {"worktree": str(wt), "head": head, "families": families, "full": full, "units": units,
            "problems": problems, "notes": notes}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--worktree", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--families", help="family or group names, comma separated (default: all eight)")
    ap.add_argument("--full", action="store_true", help="every art shape and class, not only the minimum set")
    a = ap.parse_args(argv)
    out = build(C.Composer(a.worktree), families_of(a.families), a.full)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, indent=1) + "\n")
    count: dict[str, int] = {}
    for u in out["units"]:
        count[u["family"]] = count.get(u["family"], 0) + 1
        ids = [f["id"] for f in u["frames"]]
        print(f"{u['unit']}: {u['weapon']} ({u['family']}, plays {u['keys']}), {len(ids)} frames, {len(u['aliases'])} aliases"
              + (", ready@walk" if "ready@walk" in ids else "") + (", whirl@b" if WHIRL_B in ids else ""))
    print(f"{len(out['units'])} units ({', '.join(f'{f} {n}' for f, n in count.items())}) -> {a.out}")
    for n in out["notes"]:
        print("NOTE", n)
    for p in out["problems"]:
        print("PROBLEM", p)
    return 1 if out["problems"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
