"""Classic pass tranche A: the marsh_bog texture set's -fix1 job (the coordinator's review, 2026-12-11: the T0 set's
ceiling, face, floor and water all sat near luminance 42, so walls vanished and the water read as peat). Reuses the
T0 generator (classic_pass/packs/tools/gen_tex.py) with a re-specified marsh set; writes a/pack/jobs/<job>."""
import importlib.util
import sys
from pathlib import Path

HOME = Path.home()
T0 = HOME / "temp/ff-game/classic_pass/packs/tools"
sys.path.insert(0, str(T0))
spec = importlib.util.spec_from_file_location("gen_tex", T0 / "gen_tex.py")
G = importlib.util.module_from_spec(spec)
spec.loader.exec_module(G)
from tex_specs import SETS  # noqa: E402

G.REPO = HOME / "personal/ff-game/.claude/worktrees/classic-a"
G.OUT = HOME / "temp/ff-game/classic_pass/a/pack"
G.JOBS = G.OUT / "jobs"
base = next(t for t in SETS if t["id"] == "marsh_bog")
VALUES = (" VALUE PLAN (most important): the four surfaces must be clearly different in brightness so a player sees "
          "at a glance where walls, floor and water are. Ceiling: the DARKEST piece, near-black peat (about 10-20 % "
          "brightness) with a few dull moss flecks. Wall face: clearly LIGHTER than both ceiling and floor (about "
          "45-55 % brightness), lit warm clay and peat with pale grey barrow stones, its cap a lit root-and-moss "
          "lip. Floor: mid-dark (about 28-35 %), a warmer brown mud than the face. Boardwalk: the LIGHTEST walked "
          "surface (about 50-60 %), pale grey-tan weathered planks with dark gaps, so it reads on the water. Water: "
          "clearly WATER, a murky dark green-teal bog pool (about 20-30 %, hue clearly greener and cooler than the "
          "mud), with soft lighter ripple lines and pale green duckweed specks and a little oily sheen; never brown "
          "like the mud.")
fix = {**base, "job": "cl-tex-marsh-bog-fix1",
       "title": base["title"].replace("black bog water everywhere", "murky green bog water everywhere, crossed by "
                                      "plank boardwalks"),
       "palette": "Near-black peat for the ceiling, warm lit clay-brown and grey barrow stone for the wall face, "
                  "brown mud for the floor, pale grey-tan rotting planks, murky dark green-teal bog water with pale "
                  "duckweed, rotting olive and sickly yellow-green moss",
       "ceiling": "the cave's ceiling of wet near-black peat and roots seen from directly above: tangled black "
                  "roots and peat clods, a few dull moss flecks, by far the darkest piece, impassable",
       "face": "a cave wall seen from the front, clearly lighter than the ceiling and the floor: cut clay and peat "
               "lit warm brown, roots hanging through it, a band of pale slick wet clay every 24 px, an old pale "
               "grey barrow stone set in it every 48 px (the repeat). The cap is a lit ragged lip of roots and moss "
               "against the dark ceiling; the foot is a skirt of wet mud against the floor",
       "floor": "the cave floor of packed wet brown mud and peat, footprints and sedge stubble, a few flat stones; "
                "mid-dark, warmer and browner than the water",
       "g2_desc": "an old boardwalk of pale grey-tan weathered planks laid crosswise with dark gaps between them, "
                  "some split or sunk; the lightest walked surface, clearly a wooden path that reads on water",
       "water": "a still, murky dark green-teal bog pool (clearly water, cooler and greener than the mud), soft "
                "lighter ripple lines, pale green duckweed specks and a faint oily sheen; no waves, no brown",
       "refs": ["assets-src/gen/user_art/clmarshtex/cl-tex-marsh-bog.png", f"{G.UA if hasattr(G, 'UA') else 'assets-src/gen/user_art'}/cs3tex/cs3-tex-fen.png"],
       "distinct": "The TOP image is this place's first set: keep its materials and mood (peat, roots, barrow "
                   "stone, boardwalk planks) but it FAILED because every piece is the same dark brown; redraw it "
                   "with the value plan below. The BOTTOM image (a reed fen) shows water that reads as water; "
                   "this cave stays darker and has no reeds or laid flags." + VALUES}
G.SETS[:] = [fix]
import tex_specs  # noqa: E402
tex_specs.SETS[:] = [fix]
G.SETS = [fix]
G.main.__globals__["SETS"] = [fix]
G.main()
