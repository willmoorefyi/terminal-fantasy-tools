"""NW concept sketch (scratch, not repo code): a 256x256 natural world in the classic arrangement.
Control polygons are coarse shapes in classic-reference pixels (ref image ~4 px per classic tile), mapped by
T(p) = C + s * (p/4 - c0). Coasts: domain-warped polygon distance + fbm. Elevation: coast distance + ridge lines.
Rivers: priority-flood + D8 flow accumulation. Biomes: rain shadow (west wind) + latitude + climate hints."""
import heapq, sys
import numpy as np
from PIL import Image, ImageDraw

N = 256; S = 0.86; C = 128.0; C0 = (127.0, 118.0)
def T(p): return (C + S * (p[0] / 4 - C0[0]), C + S * (p[1] / 4 - C0[1]))

def vnoise(cell, seed):
    r = np.random.default_rng(seed); g = r.random((int(N / cell) + 3, int(N / cell) + 3))
    yy, xx = np.mgrid[0:N, 0:N].astype(float); fy, fx = (yy + .5) / cell, (xx + .5) / cell
    y0, x0 = fy.astype(int), fx.astype(int); ty, tx = fy - y0, fx - x0
    ty, tx = ty * ty * (3 - 2 * ty), tx * tx * (3 - 2 * tx)
    a, b, c, d = g[y0, x0], g[y0, x0 + 1], g[y0 + 1, x0], g[y0 + 1, x0 + 1]
    return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty
def fbm(seed, cells=(40, 20, 10, 5, 2.5), gain=0.55):
    out, amp, tot = 0, 1.0, 0
    for i, c in enumerate(cells):
        out = out + amp * vnoise(c, seed + i); tot += amp; amp *= gain
    return out / tot - 0.5

YY, XX = np.mgrid[0:N, 0:N].astype(float)
WX, WY = XX + 14 * fbm(11, cells=(48, 24, 12)), YY + 14 * fbm(12, cells=(48, 24, 12))           # domain warp: coasts bend at continent scale too

