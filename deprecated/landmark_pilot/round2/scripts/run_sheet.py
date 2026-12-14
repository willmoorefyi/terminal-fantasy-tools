import sys, os; sys.path.insert(0, '/tmp/lm-pilot/r2')
import mk2
D = os.path.expanduser('~/Desktop/landmark_pilot/round2')
G = {'green_y': 0.82}
SPEC = {
 'volcano': ("user pick b_21; white sticker rim peeled (rim 24)", [
    ('volcano_ultra_b_21', dict(rim=24), dict(apron=0.15), False, None),
    ('volcano_ultra_a_12', {}, dict(apron=0.15), True, None),
    ('volcano_ultra_a_11', {}, dict(apron=0.15), True, None)]),
 'windmill': ("seed 13; grass mound and path cut at the door step", [
    ('windmill_ultra_a_13', dict(base_y=0.875, green_y=0.70), {}, True, None),
    ('windmill_ultra_a_12', dict(green_y=0.80), {}, True, None)]),
 'cave_mouth': ("seed 12, rock nudged to the mountains' warm taupe", [
    ('cave_mouth_ultra_a_12', {}, dict(apron=0.15), True, 'taupe'),
    ('cave_mouth_ultra_b_22', {}, dict(apron=0.15), True, 'taupe'),
    ('cave_mouth_ultra_a_12', {}, dict(apron=0.15), True, None)]),
 'buried_hull': ("user pick d_42; enclosed white pockets erased", [
    ('buried_hull_ultra_d_42', dict(rim=6, pocket=5), dict(apron=0.3), False, None),
    ('buried_hull_ultra_d_41', dict(rim=6, pocket=5), dict(apron=0.3), False, None),
    ('buried_hull_ultra_c_33', dict(rim=6), dict(apron=0.3), False, None)]),
 'tower': ("", [
    ('tower_ultra_a_3', dict(rim=4, green_y=0.85), {}, False, None),
    ('tower_ultra_a_2', dict(rim=4, green_y=0.85), {}, False, None),
    ('tower_ultra_a_1', dict(rim=4, pocket=9, green_y=0.78), {}, False, None)]),
 'shrine': ("", [
    ('shrine_ultra_a_3', dict(rim=4, green_y=0.6), dict(apron=0.15), False, None),
    ('shrine_ultra_a_2', dict(rim=4, green_y=0.6), dict(apron=0.15), False, None),
    ('shrine_ultra_a_1', dict(rim=4), dict(apron=0.15), False, None)]),
 'dock_post': ("", [
    ('dock_post_ultra_a_3', dict(rim=3), dict(apron=0.15), False, None),
    ('dock_post_ultra_a_2', dict(rim=3), dict(apron=0.15), False, None),
    ('dock_post_ultra_a_1', dict(rim=3), dict(apron=0.15), False, None)]),
 'sky_ring': ("", [
    ('sky_ring_ultra_b_4', dict(rim=4, pocket=7, green_y=0.7), dict(apron=0.1), False, None),
    ('sky_ring_ultra_a_1', {}, {}, True, None),
    ('sky_ring_ultra_a_3', dict(rim=4, green_y=0.75), {}, False, None)]),
 'ice_floe': ("", [
    ('ice_floe_ultra_a_1', {}, {}, False, None),
    ('ice_floe_ultra_a_2', {}, {}, False, None),
    ('ice_floe_ultra_a_3', {}, {}, False, None)]),
 'waterfall': ("", [
    ('waterfall_ultra_b_3', {}, dict(apron=0.1), False, None),
    ('waterfall_ultra_b_2', {}, dict(apron=0.1), False, None),
    ('waterfall_ultra_b_4', {}, dict(apron=0.1), False, None)]),
 'tent': ("", [
    ('tent_ultra_a_1', dict(rim=4, green_y=0.8), dict(apron=0.1), False, None),
    ('tent_ultra_a_2', dict(rim=4, green_y=0.8), dict(apron=0.1), False, None),
    ('tent_ultra_a_3', dict(rim=4), dict(apron=0.1), False, None)]),
 'dome': ("", [
    ('dome_ultra_a_2', dict(rim=4, green_y=0.78), {}, False, None),
    ('dome_ultra_a_3', dict(rim=4, green_y=0.78), {}, False, None),
    ('dome_ultra_a_1', dict(rim=4, green_y=0.78), {}, False, None)]),
 'tuft': ("", [
    ('tuft_ultra_a_2', dict(rim=3), {}, False, None),
    ('tuft_ultra_a_3', dict(rim=3), {}, False, None)]),
 'town_melmond': ("2x1 cells, as FX-D's town_icon_1_*", [
    ('town_melmond_ultra_a_2', dict(rim=4), dict(fill=0.9), False, None),
    ('town_melmond_ultra_a_3', dict(rim=4, pocket=9), dict(fill=0.9), False, None),
    ('town_melmond_ultra_a_1', dict(rim=4, pocket=9), dict(fill=0.9), False, None)]),
 'town_onrac': ("2x1 cells, as FX-D's town_icon_1_*", [
    ('town_onrac_ultra_a_2', dict(rim=4), dict(fill=0.9), False, None),
    ('town_onrac_ultra_a_3', dict(rim=4, pocket=9), dict(fill=0.9), False, None),
    ('town_onrac_ultra_a_1', dict(rim=4, pocket=9), dict(fill=0.9), False, None)]),
}
if __name__ == '__main__':
    names = sys.argv[1:] or list(SPEC)
    for n in names:
        note, cands = SPEC[n]
        b = mk2.block(n, [mk2.make(n, t, cut=c, pix=p, nobg=nb, post=post) for t, c, p, nb, post in cands], note)
        print(n, mk2.stack([b], f'{D}/{n}.png'), flush=True)
