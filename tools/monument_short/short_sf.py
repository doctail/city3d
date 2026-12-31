"""Short "il monumento si costruisce" per San Francisco, sulla geografia vera (data_sanfrancisco).
Stesso formato di short.py (8 s, verticale 1080x1920, loop, anno in alto), ma con costa, rilievo,
edifici e strade dei dati veri e modelli dedicati.
  python tools/monument_short/short_sf.py <golden|transamerica|palace|alcatraz> [--test] [--out cartella]
"""
import argparse, json, math, os, random, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, 'data_sanfrancisco')
FPS, NO, CO = 24, 192, 18

ap = argparse.ArgumentParser()
ap.add_argument('monument', choices=['golden', 'transamerica', 'palace', 'alcatraz'])
ap.add_argument('--test', action='store_true')
ap.add_argument('--frames', help='solo questi fotogrammi, es. 1,100 (per prove)')
ap.add_argument('--out')
ap.add_argument('--samples', type=int, default=10)
A = ap.parse_args()
M = A.monument

import numpy as np
import bpy
from shapely.geometry import Polygon, Point, box as SBox
from shapely.ops import unary_union
from shapely.prepared import prep
random.seed(7)


def xy(la, lo): return ((lo + 122.4194) * math.cos(math.radians(37.7749)) * 111320, (la - 37.7749) * 110540)


# ---------------------------------------------------------------- inquadratura e tempo per soggetto
CFG = {
    # title, chiavi (u, anno), bersaglio, azimut camera (0=est, 90=nord), distanza, quota camera, giro iniziale
    'golden': dict(title='GOLDEN GATE BRIDGE', keys=[(0, 1933.0), (.84, 1937.4), (1, 1937.4)],
                   tg=(-5100, 4980, 80), az=108, dist=1400, z=300, sweep=34),
    'transamerica': dict(title='TRANSAMERICA PYRAMID', keys=[(0, 1969.0), (.06, 1969.9), (.84, 1972.8), (1, 1972.8)],
                         tg=(1461, 2244, 130), az=112, dist=540, z=255, sweep=55),
    'palace': dict(title='PALACE OF FINE ARTS',
                   keys=[(0, 1913.9), (.34, 1915.3), (.41, 1915.3), (.49, 1963.9), (.56, 1964.4), (.80, 1968.0), (.88, 1974.9), (1, 1974.9)],
                   tg=(-2545, 3100, 20), az=2, dist=212, z=58, sweep=44),
    'alcatraz': dict(title='ALCATRAZ ISLAND',
                     keys=[(0, 1852.8), (.34, 1860.0), (.40, 1860.0), (.47, 1908.8), (.74, 1912.3), (.78, 1913.0), (.83, 1939.6), (.87, 1941.0), (1, 1941.0)],
                     tg=(-305, 5745, 34), az=92, dist=710, z=250, sweep=55),
}[M]
YEND = CFG['keys'][-1][1]
YSTART = CFG['keys'][0][1]


def year_u(u):
    k = CFG['keys']
    for (u0, y0), (u1, y1) in zip(k, k[1:]):
        if u <= u1: return y0 + (y1 - y0) * (u - u0) / (u1 - u0)
    return k[-1][1]


# ---------------------------------------------------------------- dati veri
_z = np.load(DATA + '/dem.npz'); DEM = _z['D']; GX0, GY0, GC = float(_z['x0']), float(_z['y0']), float(_z['cell'])


def dem(x, y):
    fx = min(max((x - GX0) / GC, 0), DEM.shape[1] - 1.001); fy = min(max((y - GY0) / GC, 0), DEM.shape[0] - 1.001)
    i, j = int(fx), int(fy); tx, ty = fx - i, fy - j
    return float(DEM[j, i] * (1 - tx) * (1 - ty) + DEM[j, i + 1] * tx * (1 - ty) + DEM[j + 1, i] * (1 - tx) * ty + DEM[j + 1, i + 1] * tx * ty)


LAND = unary_union([Polygon(r['ext'], r.get('holes', [])).buffer(0) for r in json.load(open(DATA + '/land.json'))]).intersection(SBox(-16000, -9000, 9000, 16000))
ALC = next(g for g in getattr(LAND, 'geoms', [LAND]) if g.distance(Point(xy(37.8267, -122.423))) < 300)
MAIN = LAND.difference(ALC.buffer(5))
if M == 'palace':                                      # laguna davanti alla rotonda (sagoma disegnata a mano)
    LAGOON = Polygon([(-2522, 3035), (-2497, 2990), (-2455, 2972), (-2425, 3000), (-2432, 3060), (-2412, 3110), (-2420, 3170), (-2452, 3225),
                      (-2492, 3232), (-2505, 3190), (-2492, 3165), (-2516, 3130), (-2529, 3098), (-2516, 3068)]).buffer(6).buffer(-6)
    MAIN = MAIN.difference(LAGOON)
PMAIN = prep(MAIN)
PARKS = prep(unary_union([Polygon(r).buffer(0) for r in json.load(open(DATA + '/parks.json')) if len(r) > 2]))


def ground(x, y): return max(2.2, dem(x, y))


# quota dello spiazzo del monumento
G0 = {'golden': 0, 'transamerica': ground(1461, 2244), 'palace': 3.0, 'alcatraz': 0}[M]

CAM_AZ = math.radians(CFG['az'])
TG = CFG['tg']
CAM0 = (TG[0] + CFG['dist'] * math.cos(CAM_AZ), TG[1] + CFG['dist'] * math.sin(CAM_AZ))


def in_view(x, y, margin=0.0):
    """dentro il ventaglio visibile dalla camera (con margine per il giro iniziale)."""
    fx, fy = -math.cos(CAM_AZ), -math.sin(CAM_AZ)
    dx, dy = x - TG[0], y - TG[1]
    d = dx * fx + dy * fy; s = abs(-dx * fy + dy * fx)
    return d > -CFG['dist'] * 1.6 and d < 10500 and s < CFG['dist'] * .9 + 350 + margin + max(0, d) * .62


# ---------------------------------------------------------------- raccolta geometria: (acceso, spento, colore) -> mesh
B = {}


def q_(y):
    return None if y is None else round(y * 40) / 40.0


def face(c, pts, on=None, off=None):
    g = B.setdefault((q_(on), q_(off), c), ([], []))
    n = len(g[0]); g[0].extend(pts); g[1].append(tuple(range(n, n + len(pts))))


def ccw(r):
    a = sum(r[i - 1][0] * r[i][1] - r[i][0] * r[i - 1][1] for i in range(len(r)))
    return r if a > 0 else r[::-1]


def prism(r, z0, z1, c, on=None, off=None, top=None):
    r = ccw(list(r))
    for p, q in zip(r, r[1:] + r[:1]):
        face(c, [(p[0], p[1], z0), (q[0], q[1], z0), (q[0], q[1], z1), (p[0], p[1], z1)], on, off)
    face(top or c, [(a, b, z1) for a, b in r], on, off)


def rect(cx, cy, hx, hy, ang=0.0):
    ca, sa = math.cos(ang), math.sin(ang)
    return [(cx + a * ca - b * sa, cy + a * sa + b * ca) for a, b in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))]


def box(cx, cy, hx, hy, z0, z1, c, ang=0.0, on=None, off=None, top=None):
    prism(rect(cx, cy, hx, hy, ang), z0, z1, c, on, off, top)


def beam(p0, p1, w, c, on=None, off=None):
    a, b = np.array(p0, float), np.array(p1, float); d = b - a; L = np.linalg.norm(d)
    if L < 1e-3: return
    d /= L
    s = np.cross(d, (0, 0, 1.0)) if abs(d[2]) < .95 else np.cross(d, (1.0, 0, 0))
    s /= np.linalg.norm(s); t = np.cross(s, d); h = w / 2
    ra = [a + s * h + t * h, a - s * h + t * h, a - s * h - t * h, a + s * h - t * h]; rb = [p + (b - a) for p in ra]
    for i in range(4):
        face(c, [tuple(ra[i]), tuple(ra[(i + 1) % 4]), tuple(rb[(i + 1) % 4]), tuple(rb[i])], on, off)
    face(c, [tuple(p) for p in ra[::-1]], on, off); face(c, [tuple(p) for p in rb], on, off)


def circ(cx, cy, r, n=16, a0=0.0): return [(cx + r * math.cos(a0 + i / n * 2 * math.pi), cy + r * math.sin(a0 + i / n * 2 * math.pi)) for i in range(n)]


def frustum(r0, r1, z0, z1, c, on=None, off=None, cap=True):
    for i in range(len(r0)):
        j = (i + 1) % len(r0)
        face(c, [(*r0[i], z0), (*r0[j], z0), (*r1[j], z1), (*r1[i], z1)], on, off)
    if cap: face(c, [(*p, z1) for p in r1], on, off)


def span(a, b, i, n): return a + (b - a) * i / max(1, n)


