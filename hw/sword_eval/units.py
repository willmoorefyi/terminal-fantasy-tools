"""Sword eval harness: the (class, weapon) units, their frames, animations and plain-language action descriptions.

  python3 -I -B units.py --worktree W --out units.json

Everything is derived from the worktree's data (nothing class-specific is hard-coded):
  - assets/data/items.yaml (family, usableBy), assets/sprites/weapons-ai.json (art shape) -> the units:
      SWORD unit  : every class that can equip a `family: sword` item. Its weapon is the item `long_sword` when the class
                    can equip it, else the class's first item (items.yaml order) of art shape `long_sword`, else its
                    first sword-family item of any shape (the unit is then named after that shape).
      KATANA unit : every class that can equip `masamune`.
  - assets/sprites/battle-characters-ai.json `<cls>@hw`.poses -> which frames exist;
    assets-src/gen/hero_drawn.table(drawn keys) -> which are derived (bridge / drop) and the attack aliases.
  - assets/data/weapon-motion.yaml: the weapon's profile must be `slash` (families), and every animation below is
    checked against `weaponHands.animations` (membership); the PLAYBACK ORDER is the runtime's (sources at ANIMS).

A "frame" here is what the player can see: an atlas pose played inside an animation. READY is shared by the idle and
the walk (weaponHands may give it another grip in the walk); when its placement differs there, the walk's READY becomes
its own frame `ready@walk`, else the walk reuses `ready`.

The descriptions state the ACTION only (taken from the pose briefs, build_hero_jobs.KEYS / hero_hw.py ORDER and
hero_drawn.py's bridge table). They never say where the sword is, which hand, which layer or which angle.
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

SWORD_ITEM, SWORD_SHAPE, KATANA_ITEM = "long_sword", "long_sword", "masamune"
PROFILE = "slash"

# Playback order (the runtime's): idle attackChoreography.idlePose; walk / run hero_hw_review.sequences (ATB keys);
# attack_slash profileChoreography.profileSequence (ready, b1, k1, k2 = contact, b2, k3, b3); cast attackChoreography
# castAt (gather, rise, cast) + castReturnAt (release); kneel kneelChoreography (in1, in2, hold kneel / kneel_b, out
# in2, in1); victory hero_hw_review.sequences. A name may repeat (the strip repeats the tile).
ANIMS: list[tuple[str, list[str]]] = [
    ("idle", ["ready", "idle_b"]),
    ("walk", ["walk_a", "ready", "walk_b", "ready"]),
    ("run", ["run_a", "run_b"]),
    ("attack_slash", ["ready", "slash_b1", "slash_wind", "slash_strike", "slash_b2", "slash_follow", "slash_b3"]),
    ("cast", ["ready", "cast_gather", "cast_rise", "cast", "cast_release"]),
    ("kneel", ["ready", "kneel_in1", "kneel_in2", "kneel", "kneel_b", "kneel_in2", "kneel_in1"]),
    ("victory", ["victory", "victory_b"]),
]
# One-frame poses: each is its own one-frame animation in weaponHands.animations.
POSES = ["hurt", "down", "ready_gauge", "defend", "offhand", "chant_b", "item", "evade"]
# The frame set the task names (checked against the atlas; a missing one is reported, not invented).
COMMON = ["ready", "cast", "hurt", "down", "victory", "kneel", "ready_gauge", "victory_b", "defend", "walk_a", "walk_b",
          "offhand", "chant_b", "item", "evade", "run_a", "run_b"]
SLASH = ["slash_wind", "slash_strike", "slash_follow"]
DERIVED = ["idle_b", "cast_gather", "cast_rise", "cast_release", "kneel_in1", "kneel_in2", "kneel_b"]
BRIDGES = ["slash_b1", "slash_b2", "slash_b3"]
ALIASES = ["attack", "atk_wind1", "atk_wind2", "atk_mid", "atk_follow"]
ALIAS_ANIM = "attack_core"

# The ACTION of each frame, one sentence. No sword position, hand, layer or angle (the evaluator must judge those
# from the drawing). "left" is where the enemies are; the hero faces left unless the action says otherwise.
DESC = {
    "ready": "Idle battle stance: standing on guard, facing the enemies off-screen to the left.",
    "idle_b": "Idle battle stance, the breathing frame (the body sinks very slightly); enemies off-screen to the left.",
    "ready@walk": "Walking toward the enemies on the left: the upright moment between the two steps of the walk.",
    "walk_a": "Walking toward the enemies on the left: first step of the walk cycle.",
    "walk_b": "Walking toward the enemies on the left: second step of the walk cycle (the other foot forward).",
    "run_a": "Fleeing the battle: turned around and running away to the right, first step.",
    "run_b": "Fleeing the battle: turned around and running away to the right, second step (the other foot forward).",
    "slash_b1": "Sword slash, start: leaving the idle stance and beginning to draw the sword back for the wind-up.",
    "slash_wind": "Sword slash, wind-up: weight back, the sword drawn back ready to swing at an enemy to the left.",
    "slash_strike": "Sword slash, impact: the moment the cut lands on an enemy to the left.",
    "slash_b2": "Sword slash, just after impact: the swing carrying on past the enemy to the left.",
    "slash_follow": "Sword slash, follow-through: the swing has been carried past the enemy.",
    "slash_b3": "Sword slash, recovery: coming out of the follow-through back toward the idle stance.",
    "cast_gather": "Casting a spell, start: leaving the idle stance and beginning to raise the free hand, still holding the sword.",
    "cast_rise": "Casting a spell, rising: the free hand almost fully raised, still holding the sword.",
    "cast": "Casting a spell with the free hand raised, while still holding the sword.",
    "cast_release": "Casting a spell, release: the spell is cast and the free hand starts to come back down, still holding the sword.",
    "kneel_in1": "Weakened: starting to sink from the idle stance down to one knee (also shown in reverse when getting back up).",
    "kneel_in2": "Weakened: almost down on one knee (also shown in reverse when getting back up).",
    "kneel": "Kneeling on one knee, weakened and exhausted (a status effect, not defeat), still holding the sword.",
    "kneel_b": "Kneeling on one knee, weakened: the breathing frame (the body sinks very slightly), still holding the sword.",
    "victory": "Victory: the battle is won, standing tall and cheering with the sword.",
    "victory_b": "Victory, second pose: relaxed and grinning after the battle is won, still holding the sword.",
    "hurt": "Hit by an enemy attack: flinching and recoiling away to the right, still holding the sword.",
    "down": "Knocked out: collapsed on the ground, the sword dropped and lying on the ground.",
    "ready_gauge": "Ready to act: weight forward, stepping toward the enemies on the left, about to attack.",
    "defend": "Defending: crouched and guarding against an attack coming from the left, still holding the sword.",
    "offhand": "Off-hand strike: lunging forward and hitting an enemy to the left with the free hand or the shield, not with the sword.",
    "chant_b": "Chanting a spell: concentrating with the arms half raised (a second casting pose), still holding the sword.",
    "item": "Using an item: holding a small potion bottle up with the free hand, still holding the sword.",
    "evade": "Dodging an enemy attack: leaning back and away to the right, one foot lifted, still holding the sword.",
}
BANNED = ("angle", "degree", "layer", "behind", "in front", "lead hand", "rear hand", "near hand", "far hand",
          "left hand", "right hand", "pointing", "control")


def kind_of(name: str, table: dict) -> str:
    t = table.get(name)
    return {"bridge": "bridge", "drop": "derived", "alias": "alias"}.get(t[0], "drawn") if t else "drawn"


def sig(p: C.Placed | None):
    """What decides the picture of a frame's weapon: used to tell `ready` in the walk from `ready` in the idle."""
    return None if p is None else (p.index, p.left, p.top, p.z, p.fist)


