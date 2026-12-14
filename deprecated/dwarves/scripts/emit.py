import sys, json; sys.path.insert(0, '/tmp/dw')
from c2 import C
NAMES = {'dw_miner': 'dwarf_miner', 'dw_smith': 'dwarf_smith', 'dw_elder': 'dwarf_elder', 'dw_guard': 'dwarf_guard',
         'dw_woman': 'dwarf_woman', 'dw_child': 'dwarf_child', 'dw_trader': 'dwarf_trader', 'dw_foreman': 'dwarf_nerrick'}
NOTES = {
 'dw_miner': "DW dwarf_miner: front s50_3 row 1 (dw_miner guide: villager squashed to a dwarf's build + beard hint, 0.5, seed 3; cut at 0.78 so its larger front matches the strips), its second / third front cell's teal helmet ramped to the first's bronze; back strip b50_3 cells 1, 2 + 2 mirrored (green shirt shifted to teal, grey helmet ramped to bronze); side strip d50_3 (blue shifted to teal, the cap ramped to bronze, the pickaxe head over the stand erased)",
 'dw_smith': "DW dwarf_smith (Smyth): front s50_1 cells 1, 2 + 1 mirrored (dw_smith guide: master squashed + beard hint, 0.5, seed 1; cell 0 holds a spear); back strip b65_1 (strength 0.65 keeps the stocky build; its green desaturated to the apron's grey-green, the cap ramped to the bald head's skin); side cell 6 for all three (the steps change the apron colour; Smyth does not walk)",
 'dw_elder': "DW dwarf_elder: front s50_1 row 0 (dw_elder guide: old_man squashed, 0.5, seed 1; white beard, royal-blue robe); back = the same render's true back cell 5 (stand, stand, mirrored: the elder does not walk); side strip d50_1 cells 0, 2, 0 (cell 1 holds a sword)",
 'dw_guard': "DW dwarf_guard: front s50_1 cells 1, 2, 5 (dw_guard guide: guard squashed + beard hint, 0.5, seed 1; cells 0 and 7 hold a spear); back strip b65_1 (0.65, the stocky build; green shifted to the blue tunic, the hood's top ramped to the front's bronze helm: a helm over a blue coif); side s50_1 row 2 cells 0, 2, 0 (its orange cap ramped to bronze)",
 'dw_woman': "DW dwarf_woman: front s50_1 row 1 cells 0, 1 + 1 mirrored (dw_woman2 guide: villager_f squashed, 0.5, seed 1; copper plaits, green dress, brown apron); back strip woman2 b50_2 cells 1, 2 + 2 mirrored (flood tol 110 cuts its grey floor strip; two floor specks erased); side strip d60_1 (0.6, seed 1)",
 'dw_child': "DW dwarf_child: dwarf_woman's renders and cells cut at 0.75 scale (about 54 px, the fairy's rule), a dwarf girl",
 'dw_trader': "DW dwarf_trader: front s50_1 row 0 (dw_trader guide: merchant squashed, 0.5, seed 1; green felt cap, moss coat, backpack); back strip b50_1; side s50_1 row 2 cells 0, 2, 0 (cell 1 holds a spear)",
 'dw_foreman': "DW dwarf_nerrick (Nerrick, the canal foreman): front s50_1 row 0 and side row 2 (dw_foreman guide: farmer squashed + beard hint, 0.5, seed 1; wide-brimmed hat, leather vest, white sleeves); back strip b65_1 (0.65, the stocky build; its green shifted to brown, then the cap ramped to the hat's tan, the brim lumps to the hat's browns, the hands to skin, the tunic to the vest's brown)",
}
print('DW_SPEC = {')
for k, v in C.items():
    print(f'    "{NAMES[k]}": {{')
    for kk, vv in v.items():
        import pprint
        body = pprint.pformat(vv, width=116 - 12 - len(kk), compact=True, sort_dicts=False)
        body = body.replace('\n', '\n' + ' ' * (12 + len(kk)))
        print(f'        "{kk}": {body},')
    print(f'        "approved": "2026-11-22",')
    import textwrap
    parts = textwrap.wrap(NOTES[k], 100, drop_whitespace=False)
    print('        "note": (' + '\n                 '.join(json.dumps(p) for p in parts) + ')},')
print('}')
