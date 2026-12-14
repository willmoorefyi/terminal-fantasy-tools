"""CD-N guides: the approved AR-N2 dragon-kin field sheets x6 on white (full 864x1728, up row, side row)."""
from PIL import Image
A = '/Users/wlmmoor/personal/ff-game/assets-src/gen/approved/'
for cid in ('dragon_guard', 'dragon_elder', 'dragon_youth'):
    im = Image.open(f'{A}{cid}/field.png').convert('RGBA')
    w = Image.new('RGBA', im.size, (255, 255, 255, 255)); w.alpha_composite(im)
    big = w.convert('RGB').resize((864, 1728), Image.NEAREST)
    big.save(f'/tmp/cd/npc/guides/{cid}.png')
    big.crop((0, 576, 864, 1152)).save(f'/tmp/cd/npc/guides/{cid}_up.png')
    big.crop((0, 1152, 864, 1728)).save(f'/tmp/cd/npc/guides/{cid}_side.png')
print('ok')
