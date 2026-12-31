"""Correzioni al Long (31 dic): solo alcuni tratti vengono rifatti. Da lanciare DOPO post_build.py.

  python cities/sanfrancisco/tools/fix_long.py

1. Modelli veri (DATA/extra_mesh.json, li legge build_render.py): Alcatraz e Palace of Fine Arts presi da
   tools/monument_short/short_sf.py (solo letto), City Hall vecchio e nuovo, Sutro Baths, fiera di Treasure Island.
2. Toglie da landmarks.json le vecchie versioni di questi monumenti.
3. Ritocca la camera in schedule_sanfrancisco.json solo DENTRO i tratti: agli estremi resta identica.
"""
import json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
DATA = os.path.join(ROOT, 'data_sanfrancisco')
SCHED = os.path.join(ROOT, 'schedule_sanfrancisco.json')

# ---------------------------------------------------------------- funzioni di short_sf.py (senza la sua scena)
_p = os.path.join(ROOT, 'tools', 'monument_short', 'short_sf.py')
src = open(_p).read()


def cut(a, b):
    i = src.index(a); return src[i:src.index(b, i)]


ns = {'__file__': _p, '__name__': 'short_sf_parts'}
argv, sys.argv = sys.argv, ['short_sf', 'alcatraz']
exec(compile(src[:src.index('# ---------------------------------------------------------------- terreno vero')], _p, 'exec'), ns)
sys.argv = argv
exec(cut('def snap(v, s)', 'near_st ='), ns)
exec(cut('def tree(x, y, z', 'nt = 0'), ns)
ns['LAMPS'] = []
exec(cut('ax0, ay0, ax1, ay1', '# ---------------------------------------------------------------- citta\': edifici e strade veri'), ns)   # isola e scogli
exec(cut('def alcatraz():', "{'golden': golden"), ns)
exec(cut('def palace():', '# ================================================================ ALCATRAZ'), ns)
# laguna del Palace of Fine Arts (stessa sagoma di short_sf)
exec('LAGOON = ' + cut('Polygon([(-2522, 3035)', '\n    MAIN = MAIN.difference(LAGOON)'), ns)
ns['alcatraz'](); ns['palace']()
face, prism, box, beam, frustum, circ, ccw, dem, tree = (ns[k] for k in 'face prism box beam frustum circ ccw dem tree'.split())
Polygon, random = ns['Polygon'], ns['random']
lag = list(ns['LAGOON'].exterior.coords)[:-1]
face('water', [(x, y, max(2.2, dem(x, y)) + .35) for x, y in ccw(lag)])


def frame(cx, cy, deg):
    """coordinate locali (a = lungo l'asse, b = a sinistra) -> mondo."""
    u = (math.cos(math.radians(deg)), math.sin(math.radians(deg)))
    return (lambda a, b: (cx + u[0] * a - u[1] * b, cy + u[1] * a + u[0] * b)), math.radians(deg)


def windows(W, ang, ha, hb, z, floors, fh, on, off, step=4.0):
    for k in range(floors):
        zz = z + k * fh
        for side in (-1, 1):
            s = -ha + 2.0
            while s < ha - 1.5:
                px, py = W(s, side * (hb + .1)); box(px, py, .8, .12, zz + 1, zz + fh - .8, 'glass', ang, on, off); s += step
            s = -hb + 2.0
            while s < hb - 1.5:
                px, py = W(side * (ha + .1), s); box(px, py, .12, .8, zz + 1, zz + fh - .8, 'glass', ang, on, off); s += step


def column(x, y, z0, z1, r, c, on, off):
    frustum(circ(x, y, r, 8), circ(x, y, r * .85, 8), z0, z1, c, on, off)


def dome(x, y, z, r, h, c, rib, on, off, n=9):
    for k in range(n):
        a, b = k / n * math.pi / 2, (k + 1) / n * math.pi / 2
        frustum(circ(x, y, r * math.cos(a), 32), circ(x, y, max(.8, r * math.cos(b)), 32), z + h * math.sin(a), z + h * math.sin(b), c, on, off)
    for i in range(12):
        t = i / 12 * 2 * math.pi
        pts = [(x + (r + .15) * math.cos(k / n * math.pi / 2) * math.cos(t), y + (r + .15) * math.cos(k / n * math.pi / 2) * math.sin(t), z + h * math.sin(k / n * math.pi / 2) + .1) for k in range(n)]
        for p, q in zip(pts, pts[1:]): beam(p, q, .7, rib, on, off)


