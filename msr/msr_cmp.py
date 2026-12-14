"""msr_cmp.py job...: $TF_WIP_DIR/review/msr/cmp/<job>.png = the pack's image 1 (parent) above the newest render, both fit to 1400 wide."""
import sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # the tools repo root: python3 -I leaves it off sys.path
import tfconfig  # noqa: E402  (TF_GAME_REPO, TF_WIP_DIR)
# the MSR job packs, their fetched renders and the comparison pages (tfconfig.py: the layout under TF_WIP_DIR)
PACKS, RENDERS, CMP = tfconfig.packs("msr"), tfconfig.renders("msr"), tfconfig.review("msr") / "cmp"
CMP.mkdir(parents=True, exist_ok=True)
for job in sys.argv[1:]:
    last = job
    for n in (1, 2, 3):
        if list((RENDERS/f"{job}-fix{n}").glob("*.png")): last = f"{job}-fix{n}"
    rend = sorted((RENDERS/last).glob("*.png"))[-1]
    ref = Image.open(PACKS/job/"1_this_monster.png").convert("RGB")
    r = Image.open(rend).convert("RGB")
    W = 1400
    def fitw(im, w): return im.resize((w, int(im.height*w/im.width)), Image.Resampling.NEAREST if im.width < w else Image.Resampling.LANCZOS)
    a = fitw(ref, min(W, ref.width*2) if ref.width < W else W); b = fitw(r, W)
    out = Image.new("RGB", (W, a.height+b.height+10), (40, 40, 40)); out.paste(a, (0, 0)); out.paste(b, (0, a.height+10))
    out.save(CMP/f"{last}.png"); print(CMP/f"{last}.png")