def sdist(poly, px=None, py=None):
    px = WX + .5 if px is None else px; py = WY + .5 if py is None else py
    best = np.full((N, N), np.inf); inside = np.zeros((N, N), bool)
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % len(poly)]
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((px - x0) * dx + (py - y0) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
        best = np.minimum(best, np.hypot(px - (x0 + t * dx), py - (y0 + t * dy)))
        if y0 != y1: inside ^= ((y0 > py) != (y1 > py)) & (px < x0 + (py - y0) * dx / dy)
    return np.where(inside, best, -best)
def pline(pts):
    best = np.full((N, N), np.inf); px, py = XX + .5, YY + .5
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((px - x0) * dx + (py - y0) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
        best = np.minimum(best, np.hypot(px - (x0 + t * dx), py - (y0 + t * dy)))
    return best
P = lambda pts: [T(p) for p in pts]

# continents (classic-reference px; coarse shape language only)
LAND = {
 "onrac":   P([(60,40),(180,25),(300,35),(335,110),(300,190),(255,250),(225,320),(120,330),(85,260),(45,200),(35,110)]),
 "citadel": P([(430,160),(455,100),(520,40),(630,18),(720,45),(705,85),(630,70),(560,95),(525,150),(470,180)]),
 "gaia":    P([(640,175),(700,105),(800,62),(900,38),(995,55),(990,130),(945,175),(985,265),(975,400),(935,445),
               (895,350),(860,305),(730,315),(650,262)]),
 "melmond": P([(55,560),(150,525),(235,515),(305,545),(355,585),(335,625),(290,645),(330,700),(375,740),(330,765),
               (255,745),(200,705),(130,745),(40,735),(25,650)]),
 "isthmus": P([(370,470),(430,475),(440,560),(425,640),(410,690),(372,650),(385,560)]),
 "cornelia":P([(430,500),(470,465),(520,420),(600,440),(680,395),(765,385),(820,440),(905,470),(945,530),(925,600),
               (850,585),(790,560),(760,610),(735,560),(690,520),(650,545),(655,625),(615,655),(570,640),(560,585),
               (520,560),(465,545)]),
 "elfland": P([(355,700),(420,690),(480,705),(560,760),(645,770),(705,740),(712,820),(650,872),(560,885),(480,932),
               (375,930),(318,880),(335,785)]),
 "southeast":P([(745,625),(800,600),(860,612),(955,585),(1000,640),(990,760),(1005,880),(925,935),(820,935),
               (760,885),(720,820),(715,700)]),
}
land = np.zeros((N, N), bool); sd_all = np.full((N, N), -1e9)
for k, poly in LAND.items():
    sd_all = np.maximum(sd_all, sdist(poly))
coastn = fbm(21, cells=(24, 12, 6, 3, 1.5), gain=0.6)
detail = fbm(23, cells=(8, 4, 2, 1), gain=0.7)
WX2, WY2 = 4 * fbm(81, cells=(6, 3)), 4 * fbm(82, cells=(6, 3))
sd_all = np.maximum.reduce([sdist(p, WX + WX2 + .5, WY + WY2 + .5) for p in LAND.values()])
field = sd_all + 12 * coastn + 18 * detail * np.clip(1 - np.abs(sd_all) / 14, 0, 1)
land = field > 0
# archipelagos: seeded islets in hint discs (Cardia, the Onrac strait, the outer reefs)
rng = np.random.default_rng(7)
ISLES = [((385, 185), 16, 9), ((330, 150), 10, 4), ((560, 330), 18, 5), ((1010, 470), 10, 4), ((20, 450), 14, 5),
         ((640, 960), 14, 4), ((280, 420), 12, 4)]
for (c, r, n) in ISLES:
    cx, cy = T(c)
    for _ in range(n):
        a, d = rng.random() * 6.283, rng.random() * r
        x, y = cx + d * np.cos(a), cy + d * np.sin(a); rad = 1.5 + rng.random() * 2.5
        land |= np.hypot(XX - x + 3 * coastn, YY - y) < rad
land[:6, :] = land[-6:, :] = False; land[:, :6] = land[:, -6:] = False
# the Aldi stays a sea: carve its basin (classic inner sea) so polygons can't close it by noise
aldi = sdist(P([(455,585),(530,590),(555,660),(605,672),(665,645),(700,620),(705,700),(640,742),(560,738),(462,690),(445,632)]))
land &= ~(aldi + 4 * coastn > 1.5)

# elevation: distance inland + ridges
dist_in = np.where(land, np.minimum(field, 30), 0) / 30
RIDGES = [  # classic-reference px polylines, height, width (cells)
 (P([(250,60),(240,150),(215,230)]), 1.0, 4), (P([(90,280),(150,300),(210,300)]), .7, 3),
 (P([(470,160),(540,80),(650,45)]), 1.1, 4),
 (P([(700,150),(800,110),(930,90)]), .9, 4), (P([(700,290),(840,290),(940,250),(960,380)]), 1.0, 4),
 (P([(150,560),(165,640),(200,700)]), 1.1, 3.5),
 (P([(400,480),(410,560),(400,650)]), 1.0, 3),
 (P([(560,470),(650,430),(720,460),(760,540)]), 1.0, 3.5),
 (P([(800,470),(830,520),(830,580)]), .9, 3),
 (P([(800,640),(880,640),(940,690)]), .8, 3), (P([(740,760),(760,840)]), .9, 3),
 (P([(560,800),(620,830),(690,790)]), .7, 3), (P([(380,760),(400,840)]), .6, 3),
]
ridge = np.zeros((N, N))
rn = 1 - np.abs(2 * (fbm(31, cells=(12, 6, 3)) + .5) - 1)          # ridged noise for crests and spurs
for pts, h, w in RIDGES:
    d = pline(pts); ridge = np.maximum(ridge, h * np.exp(-(d / (w * (0.8 + rn))) ** 2))
elev = np.where(land, 0.25 * dist_in + 0.85 * ridge * (0.75 + 0.5 * rn) + 0.08 * fbm(41), -1)
WALLS = [P([(395,470),(430,490),(480,515)]), P([(700,745),(725,700),(740,640)]), P([(745,630),(770,590),(790,555)])]
for w in WALLS:
    m = pline(w) < 2.6 + 1.2 * rn
    land |= m; elev = np.where(m, np.maximum(elev, 0.8), elev)
mountain = land & (elev > 0.55)

# rivers: priority flood (fill depressions), D8 flow to the sea, accumulation
fill = np.where(land, elev, -1.0).copy(); seen = ~land.copy(); pq = []
for y in range(N):
    for x in range(N):
        if land[y, x] and any(not land[y + dy, x + dx] for dx, dy in ((1,0),(-1,0),(0,1),(0,-1))):
            heapq.heappush(pq, (fill[y, x], y, x)); seen[y, x] = True
order = []; down = {}
while pq:
    e, y, x = heapq.heappop(pq); order.append((y, x))
    for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
        ny, nx = y + dy, x + dx
        if 0 <= nx < N and 0 <= ny < N and not seen[ny, nx]:
            seen[ny, nx] = True; fill[ny, nx] = max(fill[ny, nx], e + 1e-4); down[(ny, nx)] = (y, x)
            heapq.heappush(pq, (fill[ny, nx], ny, nx))
rain = np.clip(0.6 + 0.8 * fbm(51), 0.1, 1.5)
acc = np.where(land, rain, 0.0)
for y, x in reversed(order):
    if (y, x) in down:
        py, px = down[(y, x)]; acc[py, px] += acc[y, x]
river = land & (acc > 55) & ~(elev > 0.75)

# moisture: west wind, rain shadow over ridges, latitude, climate hints
moist = np.zeros((N, N))
for y in range(N):
    m = 1.0
    for x in range(N):
        if not land[y, x]: m = min(1.0, m + 0.1)
        else: m = max(0.0, min(1.0, m - 0.004 - 0.12 * max(elev[y, x] - 0.5, 0) + (0.05 if river[y, x] else 0)))
        moist[y, x] = m
moist = 0.7 * moist + 0.3 * np.clip(1 - np.abs(field) / 20, 0, 1) + 0.15 * fbm(61)
ARID = [((150, 175), 22), ((790, 220), 34), ((880, 880), 18)]
WET = [((420, 890), 20)]
for c, r in ARID:
    cx, cy = T(c); moist -= 0.9 * np.exp(-((XX - cx) ** 2 + (YY - cy) ** 2) / (r * S) ** 2 * 3)
for c, r in WET:
    cx, cy = T(c); moist += 0.8 * np.exp(-((XX - cx) ** 2 + (YY - cy) ** 2) / (r * S) ** 2 * 3)
cold = np.clip((64 - YY - 30 * fbm(71, cells=(32, 16, 8))) / 26, 0, 1)            # the far north: tundra and snow

img = np.zeros((N, N, 3), np.uint8)
deep, shelf = np.array([22, 52, 128]), np.array([44, 96, 170])
sea_d = np.clip(-field / 10, 0, 1)[..., None]
img[:] = (shelf * (1 - sea_d) + deep * sea_d).astype(np.uint8)
def paint(mask, rgb): img[mask] = rgb
paint(land, (96, 156, 72))
paint(land & (moist > 0.62), (44, 104, 52))
paint(land & (moist < 0.24), (214, 192, 132))
wet = sum(np.exp(-((XX - T(c)[0]) ** 2 + (YY - T(c)[1]) ** 2) / (r * S) ** 2 * 3) for c, r in WET)
paint(land & (wet > 0.35) & (elev < 0.3) & ~mountain, (84, 112, 76))   # marsh
paint(land & (cold > 0.4), (150, 164, 140)); paint(land & (cold > 0.8) & (moist > 0.3), (226, 232, 238))
paint(mountain, (128, 116, 104)); paint(land & (elev > 0.85), (196, 190, 184))
paint(river, (64, 128, 208))
big = Image.fromarray(img).resize((N * 4, N * 4), Image.NEAREST)
d = ImageDraw.Draw(big)
SITES = {"Waterfall": (220,73), "Caravan": (108,185), "Onrac": (250,190), "Sea Shrine": (272,232), "Cardia": (385,182),
 "Citadel": (522,135), "Gaia": (890,70), "Mirage": (780,187), "Lufenia": (942,355), "Matoya": (677,425),
 "Temple": (518,452), "Pravoka": (842,560), "Cornelia": (610,602), "Melmond": (330,598), "Dwarves": (402,577),
 "Giant": (122,658), "Sarda": (122,717), "Earth Cave": (265,703), "W. Keep": (413,697), "Ice": (790,690),
 "Gurgu": (757,773), "Crescent": (881,828), "Elfheim": (546,845), "Marsh": (408,905), "Hull": (866,904)}
for name, p in SITES.items():
    x, y = T(p); x, y = x * 4, y * 4
    d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(170, 20, 20), outline=(255, 255, 255))
    d.text((x + 7, y - 6), name, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
for i in range(0, N + 1, 16):
    d.line([(i * 4, 0), (i * 4, N * 4)], fill=(255, 255, 255, 40)); d.line([(0, i * 4), (N * 4, i * 4)], fill=(255, 255, 255, 40))
big.save(sys.argv[1])
print("land", int(land.sum()), "mountain", int(mountain.sum()), "river", int(river.sum()))
for name, p in SITES.items():
    x, y = T(p); print(f"{name:11s} ({x:5.1f}, {y:5.1f})", "land" if land[int(y), int(x)] else "SEA")
