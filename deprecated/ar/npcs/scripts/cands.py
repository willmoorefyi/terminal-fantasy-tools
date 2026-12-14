import sys; sys.path.insert(0, '/tmp/ar-n')
from review import S, build_cells, TOL
TOL['sage_earth_s50_2'] = 30
from review import HOLES
TOL.update({'sage_flame_s50_3': 30, 'dragon_elder_s42_2': 30, 'dragon_guard_s42_3': 48})
for t in ['dragon_guard_s35_1', 'dragon_guard_s42_3', 'dragon_guard_b45_1_dragon_guard_up', 'dragon_guard_d45_1_dragon_guard_side',
          'dragon_guard_d45_2_dragon_guard_side', 'dragon_elder_s42_2', 'dragon_elder_b45_2_dragon_elder_up',
          'dragon_elder_robed_d45_1_dragon_elder_side', 'dragon_elder_robed_d45_2_dragon_elder_side', 'dragon_youth_s42_2',
          'dragon_youth_b45_2_dragon_youth_up', 'dragon_youth_b45_1_dragon_youth_up', 'dragon_youth_d45_1_dragon_youth_side',
          'robot_sentry_s50_1', 'robot_sentry_s50_2', 'robot_sentry_b50_1_robot_knight_up', 'robot_ancient2_s50_1',
          'robot_ancient2_b50_2_knight_up', 'robot_ancient_s55_2']:
    HOLES[t] = TOL.get(t, 14) + 6
