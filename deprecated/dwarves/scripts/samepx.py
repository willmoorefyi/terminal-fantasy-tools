import subprocess, io, sys
from PIL import Image; import numpy as np
fs = subprocess.run(['git', 'diff', '--name-only', '--', 'assets/maps/ai'], capture_output=True, text=True).stdout.split()
same = []
for f in fs:
    if not f.endswith('.png'): continue
    old = Image.open(io.BytesIO(subprocess.run(['git', 'show', 'HEAD:' + f], capture_output=True).stdout)).convert('RGBA')
    new = Image.open(f).convert('RGBA')
    if old.size == new.size and np.array_equal(np.asarray(old), np.asarray(new)): same.append(f)
    else: print('DIFFERS', f)
print(len(same), 'pixel-identical')
if same and '--restore' in sys.argv: subprocess.run(['git', 'checkout', 'HEAD', '--'] + same, check=True)
