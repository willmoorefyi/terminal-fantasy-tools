from dreview import *
H = {"holes": 20}
def X(*cells): return [list(c) for c in cells]
C = {}
C['dw_miner'] = spec({'s': ('dw_miner_s50_3', 3), 'b': ('dw_miner_b50_3', 1), 'd': ('dw_miner_d50_3', 1)},
    [S('s'), S('b', 0, (1, 2, 2), (0, 0, 1)), S('d')], cut={'s': H, 'b': H, 'd': H},
    shifts={1: [[120, 35, 178, 1.0, 1.0]], 2: [[220, 30, 178, 1.0, 1.0]]})
C['dw_smith'] = spec({'s': ('dw_smith_s50_1', 3), 'b': ('dw_smith_b50_1', 1)},
    [S('s'), S('b'), S('s', 2, (0, 2, 0))], cut={'s': H, 'b': H})
C['dw_elder'] = spec({'s': ('dw_elder_s50_1', 3), 'd': ('dw_elder_d50_1', 1)},
    [S('s'), X(['s', 5, False], ['s', 5, False], ['s', 5, True]), S('d', 0, (0, 2, 0))], cut={'s': H, 'd': H})
C['dw_guard'] = spec({'s': ('dw_guard_s50_1', 3), 'b': ('dw_guard_b50_2', 1)},
    [X(['s', 1, False], ['s', 2, False], ['s', 5, False]), S('b', 0, (1, 2, 1), (0, 0, 1)), S('s', 2, (0, 2, 0))],
    cut={'s': H, 'b': H}, shifts={1: [[120, 35, 220, 1.0, 0.9]]})
C['dw_woman'] = spec({'s': ('dw_woman2_s50_1', 3), 'b': ('dw_woman2_b50_2', 1)},
    [S('s', 1), S('b', 0, (1, 2, 2), (0, 0, 1)), S('s', 2)], cut={'s': H, 'b': {"tol": 30, "holes": 36}})
C['dw_trader'] = spec({'s': ('dw_trader_s50_1', 3), 'b': ('dw_trader_b50_1', 1)},
    [S('s'), S('b'), S('s', 2, (0, 2, 0))], cut={'s': H, 'b': H})
C['dw_foreman'] = spec({'s': ('dw_foreman_s50_1', 3), 'b': ('dw_foreman_b50_2', 1)},
    [S('s'), S('b'), S('s', 2)], cut={'s': H, 'b': H}, shifts={1: [[110, 40, 30, 0.75, 0.75]]})
if __name__ == '__main__':
    page(sys.argv[1], [block(k + '_c1', '', v) for k, v in C.items() if len(sys.argv) < 3 or k in sys.argv[2:]])