def pediment(W, ang, hb, depth, z, on, off, a0):
    """colonnato con frontone su un lato lungo (a0 = +-ha)."""
    s = 1 if a0 > 0 else -1
    for i in range(8):
        px, py = W(a0 + s * 3.2, -hb + i * (2 * hb / 7)); column(px, py, z + 7, z + 20, 1.0, 'stonec', on, off)
    px, py = W(a0 + s * 1.8, 0)
    box(px, py, 2.6, hb + 1.5, z, z + 7, 'granite', ang, on, off)
    box(px, py, 2.6, hb + 1.5, z + 20, z + 22.5, 'granite', ang, on, off)
    A, B, C = W(a0 + s * 4.4, -hb - 1.5), W(a0 + s * 4.4, hb + 1.5), W(a0 + s * 4.4, 0)
    face('granite', [(*A, z + 22.5), (*B, z + 22.5), (*C, z + 29)], on, off)
    D, E, F = W(a0, -hb - 1.5), W(a0, hb + 1.5), W(a0, 0)
    face('roofg', [(*A, z + 22.5), (*C, z + 29), (*F, z + 29), (*D, z + 22.5)], on, off)
    face('roofg', [(*C, z + 29), (*B, z + 22.5), (*E, z + 22.5), (*F, z + 29)], on, off)


