from dreview import *
H = {"holes": 20}
def X(*cells): return [list(c) for c in cells]
def ramp(cells, rect, match, to_cells, to, why, mode="rank"):
    match = dict({"vmin": 0.22}, **match)
    return {"op": "ramp", "cells": cells, "rect": rect, "match": match, "to": dict(to, cells=to_cells), "mode": mode, "why": why}
R0 = [[0, 0], [0, 1], [0, 2]]; R1 = [[1, 0], [1, 1], [1, 2]]; R2 = [[2, 0], [2, 1], [2, 2]]
C = {}
SB = float(os.environ.get('SB', '1.0'))
C['dw_miner'] = spec({'s': ('dw_miner_s50_3', 3), 'b': ('dw_miner_b50_3', 1), 'd': ('dw_miner_d50_3', 1)},
    [X(['s', 3, False], ['s', 4, False], ['s', 4, True]), S('b', 0, (1, 2, 2), (0, 0, 1)), S('d')], cut={'s': {"holes": 20, "edge": 12, "scale": 0.78}, 'b': H, 'd': H},
    shifts={1: [[120, 35, 178, 1.0, 1.0]], 2: [[220, 30, 178, 1.0, 1.0]]},
    edits=[ramp([[0, 1], [0, 2]], [0, 0, 48, 44], {"hue": [160, 200], "smin": 0.3}, [[0, 0]], {"hue": [20, 55], "smin": 0.45, "vmin": 0.3},
                "the second front cell's teal helmet -> the first's bronze helmet"),
           ramp(R1, [0, 0, 48, 44], {"smax": 0.25, "vmin": 0.3}, R0, {"hue": [20, 55], "smin": 0.45, "vmin": 0.3},
                "the back strip's grey helmet -> the front's bronze helmet"),
           ramp(R2, [0, 0, 48, 40], {"hue": [160, 200], "smin": 0.3}, R0, {"hue": [20, 55], "smin": 0.45, "vmin": 0.3},
                "the side strip's cap -> the front's bronze helmet"),
           {"op": "erase", "cell": [2, 0], "rects": [[0, 0, 24, 24]], "why": "the pickaxe head over the side stand (the steps carry none)"}])
C['dw_smith'] = spec({'s': ('dw_smith_s50_1', 3), 'b': ('dw_smith_b65_1', 1)},
    [S('s', 0, (1, 2, 1), (0, 0, 1)), S('b'), S('s', 2, (0, 0, 0))], cut={'s': H, 'b': dict(H, scale=SB)},
    shifts={1: [[110, 40, 120, 0.45, 0.8]]},
    edits=[ramp(R1, [0, 0, 48, 46], {"hue": [60, 180], "smin": 0.12}, R0, {"hue": [10, 35], "smin": 0.25, "smax": 0.65, "vmin": 0.45},
                "the back strip's cap -> the front's bald head")])
C['dw_elder'] = spec({'s': ('dw_elder_s50_1', 3), 'd': ('dw_elder_d50_1', 1)},
    [S('s'), X(['s', 5, False], ['s', 5, False], ['s', 5, True]), S('d', 0, (0, 2, 0))], cut={'s': H, 'd': H})
C['dw_guard'] = spec({'s': ('dw_guard_s50_1', 3), 'b': ('dw_guard_b65_1', 1)},
    [X(['s', 1, False], ['s', 2, False], ['s', 5, False]), S('b'), S('s', 2, (0, 2, 0))],
    cut={'s': H, 'b': dict(H, scale=SB)}, shifts={1: [[120, 35, 220, 1.0, 0.9]]},
    edits=[ramp(R1, [0, 0, 48, 46], {"hue": [60, 250], "smin": 0.2}, R0, {"hue": [20, 45], "smin": 0.5},
                "the back strip's blue hood -> the front's bronze helm", "nearest"),
           ramp(R2, [0, 0, 48, 37], {"hue": [5, 40], "smin": 0.45, "vmin": 0.3}, R0, {"hue": [30, 48], "smin": 0.45}, 
                "the side row's orange cap -> the front's bronze helm")])
C['dw_woman'] = spec({'s': ('dw_woman2_s50_1', 3), 'b': ('dw_woman2_b50_2', 1), 'd': ('dw_woman2_d60_1', 1)},
    [S('s', 1, (0, 1, 1), (0, 0, 1)), S('b', 0, (1, 2, 2), (0, 0, 1)), S('d')], cut={'s': H, 'b': {"tol": 110, "holes": 70}, 'd': H},
    edits=[{"op": "erase", "cell": [1, 1], "rects": [[34, 88, 48, 96]], "why": "a speck of the render's floor beside the back step's foot"},
           {"op": "erase", "cell": [1, 2], "rects": [[0, 88, 14, 96]], "why": "the same speck, mirrored"}])
import copy
C['dw_child'] = copy.deepcopy(C['dw_woman'])
C['dw_child']['scale'] = 0.75
for k in C['dw_child']['cut']: C['dw_child']['cut'][k]['scale'] = 0.75
C['dw_child']['edits'] = []
C['dw_trader'] = spec({'s': ('dw_trader_s50_1', 3), 'b': ('dw_trader_b50_1', 1)},
    [S('s'), S('b'), S('s', 2, (0, 2, 0))], cut={'s': H, 'b': H})
C['dw_foreman'] = spec({'s': ('dw_foreman_s50_1', 3), 'b': ('dw_foreman_b65_1', 1)},
    [S('s'), S('b'), S('s', 2)], cut={'s': H, 'b': dict(H, scale=SB)}, shifts={1: [[110, 40, 30, 0.75, 0.75]]},
    edits=[ramp(R1, [0, 0, 48, 46], {"hue": [60, 180], "smin": 0.3}, R0, {"hue": [25, 50], "smin": 0.4, "vmax": 0.8},
                "the back strip's cap -> the front's tan hat"),
           ramp([[1, 0], [1, 1], [1, 2]], [0, 30, 48, 44], {"hue": [30, 55], "smin": 0.55}, R0, {"hue": [25, 45], "smin": 0.3, "vmax": 0.75},
                "the yellow lumps at the back strip's hat brim -> the hat's browns", "nearest"),
           ramp([[1, 0], [1, 1], [1, 2]], [0, 48, 12, 78], {"hue": [30, 55], "smin": 0.55}, R0, {"hue": [5, 30], "smin": 0.15, "smax": 0.55, "vmin": 0.7},
                "the back strip's yellow left hand -> the front's skin", "nearest"),
           ramp([[1, 0], [1, 1], [1, 2]], [36, 48, 48, 78], {"hue": [30, 55], "smin": 0.55}, R0, {"hue": [5, 30], "smin": 0.15, "smax": 0.55, "vmin": 0.7},
                "the back strip's yellow right hand -> the front's skin", "nearest"),
           ramp([[1, 0], [1, 1], [1, 2]], [4, 46, 44, 76], {"hue": [35, 100], "smin": 0.15}, R0, {"hue": [15, 35], "smin": 0.45, "vmax": 0.75},
                "the back strip's olive tunic -> the front's brown leather vest")])
if __name__ == '__main__':
    page(sys.argv[1], [block(k + '_c2', '', v) for k, v in C.items() if len(sys.argv) < 3 or k in sys.argv[2:]])