# ---------------------------------------------------------------- terreno vero
def terrain_col(x, y):
    if M == 'alcatraz' and ALC.distance(Point(x, y)) < 1: return 'rock'
    h = dem(x, y)
    if PARKS.contains(Point(x, y)): return 'park'
    marin = y > 4700 and x < -3000
    presidio = -5300 < x < -2900 and 1900 < y < 4200
    if marin or (y > 6500):
        n_ = math.sin(x * .011 + 2 * math.sin(y * .007)) + math.sin(y * .013 + 1.7 * math.sin(x * .009))
        return 'dry' if n_ > .9 else 'scrub2' if n_ < -.5 else 'scrub'
    if presidio: return 'park'
    if M == 'alcatraz' and (x > 3000 or h > 170): return 'scrub'
    if M == 'golden' and x < -3500 and y < 1800: return 'dry'            # dune della costa ovest
    return 'urban'


def terrain(x0, y0, x1, y1, st, skip=None):
    y = y0
    while y < y1:
        x = x0
        while x < x1:
            if skip and skip[0] <= x < skip[2] and skip[1] <= y < skip[3]: x += st; continue
            if not in_view(x + st / 2, y + st / 2, 2600 if st >= 40 else 600): x += st; continue
            cell = SBox(x, y, x + st, y + st)
            if not PMAIN.intersects(cell): x += st; continue
            if PMAIN.contains(cell):
                polys = [[(x, y), (x + st, y), (x + st, y + st), (x, y + st)]]; edge = False
            else:
                c_ = cell.intersection(MAIN); edge = True
                polys = [ccw(list(p.exterior.coords)[:-1]) for p in getattr(c_, 'geoms', [c_]) if p.geom_type == 'Polygon' and p.area > 2]
            col = terrain_col(x + st / 2, y + st / 2)
            if col == 'urban' and M == 'golden' and x > -3000 and y < 2500 and random.random() < .02: col = 'park2'
            for r in polys:
                face(col, [(a, b, ground(a, b)) for a, b in r])
                if edge:
                    for p, q in zip(r, r[1:] + r[:1]):
                        if not PMAIN.contains(Point((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)):
                            face('rock' if col != 'urban' else 'quay', [(p[0], p[1], -3), (q[0], q[1], -3), (q[0], q[1], ground(*q)), (p[0], p[1], ground(*p))])
            x += st
        y += st


def snap(v, s): return math.floor(v / s) * s


near_st = 8 if M == 'palace' else 20
n0 = (snap(TG[0] - 800, 160), snap(TG[1] - 800, 160)); NEAR = (n0[0], n0[1], n0[0] + 1600, n0[1] + 1600)
if M == 'golden': NEAR = (-6720, 3520, -4160, 6880)
terrain(*NEAR, near_st)
MID = (snap(NEAR[0] - 1920, 160), snap(NEAR[1] - 1920, 160), snap(NEAR[2] + 1920, 160), snap(NEAR[3] + 1920, 160))
terrain(*MID, 40, NEAR)
terrain(MID[0] - 160 * 50, MID[1] - 160 * 50, MID[2] + 160 * 50, MID[3] + 160 * 50, 160, MID)

# isola di Alcatraz (sempre visibile da lontano; in primo piano per il suo Short): maglia fine, scogliere
ax0, ay0, ax1, ay1 = ALC.bounds
PALC = prep(ALC)


def alc_h(x, y):
    d = ALC.exterior.distance(Point(x, y))
    h = max(dem(x, y), min(41.0, 6 + d * .55))          # il DEM a 30 m smussa la roccia: sommita' reale circa 41 m
    return max(2.0, min(h, 2.0 + d * 1.5) + 1.6 * math.sin(x * .11) * math.sin(y * .13))


st = 7
y = snap(ay0, st)
while y < ay1:
    x = snap(ax0, st)
    while x < ax1:
        cell = SBox(x, y, x + st, y + st)
        if PALC.intersects(cell):
            c_ = cell.intersection(ALC)
            for p in getattr(c_, 'geoms', [c_]):
                if p.geom_type != 'Polygon' or p.area < .5: continue
                r = ccw(list(p.exterior.coords)[:-1]); h = alc_h(x + 3, y + 3)
                steep = max(alc_h(a, b) for a, b in r) - min(alc_h(a, b) for a, b in r) > 6
                col = 'rock' if steep or h < 14 else ('scrub2' if math.sin(x * .045 + 1) * math.sin(y * .06) > .35 else 'soil')
                face(col, [(a, b, alc_h(a, b)) for a, b in r])
                for a, b in zip(r, r[1:] + r[:1]):
                    if not PALC.contains(Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)):
                        face('rock', [(a[0], a[1], -3), (b[0], b[1], -3), (b[0], b[1], alc_h(*b)), (a[0], a[1], alc_h(*a))])
        x += st
    y += st
for _ in range(260):                                                        # scogli ai piedi dell'isola
    s = random.random() * ALC.exterior.length; p = ALC.exterior.interpolate(s); k = random.uniform(1.5, 5)
    frustum(circ(p.x, p.y, k, 6, random.random()), circ(p.x + random.uniform(-1, 1), p.y, k * .4, 6, random.random()), -2, random.uniform(.8, 4), 'rock2')

# ---------------------------------------------------------------- citta': edifici e strade veri, per anno
WALLS = ['w1', 'w2', 'w3', 'w4', 'w5']
RC = ['r1', 'r2', 'r3']
exclude = []
if M == 'transamerica': exclude = [Polygon(rect(1461, 2244, 34, 34, math.radians(9)))]
if M == 'palace':
    exclude = [Polygon([(-2660, 2945), (-2500, 2945), (-2500, 3240), (-2660, 3240)])]
