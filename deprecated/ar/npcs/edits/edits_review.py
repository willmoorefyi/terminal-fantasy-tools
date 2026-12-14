import sys; sys.path.insert(0, '/tmp/ar-n')
import review as R
from PIL import Image
N = '/Users/wlmmoor/temp/ff-game/ar/npcs/native/'; OUT = '/Users/wlmmoor/temp/ff-game/ar/npcs/edits/'
R.NAT = '/tmp/ar-n2/natcopy'
def L(p): return Image.open(p).convert('RGBA')
jobs = {
 'luf_citizen_f': ('lufenia', [('BEFORE A (as reviewed)', L(N + 'luf_citizen_f_A_field.png')), ('BEFORE B (as reviewed)', L(N + 'luf_citizen_f_B_field.png')),
                               ('AFTER: A down + up, B side (left / right), one shared 16-colour palette', L('raw/luf_citizen_f_after.png'))]),
 'dragon_youth': ('bahamut', [('BEFORE B', L(N + 'dragon_youth_B_field.png')),
                              ('AFTER: side frames 2, 3 mirrored (all face the row direction); side stand: forward tail segment erased (x 32-47, y 66-79) and re-outlined', L('raw/dragon_youth_after.png'))]),
 'robot_sentry': ('sky', [('BEFORE B', L(N + 'robot_sentry_B_field.png')),
                          ('AFTER: back row red visor / vents -> its own grey ramp (#4a0808 -> #39394a, #9c1008 -> #8c94a5); visor eye slots filled #737b8c', L('raw/robot_sentry_after.png'))]),
 'dr_unne': ('unne', [('BEFORE B', L(N + 'dr_unne_B_field.png')),
                      ('AFTER: side steps brown waistcoat -> coat green (#421808 -> #183918, #7b4218 -> #296329); back stand green stripe -> white coat ramp', L('raw/dr_unne_after.png'))]),
 'robot_ancient_candidates': ('sky', [
     ('A as reviewed (up / down kept in every candidate)', L('raw/robot_ancient_A_orig.png')),
     ('C1: new side strip v1 d65 seed 1 (knight_side guide, 0.65; Bedrock) - 3/4 view, walks, bronze + verdigris', L('raw/robot_ancient_C1.png')),
     ('C2: new side strip v1 d65 seed 3 (knight_side guide, 0.65; Bedrock) - true profile, walks; orange accents moved to rust bronze (hue 32 -> 24, val x0.62)', L('raw/robot_ancient_C2.png')),
     ('C3: B side row recoloured offline (orange -> bronze, green -> verdigris; ground -> bronze) - NOT clean: frame 2 faces the viewer (step R = step L), the ground plate stays', L('raw/robot_ancient_C3.png'))]),
}
import os; os.makedirs(R.NAT, exist_ok=True)
for cid, (site, items) in jobs.items():
    blocks = [R.block(f'{cid}_{i}', note, sh, site, pick=note.startswith('AFTER') or note.startswith('C2')) for i, (note, sh) in enumerate(items)]
    R.vstack(blocks).convert('RGB').save(f'{OUT}{cid}.png'); print(cid)
