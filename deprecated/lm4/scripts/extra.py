import __main__ as S
R, P = S.R, S.P
u = S.u
S.PICKS['BRIG'] = [(u('brig', 4, 'b'), R, P, False, None), (u('brig', 6, 'b'), R, P, False, None),
                   (u('brig', 1), R, P, False, None), (u('brig', 5, 'b'), R, P, False, None)]
S.PICKS['SUB'] = [(u('submarine', 6, 'b'), R, P, False, None), (u('submarine', 2), R, P, False, None),
                  (u('submarine', 4, 'b'), dict(rim=4, base_y=0.74), P, False, None)]
S.SPEC['fishing_boat'] = ((3, 2), "Onrac's fishing boat, 3x2 at (14,37) as now; remove_bg drops the render's white reflection", [
    (u('fishing_boat', 3), {}, P, True, None), (u('fishing_boat', 2), {}, P, True, None), (u('fishing_boat', 1), {}, P, True, None)])
Q = dict(fill=0.97, apron=0.12)
S.SPEC['town_pravoka'] = ((2, 2), "Pravoka's world icon at its ICON 2x2 (130-131, 99-100; frozen core, no room to grow); now the generic town_icon row", [
    (u('town_pravoka', 3), R, Q, False, None), (u('town_pravoka', 2), R, Q, False, None), (u('town_pravoka', 1), R, Q, False, None)])
S.SPEC['town_elfheim'] = ((3, 3), "Elfheim's world icon at its ICON 3x3 (81-83, 151-153), door (82,151) top middle, gate (82,150) north; now the elf-tinted town_icon", [
    (u('town_elfheim', 3), R, Q, False, None), (u('town_elfheim', 1), R, Q, False, None), (u('town_elfheim', 2), R, Q, False, None)])
S.SPEC['town_crescent'] = ((3, 3), "Crescent's world icon at its ICON 3x3 (149-151, 123-125), door (149,124), gate (148,124) west", 'CRES')
S.SPEC['town_gaia'] = ((3, 2), "Gaia's world icon, proposed 3x2 (150-152, 12-13; now town_icon 2x2), door (150,13)", 'GAIA')
S.PICKS['CRES'] = [(u('town_crescent', 4, 'b'), R, Q, False, None), (u('town_crescent', 5, 'b'), R, Q, False, None),
                   (u('town_crescent', 1), dict(rim=4, pocket=15), Q, False, None)]
S.PICKS['GAIA'] = [(u('town_gaia', 3), R, Q, False, None), (u('town_gaia', 2), R, Q, False, None), (u('town_gaia', 1), R, Q, False, None)]
