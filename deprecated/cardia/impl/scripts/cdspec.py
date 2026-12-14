def S(alias, row=0, cols=(0, 1, 2), mir=(0, 0, 0)):
    return [[alias, row * 3 + c, bool(m)] for c, m in zip(cols, mir)]
H20 = {"holes": 20}
CANDS = {
 "bahamut": {"renders": {"s40_3": ["bahamut_s40_3", "bd8d05db134ff540b20206b1", 3],
                         "b45_4": ["bahamut_b45_4", "687fbf0e7a10bd0e3ab408cf", 1],
                         "d45_5": ["bahamut_d45_5", "b6802686452b042b96c4a989", 1]},
             "cut": {"s40_3": {"tol": 30, "holes": 36, "edge": 12}, "b45_4": H20, "d45_5": {"tol": 30, "holes": 36}},
             "cells": [S("s40_3"), S("b45_4", 0, (0, 1, 1), (0, 0, 1)), S("d45_5")]},
 "dragon_sage": {"renders": {"s40_2": ["dragon_sage_s40_2", "5e8241a33cf2fa7bc11f5e56", 3],
                             "b45_5": ["dragon_sage_b45_5", "e4da3f9f4d2087469c6d5016", 1]},
                 "cut": {"s40_2": H20, "b45_5": H20},
                 "cells": [S("s40_2"), S("b45_5"), S("s40_2", 2)],
                 "shifts": {0: [[115, 40, 215, 0.22, 1.25]], 1: [[115, 40, 215, 0.22, 1.25]], 2: [[115, 40, 215, 0.22, 1.25]]}},
 "dragon_matron": {"renders": {"s40_3": ["dragon_matron_s40_3", "7f2c8d621605da997c58474e", 3],
                               "b45_4": ["dragon_matron_b45_4", "4154175ed4a0ce1877874d89", 1],
                               "d45_5": ["dragon_matron_d45_5", "434c304a77dbc40287b5fb8b", 1]},
                   "cut": {"s40_3": {"tol": 30, "holes": 36, "edge": 12}, "b45_4": H20, "d45_5": H20},
                   "cells": [S("s40_3"), S("b45_4"), S("d45_5")],
                   "shifts": {0: [[115, 40, 24, 1.25, 1.55]]},
                   "edits": [{"op": "ramp", "cells": [[2, 0]], "rect": [0, 40, 48, 96],
                              "match": {"hue": [10, 45], "smax": 0.75, "vmax": 0.55},
                              "to": {"cells": [[2, 1]], "hue": [15, 40], "smin": 0.6}, "mode": "rank",
                              "why": "the side stand's brown dress -> the orange dress of the other frames"}]},
 "dragon_hatchling": {"renders": {"s50_1": ["dragon_hatchling_s50_1", "e731806e172fdd2d009aa369", 3],
                                  "b45_4": ["dragon_hatchling_b45_4", "6ff7d0c7a1d91f60ebe6db0c", 1]},
                      "cut": {"s50_1": H20, "b45_4": H20}, "scale": 0.7,
                      "cells": [S("s50_1"), S("b45_4"), S("s50_1", 2)]},
}