# ---------------------------------------------------------------- City Hall (1915): 124 x 84 m, cupola 94 m
def city_hall():
    cx, cy = 14.0, 484.0; on, off = 1913.3, None
    W, ang = frame(cx, cy, 9)          # asse a = est, b = nord
    z = min(dem(*W(a, b)) for a in (-42, 0, 42) for b in (-62, 0, 62))
    px, py = W(0, 0); box(px, py, 46, 66, z - 3, z + 1.5, 'granite', ang, on, off)
    for b0, hb in ((40.0, 22.0), (-40.0, 22.0)):                         # due ali con cortile di luce
        Wb = lambda a, b, b0=b0: W(a, b + b0)
        px, py = Wb(0, 0)
        box(px, py, 39, hb, z + 1.5, z + 23, 'granite', ang, 1913.45, off, top='roofg')
        box(px, py, 40, hb + 1, z + 23, z + 24.2, 'stonec', ang, 1913.7, off)
        box(px, py, 24, 9, z + 24.2, z + 25.2, 'court', ang, 1913.75, off)
        windows(Wb, ang, 39, hb, z + 3, 4, 4.8, 1913.6, off)
        for i in range(9):
            for s in (-1, 1):
                qx, qy = Wb(-32 + i * 8, s * (hb + 1.4)); column(qx, qy, z + 8, z + 21, .75, 'stonec', 1913.65, off)
    px, py = W(0, 0); box(px, py, 40, 18, z + 1.5, z + 27, 'granite', ang, 1913.5, off, top='roofg')
    windows(W, ang, 40, 18, z + 3, 5, 4.6, 1913.65, off)
    for a0 in (40.0, -40.0): pediment(W, ang, 16, 6, z, 1913.8, off, a0)
    box(cx, cy, 19, 19, z + 27, z + 37, 'granite', ang, 1914.0, off)
    frustum(circ(cx, cy, 17.5, 32), circ(cx, cy, 17.5, 32), z + 37, z + 39.5, 'stonec', 1914.1, off)
    frustum(circ(cx, cy, 13.0, 32), circ(cx, cy, 13.0, 32), z + 39.5, z + 54, 'granite', 1914.2, off)
    for i in range(24):
        t = i / 24 * 2 * math.pi
        column(cx + 16 * math.cos(t), cy + 16 * math.sin(t), z + 39.5, z + 52, .8, 'stonec', 1914.3, off)
        bx, by = cx + 13.2 * math.cos(t + .13), cy + 13.2 * math.sin(t + .13)
        box(bx, by, .2, .9, z + 42, z + 50, 'glass', t + .13, 1914.3, off)
    frustum(circ(cx, cy, 17.2, 32), circ(cx, cy, 17.2, 32), z + 52, z + 54.5, 'stonec', 1914.45, off)
    frustum(circ(cx, cy, 14.5, 32), circ(cx, cy, 14.0, 32), z + 54.5, z + 60, 'granite', 1914.55, off)
    dome(cx, cy, z + 60, 14.6, 17, 'lead', 'gilt', 1914.7, off)
    for i in range(8):
        t = i / 8 * 2 * math.pi
        column(cx + 4.2 * math.cos(t), cy + 4.2 * math.sin(t), z + 76.5, z + 84, .5, 'gilt', 1914.85, off)
    frustum(circ(cx, cy, 2.8, 12), circ(cx, cy, 2.8, 12), z + 76.5, z + 84, 'glass', 1914.85, off)
    dome(cx, cy, z + 84, 4.6, 4, 'lead', 'gilt', 1914.92, off, 5)
    frustum(circ(cx, cy, 1.4, 8), circ(cx, cy, .2, 8), z + 88, z + 94, 'gilt', 1915.0, off)
    for k in range(90):                                                  # giardini della piazza, a est
        qx, qy = W(62 + (k % 6) * 9, -58 + (k // 6) * 8.5)
        if (k // 6) in (6, 7, 8): continue
        tree(qx, qy, dem(qx, qy), 2.4, 'tree2', 1915.0, off)


# ---------------------------------------------------------------- vecchio City Hall (1899-1906)
def old_city_hall():
    cx, cy = 370.0, 453.0; off = 1906.31
    W, ang = frame(cx, cy, 9)
    z = min(dem(*W(a, b)) for a in (-40, 0, 40) for b in (-30, 0, 30))
    box(cx, cy, 52, 32, z - 3, z + 1.5, 'buffd', ang, 1871.2, off)

    def wing(a, b, ha, hb, h, on):
        Ww = lambda x, y: W(a + x, b + y)
        px, py = Ww(0, 0)
        box(px, py, ha, hb, z + 1.5, z + h, 'buff', ang, on, off)
        box(px, py, ha + .8, hb + .8, z + h, z + h + 1.2, 'buffd', ang, on + 1, off)
        windows(Ww, ang, ha, hb, z + 2, int((h - 2) // 5), 5.0, on + .5, off)
        A = [Ww(-ha, -hb), Ww(ha, -hb), Ww(ha, hb), Ww(-ha, hb)]
        In = [Ww(-ha + 4, -hb + 4), Ww(ha - 4, -hb + 4), Ww(ha - 4, hb - 4), Ww(-ha + 4, hb - 4)]
        frustum(A, In, z + h + 1.2, z + h + 7, 'mansard', on + 2, off)
    wing(0, 0, 26, 17, 24, 1880.0)
    wing(-37, -3, 13, 21, 20, 1875.0); wing(37, -3, 13, 21, 20, 1885.0)
    wing(-26, 24, 9, 9, 22, 1888.0); wing(26, 24, 9, 9, 22, 1890.0)
    box(cx, cy, 14, 14, z + 25, z + 40, 'buff', ang, 1894.0, off)
    for k, (r, z0_, z1_, n, on) in enumerate(((12.0, 40, 56, 20, 1895.0), (9.0, 58, 70, 16, 1896.0))):
        frustum(circ(cx, cy, r + 1, 24), circ(cx, cy, r + 1, 24), z + z0_, z + z0_ + 2, 'buffd', on, off)
        frustum(circ(cx, cy, r - 2.6, 24), circ(cx, cy, r - 2.6, 24), z + z0_ + 2, z + z1_, 'buff', on, off)
        for i in range(n):
            t = i / n * 2 * math.pi
            column(cx + r * math.cos(t), cy + r * math.sin(t), z + z0_ + 2, z + z1_, .65, 'buff', on + .2, off)
        frustum(circ(cx, cy, r + 1, 24), circ(cx, cy, r + 1, 24), z + z1_, z + z1_ + 2, 'buffd', on + .4, off)
    dome(cx, cy, z + 72, 8.4, 11, 'mansard', 'buffd', 1897.0, off)
    frustum(circ(cx, cy, 2.4, 10), circ(cx, cy, 2.2, 10), z + 82.5, z + 89, 'buff', 1897.6, off)
    dome(cx, cy, z + 89, 2.8, 3, 'mansard', 'buffd', 1897.8, off, 5)
    frustum(circ(cx, cy, .5, 6), circ(cx, cy, .9, 6), z + 92, z + 95, 'gilt', 1898.2, off)   # statua in cima
    frustum(circ(cx, cy, .9, 6), circ(cx, cy, .2, 6), z + 95, z + 98, 'gilt', 1898.2, off)


# ---------------------------------------------------------------- Sutro Baths (1896) e Cliff House (1896-1907)
def sutro():
    on, off = 1894.0, 1966.5
    W, ang = frame(-8262.0, 596.0, 92)      # asse a lungo la costa (nord)
    z = max(2.4, min(dem(*W(a, b)) for a in (-70, 0, 70) for b in (-30, 0, 30)))
    px, py = W(0, 0); box(px, py, 78, 44, -2, z + .5, 'concrete', ang, on, off)
    for b in (-33, -11, 11):                                    # vasche
        px, py = W(-16, b); box(px, py, 52, 8, z + .5, z + .8, 'pool', ang, on + .2, off)
    for b0, hb, rise in ((-24.0, 16.0, 9.0), (8.0, 16.0, 11.0), (34.0, 9.0, 6.0)):     # tre navate di vetro
        for s in (-1, 1):
            for i in range(19):
                px, py = W(-72 + i * 8, b0 + s * hb); column(px, py, z, z + 11, .55, 'white', 1894.6, off)
        for i in range(36):
            a0, a1 = -72 + i * 4.0, -68 + i * 4.0
            for k in range(8):
                t0, t1 = math.pi * k / 8, math.pi * (k + 1) / 8
                P = lambda a, t: (*W(a, b0 - hb * math.cos(t)), z + 11 + rise * math.sin(t))
                face('glasshi' if i % 4 else 'white', [P(a0, t0), P(a1, t0), P(a1, t1), P(a0, t1)], 1895.0 + i * .02, off)
        for a in (-72, 72):
            face('glasshi', [(*W(a, b0 - hb * math.cos(math.pi * k / 8)), z + 11 + rise * math.sin(math.pi * k / 8)) for k in range(9)], 1895.8, off)
    px, py = W(0, 50); box(px, py, 76, 6, z, z + 12, 'white', ang, 1894.8, off, top='mansard')       # ingresso sulla collina
    windows(lambda a, b: W(a, b + 50), ang, 76, 6, z + 1, 2, 5.0, 1895.0, off, 5.0)
    # Cliff House, terza versione (1896), bruciata nel settembre 1907
    W, ang = frame(-8335.0, 385.0, 92)
    z = max(4.0, dem(-8335.0, 385.0))
    px, py = W(0, 0); box(px, py, 30, 18, -3, z, 'rock', ang, 1896.0, 1907.7)
    for k, (ha, hb) in enumerate(((24, 13), (23, 12), (21, 11), (18, 9))):
        box(px, py, ha, hb, z + k * 5, z + k * 5 + 5, 'white', ang, 1896.1 + k * .1, 1907.7, top='mansard')
        windows(W, ang, ha, hb, z + k * 5, 1, 5.0, 1896.1 + k * .1, 1907.7, 3.6)
    for a, b, h in ((-18, 9, 30), (18, 9, 30), (-18, -9, 30), (18, -9, 30), (0, 0, 42)):
        x, y = W(a, b)
        frustum(circ(x, y, 3.6, 8), circ(x, y, 3.6, 8), z + 18, z + h - 6, 'white', 1896.5, 1907.7)
        frustum(circ(x, y, 4.4, 8), circ(x, y, .2, 8), z + h - 6, z + h + 3, 'mansard', 1896.6, 1907.7)


# ---------------------------------------------------------------- Golden Gate International Exposition (1939-1940)
def fair():
    cx, cy = 4230.0, 5420.0
    PM = ns['PMAIN']; Pt = ns['Point']
    W, ang = frame(cx, cy, 70)

    def pav(a, b, ha, hb, h, on):
        x, y = W(a, b)
        if not all(PM.contains(Pt(*W(a + i * ha, b + j * hb))) for i in (-1, 1) for j in (-1, 1)): return
        g = max(2.0, dem(x, y))
        box(x, y, ha, hb, g - 1, g + h, 'fairw', ang, on, 1941.6, top='fairr')
        box(x, y, ha * .55, hb * .55, g + h, g + h + 5, 'fairo', ang, on + .15, 1941.6, top='fairr')
        for s in (-1, 1):
            i = -ha + 4
            while i < ha - 2:
                px, py = W(a + i, b + s * (hb + .2)); box(px, py, 1.0, .2, g + 2, g + h - 3, 'fairo', ang, on + .1, 1941.6); i += 9
    n = 0
    for a in (-270, -165, -60, 60, 165, 270):
        for b in (-150, -60, 60, 150):
            if abs(a) < 100 and abs(b) < 100: continue
            pav(a, b, 42, 32, 14 + (n % 3) * 3, 1938.3 + (n % 7) * .08); n += 1
    g = max(2.0, dem(cx, cy))
    for r, z0_, z1_, on in ((13, 0, 26, 1938.4), (10, 26, 60, 1938.55), (7.5, 60, 90, 1938.7), (5, 90, 110, 1938.8)):   # Tower of the Sun, ~120 m
        frustum(circ(cx, cy, r, 8), circ(cx, cy, r * .82, 8), g + z0_, g + z1_, 'fairw', on, 1941.6)
    frustum(circ(cx, cy, 4, 8), circ(cx, cy, .2, 8), g + 110, g + 122, 'gilt', 1938.9, 1941.6)
    face('gravel', [(*W(a, b), max(2.0, dem(*W(a, b))) + .25) for a, b in ((-90, -90), (90, -90), (90, 90), (-90, 90))], 1938.2, 1941.6)
    for k in range(700):
        a, b = random.uniform(-330, 330), random.uniform(-200, 200); x, y = W(a, b)
        if PM.contains(Pt(x, y)) and (abs(a) < 100 and 40 < abs(b) < 100 or abs(b) < 25): tree(x, y, max(2.0, dem(x, y)), random.uniform(2, 3.4), 'tree2', 1938.9, 1941.6)


city_hall(); old_city_hall(); sutro(); fair()
# niente alberi del Long sopra la laguna e davanti alla rotonda (restano quelli del modello)
_box = [(-2625, 2955), (-2330, 2955), (-2330, 3245), (-2625, 3245)]
json.dump([_box], open(os.path.join(DATA, 'veg_excl.json'), 'w'))

COL = dict(eval('dict(' + cut("park='#59653f'", ")\nNOISY") + ')'))
COL.update(water='#46707f', granite='#c9c2b1', stonec='#d6d0c1', roofg='#8f8d86', court='#6c6a65', lead='#83878a', gilt='#a8925c', buff='#c2b196', buffd='#a5957c',
           mansard='#5d5c59', pool='#557d86', glasshi='#8b9ea0', fairw='#d5c8ac', fairr='#a89a85', fairo='#b08a68')
out = [dict(c=COL[c], n=c, on=on, off=off, v=[[round(float(v), 2) for v in p] for p in vs], f=[list(f) for f in fs]) for (on, off, c), (vs, fs) in ns['B'].items()]
json.dump(out, open(os.path.join(DATA, 'extra_mesh.json'), 'w'), separators=(',', ':'))
F = os.path.join(DATA, 'landmarks.json'); d = json.load(open(F))
OLD = ('Old City Hall', 'City Hall', 'Sutro Baths', 'Palace of Fine Arts', 'Alcatraz')
d['parts'] = [p for p in d['parts'] if not str(p.get('name', '')).startswith(OLD)]
json.dump(d, open(F, 'w'), separators=(',', ':'))
print('fix_long: facce', sum(len(o['f']) for o in out), 'gruppi', len(out))

# ---------------------------------------------------------------- camera: solo dentro i tratti
S = json.load(open(SCHED))
if S.get('fix_long'):
    print('fix_long: camera gia\' corretta'); sys.exit(0)
K = S['cam']


def orig(t):
    i = max(0, min(len(K) - 2, next((i for i in range(len(K) - 1) if K[i + 1][0] >= t), len(K) - 2)))
    a, b = K[i], K[i + 1]; u = (t - a[0]) / max(1e-6, b[0] - a[0])
    p = [a[1][j] + (b[1][j] - a[1][j]) * u for j in range(3)]; g = [a[2][j] + (b[2][j] - a[2][j]) * u for j in range(3)]
    return g, math.degrees(math.atan2(p[1] - g[1], p[0] - g[0])), math.hypot(p[0] - g[0], p[1] - g[1]), p[2] - g[2]


def V(x, y, az, dist, z, tz=30): return ([x, y, tz], az, dist, z)


ALC = lambda az, dist, z: V(-305, 5735, az, dist, z, 22)
PFA = lambda az, dist, z: V(-2548, 3100, az, dist, z, 20)
O = 'o'
for t_ in (7.5417, 22.5417):          # chiavi in piu' per gli stacchi
    i_ = next(i for i, k in enumerate(K) if k[0] > t_)
    u_ = (t_ - K[i_ - 1][0]) / (K[i_][0] - K[i_ - 1][0])
    K.insert(i_, [t_] + [[K[i_ - 1][n][j] + (K[i_][n][j] - K[i_ - 1][n][j]) * u_ for j in range(3)] for n in (1, 2)] + K[i_][3:])


def A(t, daz): g, a, d, z = orig(t); return (g, a + daz, d, z)
# (secondi, vista, (distanza, quota) in piu' a meta' del passaggio che ARRIVA qui)
CAM = [
    # fra il paese (1849) e la Mission ci sono 3,5 km di dune vuote: stacco netto invece del volo sul niente
    [(5.5, O), (7.0, A(5.5, 8)), (7.5, A(5.5, 8)), (7.5417, A(9.75, -8)), (8.0, A(9.75, -8)), (9.75, O)],
    [(20.75, O), (22.0, A(20.75, 8)), (22.5, A(20.75, 8)), (22.5417, A(24.75, -8)), (23.0, A(24.75, -8)), (24.75, O)],
    [(42.5, O), (45.0, V(1420, 2000, 168, 800, 520)), (48.5, V(1520, 1950, 156, 760, 500)), (51.0, O)],
    [(61.0, O), (63.5, ALC(62, 640, 230), (500, 300)), (69.0, ALC(40, 590, 210)), (71.0, O, (300, 200))],
    [(92.5, O), (94.2, V(-2000, -300, 4, 3600, 1900, 40)), (96.6, V(-3900, -450, 6, 1700, 700, 40)), (101.5, V(-4100, -500, -8, 1400, 560, 40)), (104.0, O, (300, 300))],
    [(112.5, O), (115.0, V(-5600, 700, 6, 4200, 2000, 30)), (118.0, V(-8262, 560, 108, 520, 270, 20)), (128.0, V(-8275, 540, 68, 470, 230, 15)), (130.5, O, (600, 500))],
    [(209.5, O), (213.2, PFA(-6, 250, 92), (200, 150)), (224.4, PFA(36, 232, 82)), (228.5, O, (500, 400))],
    [(266.0, O), (271.5, ALC(66, 650, 250), (500, 300)), (282.5, ALC(104, 600, 225)), (285.0, O, (400, 250))],
    [(292.5, O), (294.3, V(1500, 3200, 80, 4200, 1600, 30)), (296.4, V(4240, 5420, 30, 1250, 520, 40), (600, 500)), (301.0, V(4230, 5420, 58, 1100, 450, 40)), (303.0, O, (500, 300))],
    [(337.0, O), (340.5, ALC(68, 650, 245), (700, 300)), (345.5, ALC(96, 600, 225)), (347.0, O)],
]


def ease(u): return u * u * u * (u * (u * 6 - 15) + 10)


new = {}
for seg in CAM:
    for k in K:
        t = k[0]
        if not seg[0][0] + 1e-3 < t < seg[-1][0] - 1e-3: continue
        for w0, w1 in zip(seg, seg[1:]):
            if t <= w1[0]: break
        u = ease((t - w0[0]) / (w1[0] - w0[0]))
        g0, a0, d0, z0 = orig(w0[0]) if w0[1] == O else w0[1]
        g1, a1, d1, z1 = orig(w1[0]) if w1[1] == O else w1[1]
        bd, bz = w1[2] if len(w1) > 2 else (0, 0)
        bump = math.sin(math.pi * u)
        g = [g0[j] + (g1[j] - g0[j]) * u for j in range(3)]
        az = math.radians(a0 + ((a1 - a0 + 180) % 360 - 180) * u)
        dist = d0 + (d1 - d0) * u + bd * bump; z = z0 + (z1 - z0) * u + bz * bump
        new[t] = ([round(g[0] + dist * math.cos(az), 1), round(g[1] + dist * math.sin(az), 1), round(g[2] + z, 1)], [round(v, 1) for v in g])
for k in K:
    if k[0] in new: k[1], k[2] = new[k[0]]
S['fix_long'] = 1
json.dump(S, open(SCHED, 'w'), separators=(',', ':'))
print('fix_long: chiavi camera cambiate', len(new))
