"""Decode the NES original's overworld map + tile properties from Disch's disassembly (scratch analysis only)."""
import re, json, sys
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # this folder: the sibling modules (python3 -I leaves it off sys.path)
from stepsenv import WORK   # the work folder under $TF_WIP_DIR (was a fixed folder under /tmp), the game repo's files
SRC = WORK + 'origsrc/'

def bank01():
    data = bytearray(open(SRC + 'bank_01_data.bin', 'rb').read())
    for line in open(SRC + 'bank_01.asm'):
        if line.startswith('MinimapDecompress'):
            break
        m = re.match(r'\s*\.BYTE\s+(.*)', line)
        if m:
            for tok in m.group(1).split(';')[0].split(','):
                tok = tok.strip()
                if tok:
                    data.append(int(tok[1:], 16) if tok.startswith('$') else int(tok))
    return bytes(data)

def decompress(buf, off, limit=None):
    out = []
    i = off
    while True:
        b = buf[i]
        if b == 0xFF:
            break
        if b < 0x80:
            out.append(b); i += 1
        else:
            n = buf[i + 1] or 256
            out.extend([b & 0x7F] * n); i += 2
        if limit and len(out) >= limit:
            break
    return out

def ow_map():
    b = bank01()
    rows = []
    for y in range(256):
        p = b[2 * y] | (b[2 * y + 1] << 8)
        row = decompress(b, p - 0x8000)
        assert len(row) == 256, (y, len(row))
        rows.append(row)
    return rows

def ow_props():
    b0 = open(SRC + 'bank_00.dat', 'rb').read()
    return [(b0[2 * t], b0[2 * t + 1]) for t in range(128)]

if __name__ == '__main__':
    rows = ow_map()
    props = ow_props()
    json.dump({'rows': rows, 'props': props}, open(WORK + 'orig_ow.json', 'w'))
    from collections import Counter
    c = Counter(t for r in rows for t in r)
    for t, n in sorted(c.items()):
        p0, p1 = props[t]
        print(f'tile {t:3d} n={n:6d} p0={p0:08b} p1={p1:08b}')