# id: (note, rows-spec, site)
CANDS = {
 'luf_citizen_m': ('lufenia', [
   ('A', 's45_1 down+side (old_man guide, 0.45, seed 1); back = strip b45_1 cells 0,2 + 2 mirrored, its blue shifted to the teal (hue 212->190, sat x1.5, val x1.3)',
    lambda: ([S('luf_citizen_m_s45_1'), S('luf_citizen_m_b45_1_old_man_up', 1, 0, (0, 2, 2), (0, 0, 1)), S('luf_citizen_m_s45_1', row=2)], {1: [(212, 30, 190, 1.5, 1.3)]})),
   ('B', 's45_2 down+side (seed 2); back = strip b45_1, the same teal shift',
    lambda: ([S('luf_citizen_m_s45_2'), S('luf_citizen_m_b45_1_old_man_up', 1, 0, (0, 2, 2), (0, 0, 1)), S('luf_citizen_m_s45_2', row=2)], {1: [(212, 30, 190, 1.5, 1.3)]})),
 ]),
 'luf_citizen_f': ('lufenia', [
   ('A', 's55_2 (villager_f guide, 0.55, seed 2): its own back cells r1c2, r1c3',
    lambda: [S('luf_citizen_f_s55_2'), S('luf_citizen_f_s55_2', 3, 1, (1, 2, 2), (0, 0, 1)), S('luf_citizen_f_s55_2', row=2)]),
   ('B', 's55_1 down+side (seed 1); back = strip b55_1',
    lambda: [S('luf_citizen_f_s55_1'), S('luf_citizen_f_b55_1_villager_f_up', 1, 0), S('luf_citizen_f_s55_1', row=2)]),
 ]),
 'robot_sentry': ('sky', [
   ('A', 's50_1 (knight+antenna guide, 0.5, seed 1); back = strip b50_1 cells 0,2 + 2 mirrored',
    lambda: [S('robot_sentry_s50_1'), S('robot_sentry_b50_1_robot_knight_up', 1, 0, (0, 2, 2), (0, 0, 1)), S('robot_sentry_s50_1', row=2)]),
   ('B', 's50_2 (seed 2, orange antenna); back = strip b50_1',
    lambda: [S('robot_sentry_s50_2'), S('robot_sentry_b50_1_robot_knight_up', 1, 0, (0, 2, 2), (0, 0, 1)), S('robot_sentry_s50_2', row=2)]),
 ]),
 'sage_star': ('circle', [
   ('A', 's50_1 (mage guide, 0.5, seed 1); back = strip b50_1 cells 0,2 + 2 mirrored',
    lambda: [S('sage_star_s50_1'), S('sage_star_b50_1_mage_up', 1, 0, (0, 2, 2), (0, 0, 1)), S('sage_star_s50_1', row=2)]),
   ('B', 's50_2 (seed 2, gold hat); back = strip b50_1',
    lambda: [S('sage_star_s50_2'), S('sage_star_b50_1_mage_up', 1, 0, (0, 2, 2), (0, 0, 1)), S('sage_star_s50_2', row=2)]),
 ]),
 'sage_earth': ('circle', [
   ('A', 's50_2 (white_wizard guide, 0.5, seed 2); back = strip b50_1',
    lambda: [S('sage_earth_s50_2'), S('sage_earth_b50_1_white_wizard_up', 1, 0), S('sage_earth_s50_2', row=2)]),
   ('B', 's50_1 (seed 1); back = strip b50_1',
    lambda: [S('sage_earth_s50_1'), S('sage_earth_b50_1_white_wizard_up', 1, 0), S('sage_earth_s50_1', row=2)]),
 ]),
 'sage_flame': ('circle', [
   ('A', 's50_2 (old_man guide, 0.5, seed 2): its own back cells r1c2, r1c3',
    lambda: [S('sage_flame_s50_2'), S('sage_flame_s50_2', 3, 1, (1, 2, 2), (0, 0, 1)), S('sage_flame_s50_2', row=2)]),
   ('B', 's50_3 down+side (seed 3: teal robe, red-orange mantle, torch staff); back = s50_2 cells r1c2, r1c3 with the orange robe shifted to teal (hue 22->188)',
    lambda: ([S('sage_flame_s50_3'), S('sage_flame_s50_2', 3, 1, (1, 2, 2), (0, 0, 1)), S('sage_flame_s50_3', row=2)], {1: [(22, 16, 188, 0.6, 1.0, 0.6)]})),
 ]),
}
GB = (125, 35, 215, 1.0, 1.0)     # green tabard -> the front's blue
CANDS.update({
 'dragon_guard': ('bahamut', [
   ('A', 'front s35_1 row 0 (dragon_guard guide, 0.35); back strip b45_1; side strip d45_1; back/side green tabard shifted to the front blue',
    lambda: ([S('dragon_guard_s35_1'), S('dragon_guard_b45_1_dragon_guard_up', 1), S('dragon_guard_d45_1_dragon_guard_side', 1)], {1: [GB], 2: [GB]})),
   ('B', 'front s35_1 row 0; back b45_1; side strip d45_2 (slimmer, spear held low); the same shift (s42_3 dropped: its render broke the 3x3 grid and its border is a gradient)',
    lambda: ([S('dragon_guard_s35_1'), S('dragon_guard_b45_1_dragon_guard_up', 1), S('dragon_guard_d45_2_dragon_guard_side', 1)], {1: [GB], 2: [GB]})),
 ]),
 'dragon_elder': ('bahamut', [
   ('A', 'front s42_2 row 0 (dragon_elder guide, 0.42, seed 2); back strip b45_2; side strip robed d45_1',
    lambda: [S('dragon_elder_s42_2'), S('dragon_elder_b45_2_dragon_elder_up', 1), S('dragon_elder_robed_d45_1_dragon_elder_side', 1)]),
   ('B', 'front s42_2 row 0; back b45_2; side robed d45_2 (red sash)',
    lambda: [S('dragon_elder_s42_2'), S('dragon_elder_b45_2_dragon_elder_up', 1), S('dragon_elder_robed_d45_2_dragon_elder_side', 1)]),
 ]),
 'dragon_youth': ('bahamut', [
   ('A', 'front s42_2 row 0 (dragon_youth guide, 0.42, seed 2); back strip b45_2; side strip d45_1',
    lambda: [S('dragon_youth_s42_2'), S('dragon_youth_b45_2_dragon_youth_up', 1), S('dragon_youth_d45_1_dragon_youth_side', 1)]),
   ('B', 'front s42_2 row 0; back b45_1 cells 1,2 + 2 mirrored (green back panel shifted blue); side d45_1',
    lambda: ([S('dragon_youth_s42_2'), S('dragon_youth_b45_1_dragon_youth_up', 1, 0, (1, 2, 2), (0, 0, 1)), S('dragon_youth_d45_1_dragon_youth_side', 1)], {1: [(110, 30, 195, 1.0, 1.0)]})),
 ]),
 'luf_senator': ('lufenia', [
   ('A', 's50_2 down+side (old_man guide, 0.5, seed 2, goggles); back strip b50_4 cells 0,2 + 2 mirrored',
    lambda: [S('luf_senator_s50_2'), S('luf_senator_b50_4_old_man_up', 1, 0, (0, 2, 2), (0, 0, 1)), S('luf_senator_s50_2', row=2)]),
   ('B', 's50_1 down+side (seed 1, laurel, purple border); back strip b50_4',
    lambda: [S('luf_senator_s50_1'), S('luf_senator_b50_4_old_man_up', 1, 0, (0, 2, 2), (0, 0, 1)), S('luf_senator_s50_1', row=2)]),
 ]),
 'dr_unne': ('unne', [
   ('A', 's50_2 down+side (burgher guide, 0.5, seed 2); back strip b50_4 (pale coat)',
    lambda: [S('dr_unne_s50_2'), S('dr_unne_b50_4_burgher_up', 1), S('dr_unne_s50_2', row=2)]),
   ('B', 's50_1 down cells 0,2 + 2 mirrored (green coat), side row 2; back strip b50_3 (green coat)',
    lambda: [S('dr_unne_s50_1', 3, 0, (0, 2, 2), (0, 0, 1)), S('dr_unne_b50_3_burgher_up', 1), S('dr_unne_s50_1', row=2)]),
 ]),
 'robot_ancient': ('sky', [
   ('A', 'robot_ancient2 s50_1 down+side (knight guide, 0.5, seed 1); back strip b50_2 (its green shifted to the verdigris teal)',
    lambda: ([S('robot_ancient2_s50_1'), S('robot_ancient2_b50_2_knight_up', 1), S('robot_ancient2_s50_1', row=2)], {1: [(120, 30, 165, 0.85, 1.0)]})),
   ('B', 'robot_ancient s55_2 (master guide, 0.55, seed 2: orange and teal plates) down + side; back strip b50_2 unshifted',
    lambda: [S('robot_ancient_s55_2'), S('robot_ancient2_b50_2_knight_up', 1), S('robot_ancient_s55_2', row=2)]),
 ]),
})