def build(comp: C.Composer) -> dict:
    wt = comp.wt
    items = yaml.safe_load((wt / "assets/data/items.yaml").read_text())
    motion = yaml.safe_load((wt / "assets/data/weapon-motion.yaml").read_text())
    watlas = json.loads((wt / "assets/sprites/weapons-ai.json").read_text())["weapons"]
    weapons = [i for i in items if i.get("type") == "weapon"]
    by_id = {w["id"]: w for w in weapons}
    sheets = json.loads((wt / "assets/sprites/battle-characters-ai.json").read_text())["sheets"]
    classes = [k[:-3] for k in sheets if k.endswith("@hw")]          # atlas order
    hands = motion["weaponHands"]["animations"]
    from gen import hero_drawn as HDR                                   # the worktree's (Composer set sys.path)

    # the animation orders above must only name frames weapon-motion.yaml puts in that animation (READY: idle's)
    for an, names in ANIMS:
        extra = [n for n in names if n not in hands.get(an, []) and n != "ready"]
        if extra:
            raise SystemExit(f"animation {an}: {extra} not in weapon-motion.yaml weaponHands.animations.{an}")
    for n in POSES:
        if hands.get(n) != [n]:
            raise SystemExit(f"one-frame pose {n}: weaponHands.animations.{n} is {hands.get(n)}")

    def pick(cls: str) -> list[tuple[str, str]]:
        """[(unit shape name, weapon item id)] of the class: its sword unit and its katana unit."""
        out = []
        swords = [w["id"] for w in weapons if w.get("family") == "sword" and cls in w.get("usableBy", [])]
        if swords:
            if SWORD_ITEM in swords:
                out.append((SWORD_SHAPE, SWORD_ITEM))
            else:
                same = [w for w in swords if watlas[w]["shape"] == SWORD_SHAPE]
                wid = same[0] if same else swords[0]
                out.append((watlas[wid]["shape"], wid))
        if cls in by_id[KATANA_ITEM].get("usableBy", []):
            out.append((KATANA_ITEM, KATANA_ITEM))
        return out

    units, problems = [], []
    for cls in classes:
        poses = comp.poses(cls)
        drawn = json.loads((wt / "assets-src/gen/approved" / cls / "hw/battle.json").read_text())["poses"]
        table = HDR.table(drawn)
        for shape, wid in pick(cls):
            fam = by_id[wid]["family"]
            prof = ((motion["classes"].get(cls) or {}).get("override") or {}).get(fam, motion["families"][fam])
            prof = prof[0] if isinstance(prof, list) else prof     # D-HW43: an ordered list; its first choice
            if prof != PROFILE:
                problems.append(f"{cls} {wid}: profile {prof}, not {PROFILE}")
            unit = f"{cls}__{shape}"
            want = COMMON + SLASH + DERIVED + BRIDGES
            missing = [n for n in want + ALIASES if n not in poses]
            if missing:
                problems.append(f"{unit}: frames missing from the atlas: {missing}")
            # ready inside the walk: its own frame only when the game places the sword differently there
            split = sig(comp.placement(cls, "ready", wid, "walk")) != sig(comp.placement(cls, "ready", wid, "idle"))
            anims = {}
            for an, names in ANIMS:
                anims[an] = [("ready@walk" if (n == "ready" and an == "walk" and split) else n)
                             for n in names if n in poses]
            frames, seen = [], set()

            def add(fid: str, pose: str, anim: str) -> None:
                if fid in seen or pose not in poses:
                    return
                seen.add(fid)
                member = [an for an, ids in anims.items() if fid in ids]
                frames.append({"id": fid, "pose": pose, "anim": anim, "kind": kind_of(pose, table),
                               "animations": member or [fid],          # a one-frame pose is its own animation
                               "description": DESC[fid]})
            for an, ids in anims.items():                 # animation frames first, in playback order
                for fid in ids:
                    pose = fid.split("@")[0]
                    # READY opening an attack / cast / kneel plays as the idle frame (weaponHands.handAnimationOf)
                    add(fid, pose, "walk" if fid == "ready@walk" else ("idle" if pose == "ready" else an))
            for n in POSES:
                add(n, n, n)
            left = [n for n in want if n not in seen and n in poses]
            if left:
                problems.append(f"{unit}: frames in no animation: {left}")
            aliases = [{"alias": al, "source": table[al][1], "anim": ALIAS_ANIM,
                        "source_anim": next(f["anim"] for f in frames if f["id"] == table[al][1])}
                       for al in ALIASES if al in poses and table.get(al, ("",))[0] == "alias"]
            units.append({"unit": unit, "class": cls, "weapon": wid, "shape": watlas[wid]["shape"], "family": fam,
                          "profile": prof, "frames": frames, "animations": anims, "poses": [n for n in POSES if n in poses],
                          "aliases": aliases})
    for fid, d in DESC.items():                           # the descriptions must not leak placement words
        hit = [b for b in BANNED if b in d.lower()]
        if hit:
            problems.append(f"description of {fid} uses {hit}")
    head = subprocess.run(["git", "-C", str(wt), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    return {"worktree": str(wt), "head": head, "units": units, "problems": problems}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--worktree", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    out = build(C.Composer(a.worktree))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, indent=1) + "\n")
    for u in out["units"]:
        print(f"{u['unit']}: weapon {u['weapon']} (shape {u['shape']}), {len(u['frames'])} frames, "
              f"{len(u['aliases'])} aliases, ready@walk {'yes' if any(f['id'] == 'ready@walk' for f in u['frames']) else 'no'}")
    print(f"{len(out['units'])} units -> {a.out}")
    for p in out["problems"]:
        print("PROBLEM", p)
    return 1 if out["problems"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
