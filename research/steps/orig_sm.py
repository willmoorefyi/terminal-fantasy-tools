"""Decode the NES original's standard maps from Disch's disassembly banks (scratch analysis only, nothing is committed)."""
import json, sys
from collections import deque
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # this folder: the sibling modules (python3 -I leaves it off sys.path)
from stepsenv import WORK   # the work folder under $TF_WIP_DIR (was a fixed folder under /tmp), the game repo's files
from orig_ow import decompress
SRC = WORK + 'origsrc/'
B0 = open(SRC + 'bank_00.dat', 'rb').read()
SMB = b''.join(open(SRC + f'bank_0{i}.dat', 'rb').read() for i in (4, 5, 6, 7))
RATES = open(SRC + '0B_8C00_mapencounterrates.bin', 'rb').read()
NAMES = """ConeriaTown Pravoka Elfland Melmond CrescentLake Gaia Onrac Lefein ConeriaCastle1F ElflandCastle NorthwestCastle
CastleOrdeals1F TempleOfFiends EarthCaveB1 GurguVolcanoB1 IceCaveB1 Cardia BahamutCaveB1 Waterfall DwarfCave MatoyasCave
SardasCave MarshCaveB1 MirageTower1F ConeriaCastle2F CastleOrdeals2F CastleOrdeals3F MarshCaveB2 MarshCaveB3 EarthCaveB2
EarthCaveB3 EarthCaveB4 EarthCaveB5 GurguVolcanoB2 GurguVolcanoB3 GurguVolcanoB4 GurguVolcanoB5 IceCaveB2 IceCaveB3
BahamutCaveB2 MirageTower2F MirageTower3F SeaShrineB5 SeaShrineB4 SeaShrineB3 SeaShrineB2 SeaShrineB1 SkyPalace1F
SkyPalace2F SkyPalace3F SkyPalace4F SkyPalace5F ToFR1F ToFR2F ToFR3F ToFREarth ToFRFire ToFRWater ToFRAir ToFRChaos
TitansTunnel""".split()

def sm(mid):
    lo, hi = SMB[2 * mid], SMB[2 * mid + 1]
    off = ((hi & 0xC0) >> 6) * 0x4000 + (((hi & 0x3F) << 8) | lo)
    t = decompress(SMB, off, limit=4096)
    assert len(t) >= 4096, (mid, len(t))
    return [t[y * 64:(y + 1) * 64] for y in range(64)]

def tileset(mid):
    return B0[0x2CC0 + mid]

def props(ts):
    base = 0x0800 + ts * 256
    return [(B0[base + 2 * t], B0[base + 2 * t + 1]) for t in range(128)]

NORM = [(B0[0x2D00 + i], B0[0x2D40 + i], B0[0x2D80 + i]) for i in range(64)]
ENTR = [(B0[0x2C00 + i], B0[0x2C20 + i], B0[0x2C40 + i]) for i in range(32)]
# entr x/y as stored are scroll values? (destination). Disch: lut_EntrTele_X etc are the standard-map destination.

def objects(mid):
    base = 0x3400 + mid * 0x30
    out = []
    for i in range(16):
        oid, x, y = B0[base + 3 * i], B0[base + 3 * i + 1], B0[base + 3 * i + 2]
        if oid:
            out.append((oid, x & 0x3F, y & 0x3F))
    return out

def analyse(mid):
    m = sm(mid)
    pr = props(tileset(mid))
    walk = set(); battle = set(); chests = []; tele = []; spiked = set()
    for y in range(64):
        for x in range(64):
            p0, p1 = pr[m[y][x]]
            spec = p0 & 0x1E
            if p0 & 0xC0:
                kind = {0xC0: 'exit', 0x80: 'norm', 0x40: 'warp'}[p0 & 0xC0]
                dest = NORM[p1 & 0x3F] if kind == 'norm' else None
                tele.append({'x': x, 'y': y, 'kind': kind, 'to': NAMES[dest[2]] if dest else None,
                             'toxy': [dest[0], dest[1]] if dest else None})
            if spec == 0x08:
                chests.append((x, y)); continue
            if (p0 & 0x1F) == 0x01:   # NOMOVE only blocks when no special bits are set (CanPlayerMoveSM)
                continue
            walk.add((x, y))
            if spec == 0x0A:
                (battle if p1 & 0x80 else spiked).add((x, y))
    return {'id': mid, 'name': NAMES[mid], 'rate': RATES[mid + 1], 'walk': walk, 'battle': battle, 'spiked': spiked,
            'chests': chests, 'tele': tele, 'objects': objects(mid), 'tiles': m}

if __name__ == '__main__':
    for mid in range(61):
        a = analyse(mid)
        print(f"{mid:2} {a['name']:16} rate {a['rate']:2} walk {len(a['walk']):4} battle {len(a['battle']):4} "
              f"spiked {len(a['spiked']):2} chests {len(a['chests']):2} tele {[(t['kind'], t['to']) for t in a['tele']]}")