if M == 'golden': exclude = [Polygon(rect(-4935, 3957, 60, 60))]
EXC = prep(unary_union(exclude)) if exclude else None
nb = 0
for b in json.load(open(DATA + '/buildings.json')) + json.load(open(DATA + '/hist.json')):
    yb, yd = b['y'], b.get('d', 9999)
    if yb > YEND or yd <= YSTART: continue
    r = b['r']
    if len(r) < 3: continue
    mx = sum(p[0] for p in r) / len(r); my = sum(p[1] for p in r) / len(r)
    if not in_view(mx, my): continue
    dt = math.hypot(mx - CAM0[0], my - CAM0[1])
    if dt > 4500 and nb % 2: nb += 1; continue
    if EXC and EXC.intersects(Point(mx, my)): continue
    if not PMAIN.contains(Point(mx, my)): continue
    on = yb if yb > YSTART else None
    off = yd if yd <= YEND else None
    nb += 1
    z0 = ground(mx, my); h = max(3.5, b.get('h', 8)); top = z0 + h
    wc = WALLS[int(abs(mx * 7 + my * 13)) % len(WALLS)]; rc = RC[int(abs(mx * 3 + my)) % len(RC)]
    r = ccw(r)
    near = dt < (1100 if M != 'golden' else 1600)
    for p, q in zip(r, r[1:] + r[:1]):
        face(wc, [(p[0], p[1], z0 - 6), (q[0], q[1], z0 - 6), (q[0], q[1], top), (p[0], p[1], top)], on, off)
        if not near: continue
        dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy)
        if L < 4: continue
        ux, uy = dx / L, dy / L; ox, oy = uy * .12, -ux * .12
        floors = int((h - .6) // 3.3)
        if h > 24:                                        # torri: fasce di finestre
            for j in range(floors):
                zz = z0 + 1.2 + j * 3.3
                face('glass', [(p[0] + ux + ox, p[1] + uy + oy, zz), (q[0] - ux + ox, q[1] - uy + oy, zz), (q[0] - ux + ox, q[1] - uy + oy, zz + 1.7), (p[0] + ux + ox, p[1] + uy + oy, zz + 1.7)], on, off)
            continue
        for i in range(int((L - 1) // 3.2)):
            a = 1.0 + i * 3.2
            for j in range(floors):
                zz = z0 + 1.2 + j * 3.3
                face('lit' if random.random() < .06 else 'glass', [(p[0] + ux * a + ox, p[1] + uy * a + oy, zz), (p[0] + ux * (a + 1.4) + ox, p[1] + uy * (a + 1.4) + oy, zz),
                     (p[0] + ux * (a + 1.4) + ox, p[1] + uy * (a + 1.4) + oy, zz + 1.8), (p[0] + ux * a + ox, p[1] + uy * a + oy, zz + 1.8)], on, off)
    face(rc, [(p[0], p[1], top) for p in r], on, off)
    if near and h < 16 and len(r) <= 10:                  # tetto basso a padiglione
        P_ = Polygon(r)
        if P_.is_valid and 20 < P_.area < 600:
            c = P_.representative_point(); apex = (c.x, c.y, top + 2.2)
            for p, q in zip(r, r[1:] + r[:1]): face('r2', [(p[0], p[1], top + .02), (q[0], q[1], top + .02), apex], on, off)
print('edifici veri', nb, flush=True)

for rd in json.load(open(DATA + '/roads.json')):
    y_ = rd.get('y', 1900)
    if y_ > YEND or rd.get('d', 9999) <= YSTART: continue
    r = rd['r']; mx, my = r[0]
    if not in_view(mx, my) or math.hypot(mx - TG[0], my - TG[1]) > 2600 or not PMAIN.contains(Point(mx, my)): continue
    if EXC and EXC.intersects(Point(mx, my)): continue
    face('rail' if rd.get('rail') else 'road', [(a, b, ground(a, b) + .5) for a, b in ccw(r)], y_ if y_ > YSTART else None, None)


# alberi (parchi, Presidio, Marin): posizioni a caso dentro le aree verdi vere
def tree(x, y, z, k, c='tree', on=None, off=None):
    a = random.random()
    frustum(circ(x, y, k * .5, 5, a), circ(x, y, k, 5, a), z, z + k * .8, c, on, off, False)
    frustum(circ(x, y, k, 5, a), circ(x, y, k * .15, 5, a), z + k * .8, z + k * 2.1, c, on, off)


nt = 0
for _ in range(260000):
    if nt >= (9000 if M != 'alcatraz' else 3000): break
    x = TG[0] + random.uniform(-3200, 3200); y_ = TG[1] + random.uniform(-3200, 3200)
    if not in_view(x, y_) or not PMAIN.contains(Point(x, y_)): continue
    if EXC and EXC.intersects(Point(x, y_)): continue
    presidio = -5300 < x < -2900 and 1900 < y_ < 3900
    marin = y_ > 4700 and x < -3000
    if marin:
        if random.random() > .12: continue
        k = random.uniform(1.5, 3)
    elif PARKS.contains(Point(x, y_)) or (presidio and random.random() < .5): k = random.uniform(2.5, 5)
    else: continue
    nt += 1; tree(x, y_, ground(x, y_) - .5, k, random.choice(['tree', 'tree2']))
print('alberi', nt, flush=True)

LAMPS = []                                              # (x, y, z, watt, colore, anno di accensione)


# ================================================================ GOLDEN GATE
def golden():
    S = np.array((-4992.0, 4343.0)); N = np.array((-5179.0, 5615.0))
    L = float(np.linalg.norm(N - S)); u = (N - S) / L; v = np.array((-u[1], u[0])); ang = math.atan2(u[1], u[0])
    DZ = 75.0

    def P(s, t, z): p = S + u * s + v * t; return (float(p[0]), float(p[1]), z)

    def pbox(s, t, hs, ht, z0, z1, c, on=None, off=None):
        p = S + u * s + v * t; box(float(p[0]), float(p[1]), hs, ht, z0, z1, c, ang, on, off)
    # pile e fender
    for s, y0 in ((L, 1933.15), (0.0, 1933.3)):
        for i in range(3): pbox(s, 0, 17 - i * 2, 29 - i * 2, -4 + i * 5, 1 + i * 5, 'concrete', y0 + i * .2)
        if s == 0.0:                                     # fender ovale della torre sud
            pts = [(S + u * (34 * math.cos(a)) + v * (48 * math.sin(a))) for a in [i / 40 * 2 * math.pi for i in range(40)]]
            for p, q in zip(pts, pts[1:] + pts[:1]):
                beam((p[0], p[1], 2), (q[0], q[1], 2), 6, 'concrete', 1933.6)
    # torri: due gambe a gradoni, controventi a X sotto il piano, quattro traverse sopra
    steps = [(11, 70, 5.4, 4.6), (70, 115, 4.8, 4.2), (115, 155, 4.1, 3.8), (155, 192, 3.5, 3.4), (192, 227, 2.9, 3.0)]
    for s, y0, y1 in ((L, 1933.85, 1934.4), (0.0, 1934.95, 1935.48)):
        yz = lambda z: y0 + (y1 - y0) * z / 227.0
        for z0, z1, hs, ht in steps:
            n = int(math.ceil((z1 - z0) / 8.0))
            for k in range(n):
                a, b = span(z0, z1, k, n), span(z0, z1, k + 1, n)
                for t in (-13.7, 13.7):
                    pbox(s, t, hs, ht, a, b - .15, 'ggate', yz(a))
                    for fs in (-1, 1): pbox(s + fs * (hs + .25), t, .25, ht * .34, a, b, 'ggate2', yz(a))     # costolature
        for z0, z1 in ((14, 40), (42, 66)):
            beam(P(s, -13.7, z0), P(s, 13.7, z1), 2.6, 'ggate', yz(z1)); beam(P(s, 13.7, z0), P(s, -13.7, z1), 2.6, 'ggate', yz(z1))
            pbox(s, 0, 1.6, 10, z1, z1 + 2.5, 'ggate', yz(z1))
        for z, h in ((112, 11), (152, 9), (188, 8), (216, 11)):
            pbox(s, 0, 2.6, 10.8, z, z + h, 'ggate', yz(z + h))
            pbox(s, 0, 2.9, 10.8, z + h * .35, z + h * .65, 'ggate2', yz(z + h))
        for t in (-13.7, 13.7): pbox(s, t, 2.0, 2.0, 227, 231, 'ggate2', y1)
        # derrick in cima, sale con la torre
        for k in range(12):
            a, b = 227 * k / 12, 227 * (k + 1) / 12
            on, off = yz(a), (yz(b) if k < 11 else y1 + .08)
            pbox(s, 0, 3.5, 17, b - 1, b + 2, 'steel', on, off)
            for t in (-9, 9): beam(P(s, t * 1.3, b + 1), P(s + 12, t * 1.7, b + 20), 1.6, 'steel', on, off)
    # ancoraggi e piloni
    south_end, north_end = -345.0, L + 345.0
    for s in (south_end, -455.0):
        gz = ground(*P(s, 0, 0)[:2]) if PMAIN.contains(Point(*P(s, 0, 0)[:2])) else 0
        for t in (-14, 14): pbox(s, t, 8, 5, min(gz, 2) - 3, DZ + 14, 'concrete', 1936.1)
    for s, y_ in ((-640.0, 1933.3),):
        gz = ground(*P(s, 0, 0)[:2])
        pbox(s, 0, 22, 17, min(gz, DZ - 30) - 8, DZ - 12, 'found', 1936.05)
    # arco d'acciaio sopra Fort Point
    pts = []
    for i in range(13):
        s = span(-450, -350, i, 12); z = 20 + 42 * math.sin(math.pi * i / 12)
        pts.append((s, z))
    for t in (-11, 11):
        for (s0, z0), (s1, z1) in zip(pts, pts[1:]): beam(P(s0, t, z0), P(s1, t, z1), 2.4, 'ggate', 1936.3)
        for s, z in pts[1:-1]: beam(P(s, t, z), P(s, t, DZ - 7), 1.2, 'ggate', 1936.45)
    # Fort Point (1861): forte di mattoni sotto l'arco, c'era gia'
    fx, fy = P(-400, 0, 0)[:2]
    for a, b, hx, hy in ((0, -26, 34, 6), (0, 26, 34, 6), (-29, 0, 5, 20), (29, 0, 5, 20)):
        box(fx + a, fy + b, hx, hy, 0, 15, 'brick', 0.0)
        box(fx + a, fy + b, hx + .6, hy + .6, 15, 16, 'concrete', 0.0)

    # cavi principali: si tendono tra 1935.7 e 1936.38; poi i pendini
    def cz(s):
        if 0 <= s <= L: return 80 + (231 - 80) * ((s - L / 2) / (L / 2)) ** 2
        k = (-s if s < 0 else s - L) / 345.0
        return 231 + (DZ - 3 - 231) * k - 22 * 4 * k * (1 - k) * .5
    n = 130
    for t in (-13.7, 13.7):
        for i in range(n):
            s0, s1 = span(south_end, north_end, i, n), span(south_end, north_end, i + 1, n)
            for s_a, s_b in ([(s0, s1)] if not (s0 < 0 < s1 or s0 < L < s1) else [(s0, 0 if s0 < 0 < s1 else L), (0 if s0 < 0 < s1 else L, s1)]):
                beam(P(s_a, t, cz(s_a)), P(s_b, t, cz(s_b)), 2.0, 'ggate', 1935.75 + .6 * (i / n))
        s = south_end + 20
        while s < north_end:
            if min(abs(s), abs(s - L)) > 12 and cz(s) > DZ + 2:
                beam(P(s, t, DZ), P(s, t, cz(s)), .8, 'ggate', 1936.1 + .35 * min(abs(s - L / 2) / (L / 2), 1))
            s += 22
    # impalcato a sbalzo dalle torri
    seg = 22.0; s = -640.0
    while s < north_end + 60:
        d = min(abs(s), abs(s - L))
        on = 1936.45 + .5 * min(1.0, d / (L / 2)) if s > south_end else 1936.2 + .5 * (-(s - south_end)) / 300
        pbox(s + seg / 2, 0, seg / 2, 13.7, DZ - 1.2, DZ, 'deck', on)
        for t in (-13.7, 13.7):
            beam(P(s, t, DZ - 8), P(s + seg, t, DZ - 8), 1.4, 'ggate', on)
            beam(P(s, t, DZ - 8), P(s + seg / 2, t, DZ - 1), 1.0, 'ggate', on); beam(P(s + seg / 2, t, DZ - 1), P(s + seg, t, DZ - 8), 1.0, 'ggate', on)
            beam(P(s, t, DZ - .6), P(s + seg, t, DZ - .6), 1.7, 'ggate', on)
            beam(P(s, t, DZ + 1.3), P(s + seg, t, DZ + 1.3), .5, 'ggate', 1937.15)
            beam(P(s + 5, t * .93, DZ), P(s + 5, t * .93, DZ + 9), .6, 'ggate', 1937.2)
        pbox(s + seg / 2, 0, seg / 2, 9.2, DZ, DZ + .25, 'road', 1937.05 + .25 * min(1.0, d / (L / 2)))
        if s < south_end - 20 and int(s / seg) % 3 == 0:
            p = P(s, 0, 0); gz = ground(p[0], p[1]) if PMAIN.contains(Point(p[0], p[1])) else 0
            if gz < DZ - 10:
                for t in (-11, 11): beam(P(s, t, gz - 2), P(s, t, DZ - 8), 2.2, 'ggate', 1936.1)
        s += seg
    # strada sui due versanti (dal 1937)
    for a, b in (((-640, -1150), 0), ((north_end + 60, north_end + 420), 0)):
        for i in range(24):
            s0, s1 = span(a[0], a[1], i, 24), span(a[0], a[1], i + 1, 24)
            p, q = P(s0, 0, 0), P(s1, 0, 0)
            za = max(ground(*p[:2]) + 1, DZ - 1 - i * 1.4); zb = max(ground(*q[:2]) + 1, DZ - 1 - (i + 1) * 1.4)
            beam((p[0], p[1], za), (q[0], q[1], zb), 16, 'road', 1937.0)


# ================================================================ TRANSAMERICA PYRAMID
def transamerica():
    cx, cy = 1461.0, 2244.0; ang = math.radians(9); ca, sa = math.cos(ang), math.sin(ang); z0 = G0

    def W(a, b): return (cx + a * ca - b * sa, cy + a * sa + b * ca)

    def sq(h): return [W(-h, -h), W(h, -h), W(h, h), W(-h, h)]

    def hw(z): return max(.35, 26.5 * (1 - z / 263.0))
    # piazza, scavo, platea di fondazione
    prism(sq(33), z0 - 8, z0 + .6, 'pave', None)
    prism(sq(29), z0 + .6, z0 + .9, 'soil', 1969.9, 1970.25)
    prism(sq(28), z0 + .9, z0 + 2.2, 'concrete', 1969.97)
    # base: pilastri a triangoli (quattro piani)
    for side in range(4):
        r = sq(1)
        def E(t, z):
            h = hw(z) - .4; a, b = [(t * h, -h), (h, t * h), (-t * h, h), (-h, -t * h)][side]
            p = W(a, b); return (p[0], p[1], z0 + z)
        for i in range(5):
            t0, t1 = -1 + i * .4, -1 + (i + 1) * .4
            beam(E((t0 + t1) / 2, 2), E(t0, 19), 1.9, 'quartz', 1970.1 + i * .02)
            beam(E((t0 + t1) / 2, 2), E(t1, 19), 1.9, 'quartz', 1970.1 + i * .02)
    prism(sq(9), z0 + 2, z0 + 19, 'glass', 1970.2)
    # piani: un anello di quarzo e un nastro di vetro per piano
    ZB, ZT, n = 19.0, 196.0, 46
    fh = (ZT - ZB) / n
    for k in range(n):
        a = ZB + k * fh; y_ = 1970.35 + 1.25 * k / n
        frustum(sq(hw(a) - .5), sq(hw(a + fh * .55) - .5), z0 + a, z0 + a + fh * .55, 'glass', y_, cap=False)
        frustum(sq(hw(a + fh * .55)), sq(hw(a + fh)), z0 + a + fh * .55, z0 + a + fh, 'quartz', y_)
        frustum(sq(hw(a + fh * .55)), sq(hw(a + fh * .55) - .6), z0 + a + fh * .55 - .05, z0 + a + fh * .55, 'quartz', y_, cap=False)
        for i in range(1, 8):                             # montanti
            t = -1 + i * .25
            for side in range(4):
                h0, h1 = hw(a) - .2, hw(a + fh * .55) - .2
                A_ = [(t * h0, -h0), (h0, t * h0), (-t * h0, h0), (-h0, -t * h0)][side]
                B_ = [(t * h1, -h1), (h1, t * h1), (-t * h1, h1), (-h1, -t * h1)][side]
                beam((*W(*A_), z0 + a), (*W(*B_), z0 + a + fh * .55), .35, 'quartz', y_)
    # le due "ali" (ascensori a est, scale a ovest): facce esterne verticali
    ZW = 118.0
    for sgn in (1, -1):
        xo = hw(ZW) + .2
        for k in range(16):
            a, b = span(ZW, 204 if sgn > 0 else 198, k, 16), span(ZW, 204 if sgn > 0 else 198, k + 1, 16)
            y_ = 1970.35 + 1.25 * max(0, (a - ZB) / (ZT - ZB))
            y_ = min(y_, 1971.6)
            r0 = [W(sgn * (hw(a) - 1), -4.2), W(sgn * xo, -3.4), W(sgn * xo, 3.4), W(sgn * (hw(a) - 1), 4.2)]
            r1 = [W(sgn * (hw(b) - 1), -4.2), W(sgn * xo, -3.4), W(sgn * xo, 3.4), W(sgn * (hw(b) - 1), 4.2)]
            if sgn < 0: r0, r1 = r0[::-1], r1[::-1]
            frustum(r0, r1, z0 + a, z0 + b - .3, 'quartz', y_)
    # guglia rivestita di pannelli d'alluminio fino a 260 m
    for k in range(12):
        a, b = span(ZT, 260, k, 12), span(ZT, 260, k + 1, 12)
        frustum(sq(hw(a)), sq(hw(b)), z0 + a, z0 + b - .25, 'alu', 1971.6 + .45 * k / 12)
        frustum(sq(hw(b) - .25), sq(hw(b) - .25), z0 + b - .25, z0 + b, 'glass', 1971.6 + .45 * k / 12, cap=False)
    # gru rampante
    for k in range(20):
        a, b = 10 + k * 11.0, 10 + (k + 1) * 11.0
        on = 1970.3 + 1.6 * k / 20; off = 1970.3 + 1.6 * (k + 1) / 20 if k < 19 else 1972.1
        zz = z0 + b + 14
        beam((*W(3, 3), z0 + 2), (*W(3, 3), zz), 1.3, 'crane', on, off)
        beam((*W(-9, 3), zz), (*W(30, 3), zz), 1.2, 'crane', on, off)
        beam((*W(3, 3), zz + 7), (*W(28, 3), zz), .4, 'crane', on, off); beam((*W(3, 3), zz), (*W(3, 3), zz + 7), .8, 'crane', on, off)
        box(*W(-8, 3), 2, 1.4, zz - 3, zz - .6, 'concrete', ang, on, off)
    # alberi del piccolo parco di redwood a est e auto in sosta prima del cantiere
    for i in range(26):
        p = W(random.uniform(31, 40), random.uniform(-24, 24)); tree(p[0], p[1], z0, random.uniform(2, 3.4), 'tree', 1972.3)
    for i in range(70):
        p = W(random.uniform(-25, 25), random.uniform(-25, 25))
        box(p[0], p[1], 2.3, 1.0, z0 + .6, z0 + 2.0, random.choice(['w1', 'r2', 'brick', 'deck']), ang, 0.0, 1969.9)
    # autostrada dell'Embarcadero (1959-1991)
    for br in json.load(open(DATA + '/bridges.json')):
        r = br['r']; prism(r, 11, 13, 'concrete', 0.0)
    for i in range(20):
        LAMPS.append((*W(*[(31, -30 + i * 6), (-31, -30 + i * 6)][i % 2]), z0 + 3, 500, (1, .66, .36), 1972.3))


# ================================================================ PALACE OF FINE ARTS
def palace():
    cx, cy = -2551.65, 3097.9; z0 = 3.0
    # prato, viali, sponde della laguna
    lag = LAGOON.exterior
    for i in range(int(lag.length / 3.5)):
        p = lag.interpolate(i * 3.5); q = lag.interpolate(i * 3.5 + 3.5)
        beam((p.x, p.y, 3.0), (q.x, q.y, 3.0), 1.2, 'concrete', 0.0)
    for i in range(170):
        p = lag.interpolate(random.random() * lag.length).buffer(random.uniform(5, 17)).exterior.interpolate(random.random() * 60)
        if LAGOON.distance(p) < 3 or p.x < -2535 and 3000 < p.y < 3200 or p.x < -2535: continue
        tree(p.x, p.y, z0 - .3, random.uniform(1.6, 3.6), random.choice(['tree', 'tree2', 'park']), 1915.0 if random.random() < .3 else 0.0)
    box(-2545, 3098, 24, 26, 2.4, 3.3, 'gravel', 0, 0.0)
    # sala espositiva curva (sagoma vera dall'archivio edifici): resta anche nel 1964
    hall = [(-2589, 3230), (-2563, 3197), (-2583, 3176), (-2602, 3141), (-2605, 3091), (-2598, 3064), (-2579, 3034), (-2558, 3014), (-2531, 3000), (-2546, 2960), (-2587, 2982), (-2614, 3008),
            (-2631, 3026), (-2648, 3087), (-2650, 3111), (-2639, 3164), (-2621, 3197), (-2599, 3223)]
    prism(hall, z0, z0 + 6, 'hallw', 1914.05)
    prism(hall, z0 + 6, z0 + 11, 'hallw', 1914.25)
    big = Polygon(hall).buffer(-4)
    prism(list(big.exterior.coords)[:-1], z0 + 11, z0 + 13.5, 'r2', 1914.45)
    inner = Polygon(hall).buffer(-12)
    for g in getattr(inner, 'geoms', [inner]):
        prism(list(g.exterior.coords)[:-1], z0 + 13.5, z0 + 16, 'r1', 1914.55)

    def column(x, y, h, r, on, off, z=z0):
        box(x, y, r * 1.6, r * 1.6, z, z + 1.2, 'stone', 0, on, off)
        frustum(circ(x, y, r, 10), circ(x, y, r * .86, 10), z + 1.2, z + h - 1.6, 'column', on, off)
        frustum(circ(x, y, r * .9, 10), circ(x, y, r * 1.55, 10), z + h - 1.6, z + h, 'stone', on, off)

    def rotunda(y0, y1, off0, dome_c):
        Y = lambda f: y0 + (y1 - y0) * f
        O = lambda f: None if off0 is None else off0 + .3 * (1 - f)     # demolizione dall'alto
        R = 17.5
        for i in range(8):
            a = i / 8 * 2 * math.pi + math.pi / 8
            am = a + math.pi / 8 * 2
            px, py = cx + R * math.cos(a), cy + R * math.sin(a)
            for k in range(5):                                    # pilone
                box(px, py, 2.6, 3.0, z0 + k * 5, z0 + (k + 1) * 5 - .08, 'stone', a, Y(.04 + k * .07), O(.1 + k * .05))
            for s in (-1, 1):                                     # coppia di colonne davanti al pilone
                t = a + s * .085
                column(cx + (R + 4.3) * math.cos(t), cy + (R + 4.3) * math.sin(t), 20, 1.05, Y(.18), O(.2))
            box(cx + (R + 3.4) * math.cos(a), cy + (R + 3.4) * math.sin(a), 2.4, 4.0, z0 + 20, z0 + 23, 'stone', a, Y(.45), O(.45))
            box(cx + (R + 4.2) * math.cos(a), cy + (R + 4.2) * math.sin(a), 1.0, 1.4, z0 + 23, z0 + 26.5, 'column', a, Y(.55), O(.6))
            # arco tra due piloni
            p0 = np.array((cx + R * math.cos(a), cy + R * math.sin(a))); p1 = np.array((cx + R * math.cos(am), cy + R * math.sin(am)))
            d = p1 - p0; L = float(np.linalg.norm(d)); d /= L; nrm = np.array((-d[1], d[0])) * 2.0
            half = L / 2 - 2.6; zs = z0 + 17.0; m = 14
            for k in range(m):
                s0, s1 = -half + 2 * half * k / m, -half + 2 * half * (k + 1) / m
                za = zs + math.sqrt(max(0, half ** 2 - s0 ** 2)) * .9; zb = zs + math.sqrt(max(0, half ** 2 - s1 ** 2)) * .9
                q0 = p0 + d * (L / 2 + s0); q1 = p0 + d * (L / 2 + s1)
                A_, B_, C_, D_ = q0 + nrm, q1 + nrm, q1 - nrm, q0 - nrm
                zt = z0 + 27.0; on, off = Y(.36 + .14 * (1 - abs(k - m / 2 + .5) / (m / 2))), O(.5)
                face('stone', [(*A_, za), (*B_, zb), (*B_, zt), (*A_, zt)], on, off)
                face('stone', [(*C_, zb), (*D_, za), (*D_, zt), (*C_, zt)], on, off)
                face('column', [(*D_, za), (*C_, zb), (*B_, zb), (*A_, za)], on, off)
                face('stone', [(*A_, zt), (*B_, zt), (*C_, zt), (*D_, zt)], on, off)
        oct8 = lambda r: circ(cx, cy, r, 8, math.pi / 8)
        frustum(oct8(21.5), oct8(22.5), z0 + 27, z0 + 29, 'stone', Y(.56), O(.62))
        frustum(oct8(20.0), oct8(20.0), z0 + 29, z0 + 33.5, 'frieze', Y(.62), O(.7))
        frustum(oct8(21.3), oct8(21.3), z0 + 33.5, z0 + 34.8, 'stone', Y(.68), O(.75))
        for k in range(8):                                        # cupola
            a, b = k / 8 * math.pi / 2, (k + 1) / 8 * math.pi / 2
            frustum(circ(cx, cy, 18.5 * math.cos(a), 40), circ(cx, cy, max(1.5, 18.5 * math.cos(b)), 40), z0 + 34.8 + 13.2 * math.sin(a), z0 + 34.8 + 13.2 * math.sin(b), dome_c, Y(.72 + k * .03), O(.8 + k * .02))
        for i in range(8):
            a = i / 8 * 2 * math.pi + math.pi / 8
            pts = [(cx + 18.6 * math.cos(t / 10 * math.pi / 2) * math.cos(a), cy + 18.6 * math.cos(t / 10 * math.pi / 2) * math.sin(a), z0 + 34.9 + 13.2 * math.sin(t / 10 * math.pi / 2)) for t in range(10)]
            for p, q in zip(pts, pts[1:]): beam(p, q, .7, 'stone', Y(.95), O(.95))

    def colonnade(y0, y1, off0, pylons=None):
        wings = [[(-2570, 3075), (-2577, 3058), (-2570, 3041), (-2556, 3027), (-2538, 3015), (-2522, 3006)],
                 [(-2572, 3122), (-2573, 3143), (-2565, 3162), (-2551, 3178), (-2535, 3190), (-2517, 3197)]]
        for w in wings:
            line = Polygon(w + w[::-1]).exterior
            pts = []
            seg = [math.dist(p, q) for p, q in zip(w, w[1:])]; L = sum(seg)

            def at(s):
                for p, q, l in zip(w, w[1:], seg):
                    if s <= l: return (p[0] + (q[0] - p[0]) * s / l, p[1] + (q[1] - p[1]) * s / l), math.atan2(q[1] - p[1], q[0] - p[0])
                    s -= l
                return w[-1], math.atan2(w[-1][1] - w[-2][1], w[-1][0] - w[-2][0])
            n = int(L / 5.2)
            for i in range(n + 1):
                f = i / n; (x, y_), a = at(L * f)
                on = y0 + (y1 - y0) * (.1 + .75 * f); off = None if off0 is None else off0 + .2 * (1 - f)
                for s in (-2.2, 2.2):
                    column(x - math.sin(a) * s, y_ + math.cos(a) * s, 13.5, .72, on, off)
                if i < n:
                    (x2, y2), _ = at(L * (i + 1) / n)
                    for s in (-2.2, 2.2):
                        o = (-math.sin(a) * s, math.cos(a) * s)
                        beam((x + o[0], y_ + o[1], z0 + 14.2), (x2 + o[0], y2 + o[1], z0 + 14.2), 1.5, 'stone', on + .08, off)
                if i % 4 == 1 or i == n:                         # pilone a 4 colonne con la cassa in cima
                    on2 = (pylons if pylons else y0 + (y1 - y0) * .92)
                    off2 = None if off0 is None else off0
                    for s in (-2.6, 2.6):
                        column(x - math.sin(a) * s + math.cos(a) * 2.2, y_ + math.cos(a) * s + math.sin(a) * 2.2, 16, .8, on2, off2)
                    box(x + math.cos(a) * 1.1, y_ + math.sin(a) * 1.1, 2.6, 3.6, z0 + 16, z0 + 19, 'stone', a, on2 + .05, off2)
                    for s in (-2.8, 2.8):                        # figure piangenti (sagome)
                        frustum(circ(x - math.sin(a) * s, y_ + math.cos(a) * s, .7, 6), circ(x - math.sin(a) * s, y_ + math.cos(a) * s, .25, 6), z0 + 19, z0 + 22, 'column', on2 + .1, off2)
    # originale (1914-1915), demolizione (1964), ricostruzione (1964-1967), piloni (1973-1974)
    rotunda(1914.0, 1915.1, 1964.0, 'dome')
    colonnade(1914.2, 1915.1, 1964.0)
    rotunda(1964.45, 1967.8, None, 'dome')
    colonnade(1965.2, 1967.8, None, pylons=1973.6)
    for k in range(14):                                          # ponteggi/gru di cantiere nel rifacimento
        a = k / 14 * 2 * math.pi
        beam((cx + 26 * math.cos(a), cy + 26 * math.sin(a), z0), (cx + 24 * math.cos(a), cy + 24 * math.sin(a), z0 + 40), .5, 'crane', 1964.45, 1967.8)
    for i in range(10):
        a = -1.2 + i * .27
        LAMPS.append((cx + 26 * math.cos(a), cy + 26 * math.sin(a), z0 + 2, 1500, (1, .66, .36), 1974.5))
    LAMPS.append((cx, cy, z0 + 18, 2500, (1, .66, .36), 1974.5))


# ================================================================ ALCATRAZ
def alcatraz():
    c = np.array((-305.0, 5745.0)); u = np.array((-.72, .69)); u /= np.linalg.norm(u); v = np.array((u[1], -u[0]))   # u = verso nord-ovest, v = verso nord-est
    ang = math.atan2(u[1], u[0])

    def W(a, b): p = c + u * a + v * b; return (float(p[0]), float(p[1]))

    def top(a, b): return alc_h(*W(a, b))

    def bld(a, b, ha, hb, h, c_, roof, on, off=None, z=None, win=True, gable=0.0, floors_y=0.3):
        z = max(top(a + i * ha, b + j * hb) for i in (-.7, 0, .7) for j in (-.7, 0, .7)) if z is None else z
        base = min(top(a + i * ha, b + j * hb) for i in (-1, 1) for j in (-1, 1)) - 3
        x, y = W(a, b)
        prism(rect(x, y, ha + .5, hb + .5, ang), base, z + .2, 'found', on, off)
        nf = max(1, int(h // 3.6)); fh = h / nf
        for k in range(nf):
            on_k = on + floors_y * k / nf
            box(x, y, ha, hb, z + k * fh, z + (k + 1) * fh, c_, ang, on_k, off)
            if not win: continue
            for side in (-1, 1):
                s = -ha + 1.6
                while s < ha - 1.8:
                    px, py = W(a + s + .7, b + side * (hb + .06)); box(px, py, .65, .08, z + k * fh + .9, z + k * fh + 2.8, 'glass', ang, on_k, off); s += 3.0
                s = -hb + 1.6
                while s < hb - 1.8:
                    px, py = W(a + side * (ha + .06), b + s + .7); box(px, py, .08, .65, z + k * fh + .9, z + k * fh + 2.8, 'glass', ang, on_k, off); s += 3.0
        on_r = on + floors_y
        if gable:
            def G(a_, b_, zz): p = W(a + a_, b + b_); return (p[0], p[1], zz)
            e = .6
            for s in (-1, 1):
                face(roof, [G(-ha - e, s * (hb + e), z + h), G(ha + e, s * (hb + e), z + h), G(ha - gable, 0, z + h + gable), G(-ha + gable, 0, z + h + gable)], on_r, off)
                face(roof, [G(s * (ha + e), -hb - e, z + h), G(s * (ha + e), hb + e, z + h), G(s * (ha - gable), 0, z + h + gable)], on_r, off)
        else:
            box(x, y, ha + .5, hb + .5, z + h, z + h + .8, roof, ang, on_r, off)
        return z
    # batterie e mura del forte (dal 1853, completato 1858): parapetti lungo la costa
    ring = list(ALC.buffer(-9).simplify(4).exterior.coords)
    total = sum(math.dist(p, q) for p, q in zip(ring, ring[1:])); acc = 0.0
    for p, q in zip(ring, ring[1:]):
        L = math.dist(p, q); n = max(1, int(L / 9))
        for i in range(n):
            a0 = (p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n); a1 = (p[0] + (q[0] - p[0]) * (i + 1) / n, p[1] + (q[1] - p[1]) * (i + 1) / n)
            y_ = 1853.2 + 4.6 * (acc + L * i / n) / total
            za, zb = alc_h(*a0), alc_h(*a1)
            beam((a0[0], a0[1], za + 1.2), (a1[0], a1[1], zb + 1.2), 3.0, 'brick', y_)
            if i % 2 == 0:
                d = math.atan2(a1[1] - a0[1], a1[0] - a0[0]) - math.pi / 2
                mx, my = (a0[0] + a1[0]) / 2, (a0[1] + a1[1]) / 2
                out = d if not ALC.contains(Point(mx + 14 * math.cos(d), my + 14 * math.sin(d))) else d + math.pi
                beam((mx, my, za + 3.0), (mx + 4.5 * math.cos(out), my + 4.5 * math.sin(out), za + 3.2), .8, 'iron', y_ + .5)
        acc += L
    # caserma del portone sul lato del molo
    bld(20, 62, 16, 7, 9, 'brick', 'r2', 1854.5, floors_y=1.2)
    bld(-75, 48, 14, 6, 7, 'brick', 'r2', 1856.0, floors_y=.8)
    # primo faro (acceso il 1 giugno 1854): casa di Cape Cod con torretta al centro; demolito 1912-13
    la, lb = -96.0, -12.0
    z = bld(la, lb, 9, 6, 6.5, 'white', 'r1', 1853.55, 1912.6, gable=3.5, floors_y=.5)
    x, y = W(la, lb)
    frustum(circ(x, y, 2.6, 8), circ(x, y, 2.3, 8), z + 6, z + 14, 'white', 1854.2, 1912.6)
    frustum(circ(x, y, 2.0, 8), circ(x, y, 2.0, 8), z + 14, z + 16.5, 'lit', 1854.42, 1912.6)
    frustum(circ(x, y, 2.6, 8), circ(x, y, .2, 8), z + 16.5, z + 18.5, 'iron', 1854.45, 1912.6)
    # la Cittadella (finita nel 1859): caserma di mattoni di tre piani col fossato, abbattuta nel 1909
    za = max(top(a, b) for a in (-30, 0, 30) for b in (-12, 12))
    bld(0, 0, 32, 15, 10.8, 'brick', 'r3', 1857.3, 1909.05, z=za, floors_y=2.3)
    for sa in (-1, 1):
        for sb in (-1, 1): bld(sa * 29, sb * 13, 6, 6, 13, 'brick', 'r3', 1857.8, 1909.0, z=za, floors_y=1.7)
    for sa, sb, ha, hb in ((0, 1, 40, 1), (0, -1, 40, 1), (1, 0, 1, 23), (-1, 0, 1, 23)):
        px, py = W(sa * 40, sb * 23); box(px, py, ha, hb, za - 1, za + 1.6, 'concrete', ang, 1857.2)
    # carcere: il blocco celle (1909-1912) sopra le fondamenta della Cittadella
    zc = za + .3
    bld(4, 0, 58, 22, 13, 'cell', 'cellroof', 1909.5, z=zc, floors_y=2.1)
    bld(68, 2, 9, 19, 10, 'cell', 'cellroof', 1910.6, z=zc, floors_y=1.0)
    x, y = W(4, 0)
    for i in range(-2, 3):
        px, py = W(4 + i * 22, 0)
        box(px, py, 9, 6, zc + 13.8, zc + 16.2, 'cell', ang, 1911.8); box(px, py, 9.4, 6.4, zc + 16.2, zc + 16.8, 'cellroof', ang, 1911.9)
    for k in range(8):                                       # gru di cantiere
        a = -48 + k * 15
        px, py = W(a, 27); beam((px, py, top(a, 27)), (px, py, zc + 30), .7, 'crane', 1909.5, 1912.1)
        beam((px, py, zc + 30), (*W(a + 6, 6), zc + 24), .5, 'crane', 1909.5, 1912.1)
    # nuovo faro (1909): torre ottagonale di cemento di 26 m, a sud del primo
    la, lb = -72.0, -25.0
    zb = top(la, lb); x, y = W(la, lb)
    for k in range(6):
        a_, b_ = k / 6, (k + 1) / 6
        frustum(circ(x, y, 4.0 - 1.4 * a_, 8), circ(x, y, 4.0 - 1.4 * b_, 8), zb + 21 * a_, zb + 21 * b_ - .05, 'white', 1908.9 + .85 * a_)
    prism(circ(x, y, 3.8, 8), zb + 21, zb + 21.8, 'concrete', 1909.75)
    frustum(circ(x, y, 2.2, 8), circ(x, y, 2.2, 8), zb + 21.8, zb + 24.6, 'lit', 1909.85)
    frustum(circ(x, y, 2.8, 8), circ(x, y, .2, 8), zb + 24.6, zb + 26.5, 'iron', 1909.9)
    LAMPS.append((x, y, zb + 27.5, 9000, (1, .8, .5), 1909.9))
    # casa del direttore e edificio 64 (alloggi vicino al molo)
    bld(-90, 8, 10, 8, 10, 'cell', 'r2', 1912.2, gable=3, floors_y=.5)
    bld(-35, 66, 34, 8, 14, 'cell', 'cellroof', 1905.0, floors_y=.01)
    # molo
    px, py = W(-10, 93)
    box(px, py, 30, 7, -2, 3.2, 'wood', ang, 1853.0)
    # officine all'estremita' nord-ovest e centrale con ciminiera
    bld(150, 6, 36, 10, 9, 'cell', 'r2', 1912.0, floors_y=1.0)
    bld(128, -34, 14, 8, 9, 'cell', 'r2', 1912.3, floors_y=.6)
    px, py = W(150, -34); frustum(circ(px, py, 2.4, 10), circ(px, py, 1.6, 10), top(150, -34) - 2, top(150, -34) + 30, 'concrete', 1912.5)
    # serbatoio dell'acqua (1940)
    la, lb = 100.0, -8.0
    zb = max(top(la, lb), 30); x, y = W(la, lb)
    for i in range(6):
        a = i / 6 * 2 * math.pi
        beam((x + 9 * math.cos(a), y + 9 * math.sin(a), top(la, lb) - 1), (x + 6.5 * math.cos(a), y + 6.5 * math.sin(a), zb + 18), .9, 'iron', 1939.7)
        b_ = (i + 1) / 6 * 2 * math.pi
        beam((x + 8 * math.cos(a), y + 8 * math.sin(a), zb + 7), (x + 8 * math.cos(b_), y + 8 * math.sin(b_), zb + 7), .4, 'iron', 1940.0)
    frustum(circ(x, y, 3, 16), circ(x, y, 8, 16), zb + 15, zb + 19, 'tank', 1940.2)
    frustum(circ(x, y, 8, 16), circ(x, y, 8, 16), zb + 19, zb + 27, 'tank', 1940.35)
    frustum(circ(x, y, 8, 16), circ(x, y, .4, 16), zb + 27, zb + 30, 'tank', 1940.5)
    # arbusti
    for _ in range(900):
        a, b = random.uniform(-190, 210), random.uniform(-90, 80)
        p = Point(W(a, b))
        if not ALC.buffer(-12).contains(p) or (-105 < a < 85 and -30 < b < 30) or (-70 < a < 0 and 55 < b < 78): continue
        tree(p.x, p.y, alc_h(p.x, p.y) - .8, random.uniform(1, 2.6), random.choice(['tree2', 'scrub2', 'park']))


{'golden': golden, 'transamerica': transamerica, 'palace': palace, 'alcatraz': alcatraz}[M]()

# ================================================================ scena Blender
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene

COL = dict(park='#59653f', park2='#626b45', scrub='#666647', scrub2='#5a5f40', dry='#877a58', urban='#8e897e', rock='#7d7468', rock2='#76705f', quay='#7b766c', soil='#776a55',
           w1='#d3ccbd', w2='#c4bcae', w3='#b9a591', w4='#d8d6cd', w5='#a9b0b0', r1='#8d8a84', r2='#8c6457', r3='#6f6c68', glass='#323b42', lit='#3a3a36', road='#55534f', rail='#4a443e',
           tree='#38492f', tree2='#47562f', ggate='#8e4a3a', ggate2='#7b4134', concrete='#aaa498', steel='#64686a', brick='#8d5d49', deck='#77736c', quartz='#d8d3c4', alu='#aeb3b4',
           crane='#8c6f3f', pave='#9a958a', stone='#bba48a', column='#9f7a68', frieze='#8b7260', dome='#8c6e5c', hallw='#b59f86', gravel='#a89c86', white='#dedbd0', cell='#c5bfb0',
           cellroof='#7d7a73', found='#8b8172', wood='#6e5a45', iron='#4b4845', tank='#9a9a92')
NOISY = {'park': (.05, .35), 'park2': (.05, .35), 'scrub': (.04, .45), 'scrub2': (.05, .4), 'dry': (.04, .35), 'urban': (.08, .3), 'rock': (.12, .55), 'rock2': (.2, .4), 'soil': (.08, .35),
         'stone': (.5, .18), 'column': (.8, .18), 'brick': (.7, .25), 'cell': (.25, .18), 'concrete': (.3, .2), 'hallw': (.3, .2), 'pave': (.3, .15), 'gravel': (.5, .2)}
HAZE = (0.50, 0.57, 0.66)
HZ = []                                                  # nodi colore foschia (animati con il cielo)


def lin(h): return tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (1, 3, 5)) + (1,)


def material(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt_ = m.node_tree; N_ = nt_.nodes; Ln = nt_.links.new
    bs = N_['Principled BSDF']; out = N_['Material Output']
    bs.inputs['Base Color'].default_value = lin(COL[name]); bs.inputs['Roughness'].default_value = .86
    if name == 'glass': bs.inputs['Roughness'].default_value = .25
    if name in ('alu', 'steel'): bs.inputs['Roughness'].default_value = .45; bs.inputs['Metallic'].default_value = .5
    geo_ = N_.new('ShaderNodeNewGeometry')
    if name in NOISY:
        sc_, amt = NOISY[name]
        no = N_.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = sc_; no.inputs['Detail'].default_value = 7; Ln(geo_.outputs['Position'], no.inputs['Vector'])
        mr = N_.new('ShaderNodeMapRange'); Ln(no.outputs['Fac'], mr.inputs['Value'])
        for k, val in (('From Min', .32), ('From Max', .68), ('To Min', 1 - amt), ('To Max', 1 + amt * .6)): mr.inputs[k].default_value = val
        hv = N_.new('ShaderNodeHueSaturation'); hv.inputs['Color'].default_value = lin(COL[name]); Ln(mr.outputs[0], hv.inputs['Value']); Ln(hv.outputs['Color'], bs.inputs['Base Color'])
        bu = N_.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .5; bu.inputs['Distance'].default_value = 1.5 if name in ('rock', 'scrub') else .15
        Ln(no.outputs['Fac'], bu.inputs['Height']); Ln(bu.outputs['Normal'], bs.inputs['Normal'])
    if name == 'lit':
        bs.inputs['Emission Color'].default_value = (1, .62, .28, 1); HZ.append(('lit', bs.inputs['Emission Strength']))
    # foschia: con la distanza il colore va verso quello dell'orizzonte
    cd = N_.new('ShaderNodeCameraData'); mr2 = N_.new('ShaderNodeMapRange', ) ; mr2.clamp = True
    Ln(cd.outputs['View Distance'], mr2.inputs['Value'])
    for k, val in (('From Min', 700), ('From Max', 14000), ('To Min', 0), ('To Max', .8)): mr2.inputs[k].default_value = val
    em = N_.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*HAZE, 1); HZ.append(('haze', em.inputs['Color']))
    mx = N_.new('ShaderNodeMixShader'); Ln(mr2.outputs[0], mx.inputs[0]); Ln(bs.outputs[0], mx.inputs[1]); Ln(em.outputs[0], mx.inputs[2]); Ln(mx.outputs[0], out.inputs['Surface'])
    return m


MATS = {n: material(n) for n in {k[2] for k in B}}
OBJS = []
for (on, off, cn), (vs, fs) in B.items():
    me = bpy.data.meshes.new('m'); me.from_pydata(vs, [], fs); me.materials.append(MATS[cn])
    o = bpy.data.objects.new('m', me); sc.collection.objects.link(o)
    OBJS.append((o, on, off))
print('oggetti', len(OBJS), 'facce', sum(len(f) for _, f in B.values()), flush=True)

# mare
sea = bpy.data.materials.new('sea'); sea.use_nodes = True; nt_ = sea.node_tree; bs = nt_.nodes['Principled BSDF']
bs.inputs['Base Color'].default_value = lin('#2c4a57'); bs.inputs['Roughness'].default_value = .16
geo_ = nt_.nodes.new('ShaderNodeNewGeometry')
mp = nt_.nodes.new('ShaderNodeVectorMath'); mp.operation = 'MULTIPLY'; nt_.links.new(geo_.outputs['Position'], mp.inputs[0]); mp.inputs[1].default_value = (1, 1.7, 1)
no = nt_.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = .12 if M == 'palace' else .06; no.inputs['Detail'].default_value = 4; nt_.links.new(mp.outputs[0], no.inputs['Vector'])
bu = nt_.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .08 if M == 'palace' else .45; bu.inputs['Distance'].default_value = 1.0 if M == 'palace' else 2.0
nt_.links.new(no.outputs['Fac'], bu.inputs['Height']); nt_.links.new(bu.outputs['Normal'], bs.inputs['Normal'])
me = bpy.data.meshes.new('sea'); me.from_pydata([(-60000, -60000, .2), (60000, -60000, .2), (60000, 60000, .2), (-60000, 60000, .2)], [], [(0, 1, 2, 3)]); me.materials.append(sea)
sc.collection.objects.link(bpy.data.objects.new('sea', me))

# cielo (sfumatura con nuvole leggere) e sole
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt_ = w.node_tree; bg = nt_.nodes['Background']
tc = nt_.nodes.new('ShaderNodeTexCoord'); sx = nt_.nodes.new('ShaderNodeSeparateXYZ'); nt_.links.new(tc.outputs['Generated'], sx.inputs[0])
ramp = nt_.nodes.new('ShaderNodeValToRGB'); nt_.links.new(sx.outputs['Z'], ramp.inputs[0])
els = ramp.color_ramp.elements
els.new(.12); els.new(.4)
els[0].position = 0; els[1].position = .1; els[2].position = .28; els[3].position = .7
mp = nt_.nodes.new('ShaderNodeVectorMath'); mp.operation = 'MULTIPLY'; nt_.links.new(tc.outputs['Generated'], mp.inputs[0]); mp.inputs[1].default_value = (1, 1, 4.5)
no = nt_.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 2.6; no.inputs['Detail'].default_value = 10; no.inputs['Roughness'].default_value = .66; nt_.links.new(mp.outputs[0], no.inputs['Vector'])
cr = nt_.nodes.new('ShaderNodeMapRange'); cr.clamp = True; nt_.links.new(no.outputs['Fac'], cr.inputs['Value'])
for k, val in (('From Min', .5), ('From Max', .78), ('To Max', .75)): cr.inputs[k].default_value = val
mix = nt_.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; nt_.links.new(cr.outputs[0], mix.inputs[0]); nt_.links.new(ramp.outputs[0], mix.inputs[6])
nt_.links.new(mix.outputs[2], bg.inputs[0])

sun = bpy.data.lights.new('s', 'SUN'); sun.angle = .02; so = bpy.data.objects.new('s', sun); sc.collection.objects.link(so)
# giorno limpido -> tardo pomeriggio dorato e tenue (colori naturali)
DAY = dict(el=36, e=4.6, c=(1, .93, .84), sky=[(.68, .72, .75), (.47, .60, .76), (.25, .42, .68), (.11, .23, .48)], cl=(.86, .86, .87), haze=(.50, .58, .68), k=.85, lit=0.0)
EVE = dict(el=11, e=4.0, c=(1, .72, .50), sky=[(.78, .57, .43), (.60, .52, .54), (.27, .34, .55), (.08, .13, .32)], cl=(.82, .60, .48), haze=(.52, .47, .49), k=.75, lit=2.2)

pl = []
for x, y_, z, watt, col, yon in LAMPS:
    l = bpy.data.lights.new('l', 'POINT'); l.color = col; l.shadow_soft_size = 1.0; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = (x, y_, z); pl.append((l, watt, yon))

cam = bpy.data.cameras.new('c'); cam.lens = 36; cam.clip_end = 80000; cam.clip_start = 2; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co


def lerp(a, b, t): return a + (b - a) * t


def L3(a, b, t): return tuple(lerp(x, y_, t) for x, y_ in zip(a, b))


def state(o):
    """anno, avanzamento luce (0 giorno, 1 sera), camera."""
    if o <= CO:
        t = (o - 1) / (CO - 1)
        return YEND, 1.0, (CAM_AZ + .045 * t, CFG['dist'] * (1 - .05 * t), CFG['z'] * (1 - .03 * t), TG[2], 0.0)
    t = (o - CO - 1) / (NO - CO - 1); s = 1 - (1 - t) ** 1.6
    year = year_u(t)
    light = min(1.0, max(0.0, (t - .55) / .42))
    a = CAM_AZ - math.radians(CFG['sweep']) * (1 - s)
    d = CFG['dist'] * (1 + .10 * math.sin(math.pi * t))
    z = CFG['z'] * (1 + .22 * (1 - s))
    return year, light, (a, d, z, TG[2] * lerp(.72, 1.0, s), 0.0)


def apply(o):
    year, lt, (a, d, z, tz, _) = state(o)
    for ob, on, off in OBJS:
        hide = (on is not None and year < on) or (off is not None and year >= off)
        ob.hide_render = hide; ob.hide_viewport = hide
        dz = 0.0
        if not hide and on is not None and o > CO and ob.data.materials[0].name not in ('steel', 'crane'):
            k = min(1.0, (year - on) / max(.02, (year_u(min(1, (o - CO + 5 - 1) / (NO - CO - 1))) - year)))   # entra dall'alto in ~5 fotogrammi
            dz = (1 - k) * (2.0 if M in ('palace',) else 5.0)
            if year_u(1) - year < 1e-6: dz = 0.0
        ob.location.z = dz
    s = {k: (L3(DAY[k], EVE[k], lt) if isinstance(DAY[k], tuple) else lerp(DAY[k], EVE[k], lt)) for k in DAY if k != 'sky'}
    for el, c0, c1 in zip(els, DAY['sky'], EVE['sky']): el.color = (*L3(c0, c1, lt), 1)
    mix.inputs[7].default_value = (*s['cl'], 1)
    bg.inputs[1].default_value = s['k']
    # il sole viene da sopra la spalla della camera
    az_s = CAM_AZ + math.radians(48 + 22 * lt)
    sd = Vector((math.cos(az_s) * math.cos(math.radians(s['el'])), math.sin(az_s) * math.cos(math.radians(s['el'])), math.sin(math.radians(s['el']))))
    so.rotation_euler = sd.to_track_quat('Z', 'Y').to_euler(); sun.energy = s['e']; sun.color = s['c']
    for kind, inp in HZ:
        if kind == 'haze': inp.default_value = (*s['haze'], 1)
        else: inp.default_value = s['lit']
    for l, watt, yon in pl: l.energy = watt * lt if year >= yon else 0.0
    pos = Vector((TG[0] + d * math.cos(a), TG[1] + d * math.sin(a), z + G0))
    co.location = pos; co.rotation_euler = (Vector((TG[0], TG[1], tz + G0)) - pos).to_track_quat('-Z', 'Y').to_euler()
    return year


sc.render.engine = 'CYCLES'; sc.cycles.samples = A.samples; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .3

from PIL import Image, ImageDraw, ImageFont
FONT = subprocess.check_output(['fc-match', '-f', '%{file}', 'DejaVu Sans:bold']).decode()


def font(txt, size):
    f = ImageFont.truetype(FONT, size)
    while f.getlength(txt) > 980 and size > 24: size -= 2; f = ImageFont.truetype(FONT, size)
    return f


def overlay(o, src, dst):
    year = state(o)[0]
    im = Image.open(src).convert('RGB').resize((1080, 1920), Image.LANCZOS); d = ImageDraw.Draw(im)

    def put(y_, txt, size, wd): d.text((540, y_), txt, font=font(txt, size), fill=(255, 250, 240), anchor='mm', stroke_width=wd, stroke_fill=(20, 14, 10))
    put(250, str(int(year + 1e-6)), 190, 7); put(390, 'SAN FRANCISCO', 52, 4)
    put(1500, CFG['title'], 56, 4)
    if M == 'palace':   # senza scritte la demolizione del 1964 sembra un errore di montaggio
        note = ('BUILT IN 1915 AS A TEMPORARY HALL' if year < 1963.5 else 'DEMOLISHED IN 1964' if year < 1964.45
                else 'REBUILT TO LAST' if year < 1974.5 else '')
        if note: put(1380, note, 48, 4)
    im.save(dst)


def render(o, path):
    apply(o); sc.render.filepath = path; bpy.ops.render.render(write_still=True)


work = os.path.join(ROOT, 'out', 'short', 'sanfrancisco_' + M)
os.makedirs(work + '/frames', exist_ok=True); os.makedirs(work + '/out', exist_ok=True)

if A.test or A.frames:
    fr = [int(v) for v in A.frames.split(',')] if A.frames else [1, 55, 100, 140]
    out = []
    for o in fr:
        src = f'{work}/test_{o}.png'; render(o, src); overlay(o, src, src); out.append(src); print('prova', o, flush=True)
    if len(out) > 1:
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + sum([['-i', t] for t in out], []) + ['-filter_complex', f'hstack={len(out)},scale=1800:-1', f'{work}/foglio.png'], check=True)
        print('FOGLIO', f'{work}/foglio.png')
    sys.exit()

for o in range(1, NO + 1):
    src = f'{work}/frames/f_{o:04d}.png'
    if not os.path.exists(src):
        render(o, src + '.tmp.png'); os.replace(src + '.tmp.png', src)
        print(f'[fotogramma] {o}/{NO}', flush=True)
    overlay(o, src, f'{work}/out/f_{o:04d}.png')
mp4 = f'{work}/sanfrancisco_{M}_short.mp4'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', str(FPS), '-i', f'{work}/out/f_%04d.png', '-vf', 'eq=saturation=0.88:contrast=1.02,format=yuv420p',
                '-c:v', 'libx264', '-crf', '19', '-movflags', '+faststart', mp4], check=True)
if A.out:
    os.makedirs(A.out, exist_ok=True); mp4 = shutil.copy(mp4, A.out)
print('VIDEO', mp4)
