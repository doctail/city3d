"""Dopo `python -m kit build sanfrancisco`: aggiunge in DATA/landmarks.json le sagome che i preset del kit non hanno
(ponti sospesi con pennoni e cavi, piramide Transamerica, orologi del Ferry Building). Idempotente.
Uso: python cities/sanfrancisco/tools/post_build.py [data_dir]"""
import json, math, sys

D = sys.argv[1] if len(sys.argv) > 1 else 'data_sanfrancisco'
LAT0, LON0 = 37.7749, -122.4194
KX, KY = math.cos(math.radians(LAT0)) * 111320, 110540
RUST, RUST_D, GREY, GREY_D, CONC = '#8f4a3c', '#7d4035', '#a9adb0', '#80858a', '#b9b4a8'
STONE = 0.05


def L(lat, lon):
    return ((lon - LON0) * KX, (lat - LAT0) * KY)


class Bridge:
    def __init__(self, name, p0, p1, gz_t=0.5):
        self.name, self.a, self.b = name, L(*p0), L(*p1)
        self.len = math.dist(self.a, self.b)
        self.u = ((self.b[0] - self.a[0]) / self.len, (self.b[1] - self.a[1]) / self.len)
        self.v = (-self.u[1], self.u[0])
        self.gz = [round(v, 1) for v in self.at(gz_t)[:2]]   # tutte le parti alla quota del mare
        self.parts = []

    def at(self, t, off=0.0, z=0.0):
        s = t * self.len
        return (self.a[0] + self.u[0] * s + self.v[0] * off, self.a[1] + self.u[1] * s + self.v[1] * off, z)

    def add(self, y, **k):
        k.update(name=self.name, y=y, gz=self.gz, a=STONE)
        self.parts.append(k)

    def beam(self, p0, p1, w, h, c, y):
        r = lambda p: [round(v, 2) for v in p]
        self.add(y, t='beam', p0=r(p0), p1=r(p1), w=w, h=h, c=c, noshadow=True, cx=(p0[0] + p1[0]) / 2, cy=(p0[1] + p1[1]) / 2)

    def box(self, t, off, along, across, z0, z1, c, y):
        s = t * self.len
        pt = lambda ds, dt: [round(self.a[0] + self.u[0] * (s + ds) + self.v[0] * (off + dt), 2),
                             round(self.a[1] + self.u[1] * (s + ds) + self.v[1] * (off + dt), 2)]
        h, w = along / 2, across / 2
        self.add(y, t='prism', r=[pt(-h, -w), pt(h, -w), pt(h, w), pt(-h, w)], z0=z0, z1=z1, c=c)

    def tower(self, t, top, deck, half, c, y, leg=(13, 10)):
        self.box(t, 0, 34, half * 2 + 26, -2, 7, CONC, y)
        for side in (-half, half):
            for i, (z0, z1, k) in enumerate(((7, deck, 1.0), (deck, top * 0.66, 0.85), (top * 0.66, top, 0.7))):
                self.box(t, side, leg[0] * k, leg[1] * k, z0, z1, c, y + 0.3 * i)
        for z in (deck - 9, top * 0.52, top * 0.68, top * 0.84, top - 7):
            self.box(t, 0, 7, half * 2, z, z + 9, c, y + 0.9)

    def deck(self, deck, half, c, y):
        n = 24
        for i in range(n):
            self.beam(self.at(i / n, 0, deck), self.at((i + 1) / n, 0, deck), half * 2 - 6, 9, c, y + i / n * 0.6)
        for i in range(1, n):
            t = i / n
            if t < 0.08 or t > 0.92: self.box(t, 0, 10, half * 2 - 8, -2, deck - 4, CONC, y)

    def span(self, t0, z0, t1, z1, sag, half, c, y, n=20, hang=None, deck=0.0):
        """cavo parabolico fra (t0, z0) e (t1, z1), freccia `sag` sotto la corda, con pendini fino all'impalcato."""
        zf = lambda u: z0 + (z1 - z0) * u - 4 * sag * u * (1 - u)
        for side in (-half, half):
            for i in range(n):
                u0, u1 = i / n, (i + 1) / n
                self.beam(self.at(t0 + (t1 - t0) * u0, side, zf(u0)), self.at(t0 + (t1 - t0) * u1, side, zf(u1)), 6.5, 6.5, c, y)
            if hang:
                m = int(abs(t1 - t0) * self.len / hang)
                for i in range(1, m):
                    u = i / m
                    if zf(u) - deck > 6: self.beam(self.at(t0 + (t1 - t0) * u, side, deck), self.at(t0 + (t1 - t0) * u, side, zf(u)), 2.2, 2.2, c, y + 0.1)


def golden_gate():
    b = Bridge('Golden Gate south tower', (37.8075, -122.4749), (37.8324, -122.4795))
    north = Bridge('Golden Gate north tower', (37.8075, -122.4749), (37.8324, -122.4795))
    proj = lambda p: ((L(*p)[0] - b.a[0]) * b.u[0] + (L(*p)[1] - b.a[1]) * b.u[1]) / b.len
    t1, t2 = proj((37.8140, -122.4777)), proj((37.8256, -122.4791))
    deck, top, half = 70.0, 232.0, 19.0
    b.tower(t1, top, deck, half, RUST, 1933.6)
    north.gz = b.gz; north.tower(t2, top, deck, half, RUST, 1933.6)
    b.deck(deck, half, RUST_D, 1936.4)
    b.span(t1, top, t2, top, top - deck - 7, half, RUST, 1935.4, n=30, hang=48, deck=deck)
    b.span(0.0, deck, t1, top, 16, half, RUST, 1935.6, n=8, hang=60, deck=deck)
    b.span(t2, top, 1.0, deck, 16, half, RUST, 1935.6, n=8, hang=60, deck=deck)
    return b.parts + north.parts


def bay_bridge():
    p = Bridge('Bay Bridge tower W2', (37.7865, -122.3905), (37.8082, -122.3657))
    q = Bridge('Bay Bridge tower W5', (37.7865, -122.3905), (37.8082, -122.3657))
    q.gz = p.gz
    deck, top, half = 62.0, 160.0, 15.0
    T = (0.13, 0.37, 0.63, 0.87)
    for i, t in enumerate(T): (p if i < 2 else q).tower(t, top, deck, half, GREY, 1933.8, leg=(11, 8))
    p.deck(deck, half, GREY_D, 1936.3)
    p.box(0.5, 0, 46, half * 2 + 14, -2, 105, CONC, 1934.0)   # ancoraggio centrale
    for (a, b_) in ((T[0], T[1]), (T[2], T[3])):
        p.span(a, top, b_, top, top - deck - 6, half, GREY, 1935.2, n=20, hang=48, deck=deck)
    for (a, za, b_, zb) in ((0.0, deck, T[0], top), (T[1], top, 0.5, 100), (0.5, 100, T[2], top), (T[3], top, 1.0, deck)):
        p.span(a, za, b_, zb, 9, half, GREY, 1935.4, n=8, hang=60, deck=deck)
    return p.parts + q.parts


def transamerica(old):
    x, y = L(37.7952, -122.4028)
    ref = dict(name='Transamerica Pyramid', a=STONE, gz=[round(x, 1), round(y, 1)])
    sq = lambda r: [[round(x + dx * r, 2), round(y + dy * r, 2)] for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    out = [dict(ref, t='prism', r=sq(25), z0=0, z1=20, c='#d9d6cc', y=1969.6)]
    n = 24
    for i in range(n):   # fusto piramidale a gradini sottili (finestre in ombra ogni piano doppio)
        z0, z1 = 20 + 205 * i / n, 20 + 205 * (i + 1) / n
        out.append(dict(ref, t='prism', r=sq(24 - 19 * i / n), z0=round(z0, 1), z1=round(z1, 1), c='#eeebe2' if i % 2 else '#d2d0c8', y=1969.6 + 1.2 * i / n))
    for s in (-1, 1):   # le due "ali" dei vani ascensore
        out.append(dict(ref, t='prism', r=[[x + s * 7 - 3.5, y - 6], [x + s * 7 + 3.5, y - 6], [x + s * 7 + 3.5, y + 6], [x + s * 7 - 3.5, y + 6]], z0=120, z1=212, c='#cfccc2', y=1970.9))
    out.append(dict(ref, t='cone', cx=round(x, 2), cy=round(y, 2), r0=6.5, r1=0.4, z0=225, z1=262, seg=4, c='#c4c7c9', y=1971.0))
    return out


def ferry_clock():
    x, y = L(37.7955, -122.3937)
    ref = dict(name='Ferry Building clock tower', a=STONE, gz=[round(x, 1), round(y, 1)])
    sq = lambda r, dx=0, dy=0: [[round(x + dx + i * r, 2), round(y + dy + j * r, 2)] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    out = [dict(ref, t='prism', r=sq(8), z0=14, z1=52, c='#d6ceb9', y=1897.4), dict(ref, t='prism', r=sq(9), z0=52, z1=66, c='#c9bfa8', y=1897.8),
           dict(ref, t='prism', r=sq(6.5), z0=66, z1=78, c='#d6ceb9', y=1898.1), dict(ref, t='cyl', cx=round(x, 2), cy=round(y, 2), rad=4.5, z0=78, z1=87, seg=10, c='#cfc6b0', y=1898.3),
           dict(ref, t='cone', cx=round(x, 2), cy=round(y, 2), r0=4.8, r1=0.3, z0=87, z1=97, seg=10, c='#6f6a66', y=1898.45)]
    for dx, dy in ((9.2, 0), (-9.2, 0), (0, 9.2), (0, -9.2)):   # quadranti scuri
        out.append(dict(ref, t='cyl', cx=round(x + dx * 0.98, 2), cy=round(y + dy * 0.98, 2), rad=1.2, z0=56, z1=64, seg=8, c='#2e2b28', y=1898.4))
    return out


F = f'{D}/landmarks.json'
d = json.load(open(F))
custom = golden_gate() + bay_bridge() + transamerica(None) + ferry_clock()
names = {p['name'] for p in custom}
d['parts'] = [p for p in d['parts'] if p.get('name') not in names] + custom
json.dump(d, open(F, 'w'), separators=(',', ':'))
# le vie di OSM/city sui due ponti stanno a quota zero: una riga chiara sull'acqua sotto l'impalcato. Si tolgono.
from shapely.geometry import LineString, Polygon
RF = f'{D}/roads.json'
decks = [LineString([L(*a), L(*b)]).buffer(60) for a, b in (((37.8080, -122.4750), (37.8320, -122.4794)), ((37.7885, -122.3882), (37.8082, -122.3657)))]
roads = json.load(open(RF))
keep = [r for r in roads if not any(dk.contains(Polygon(r['r']).representative_point()) for dk in decks)]
json.dump(keep, open(RF, 'w'), separators=(',', ':'))
print('post_build: vie sotto i ponti tolte', len(roads) - len(keep))
# lastre piatte dei due ponti rimaste in DATA (le rifa' questo script in quota)
BF = f'{D}/bridges.json'
json.dump([q for q in json.load(open(BF)) if q.get('name') not in ('Golden Gate Bridge', 'Bay Bridge, west span')], open(BF, 'w'), separators=(',', ':'))
# ricostruzione dopo il 1906: dal 1908, cosi' le macerie grigie restano in vista (i blocchi per anno mostravano subito le case nuove)
BL = f'{D}/buildings.json'
bl = json.load(open(BL))
for b in bl:
    if 'y_kit0' in b and 1906.2 < b['y'] < 1908.0: b['y'] = round(1908.0 + (b['y'] - 1906.3), 3)
# blocchi per anno (bin del city json): anni di nascita e demolizione al multiplo successivo, cosi' il predecessore sparisce
# proprio quando compare il blocco nuovo (sovrapposti = tetti neri). bin 3 per stare nel budget dei cambi (bin 1 = 1,7 h).
B = float(json.load(open('city_sanfrancisco.json')).get('bin', 4))
up = lambda v: float(B * math.ceil(v / B))
for b in bl:
    if 1849 < b['y'] < 9000: b['y'] = up(b['y'])
json.dump(bl, open(BL, 'w'))
HF = f'{D}/hist.json'
hh = json.load(open(HF))
# incendio del 1906: il fronte avanza in tre giorni (18-21 aprile): prima SoMa e il centro dal porto e Hayes Valley, poi
# Chinatown/Nob Hill/Mission verso ovest, per ultimi North Beach e Russian Hill. Chiazze di 130 m per un fronte irregolare.
import random
Y0, Y1 = 1906.295, 1906.3045
ORIG = [(L(37.7885, -122.3955), 0.0), (L(37.7765, -122.4230), 0.14)]
rnd = random.Random(1906); cell = {}


def front(r):
    x, y = sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r)
    k = (int((x + y * 0.3) // 130), int((y - x * 0.3) // 130))
    if k not in cell: cell[k] = rnd.uniform(-0.07, 0.07)
    f = min(s + math.dist((x, y), o) / 3900 for o, s in ORIG)
    if y > L(37.7990, 0)[1]: f = max(f, 0.66 + (y - L(37.7990, 0)[1]) / 4000)
    elif y < L(37.7660, 0)[1]: f = max(f, 0.45 + (L(37.7660, 0)[1] - y) / 4000)
    return round(Y0 + (Y1 - Y0) * min(0.97, max(0.0, f + cell[k])), 5)


n_fire = 0
for b in hh:
    if 1906.28 < b.get('d', 99999) < 1906.33: b['d'] = front(b['r']); n_fire += 1
print('post_build: edifici nel fronte 1906', n_fire)
for b in hh:
    if 1849 < b['y'] < 9000: b['y'] = up(b['y'])
    if b.get('d', 99999) < 9000 and not 1906.28 < b['d'] < 1906.33: b['d'] = up(b['d'])
json.dump(hh, open(HF, 'w'))
# strade: compaiono con gli edifici accanto (nel 1849 solo il villaggio e i suoi sentieri, non la griglia intera sul terreno vuoto)
import numpy as np
from shapely.geometry import Point
from shapely.strtree import STRtree
born = [b for n in ('buildings', 'hist') for b in json.load(open(f'{D}/{n}.json')) if b['y'] < 9000]
pts = [Point(sum(p[0] for p in b['r']) / len(b['r']), sum(p[1] for p in b['r']) / len(b['r'])) for b in born]
ys = np.array([min(b['y'], b.get('y_kit0', b['y'])) for b in born]); tree = STRtree(pts)
roads = json.load(open(RF)); late = 0
for r in roads:
    r.setdefault('y0', r['y'])
    c = Polygon(r['r']).representative_point()
    for rad in (30, 90):
        hit = tree.query(c, predicate='dwithin', distance=rad)
        if len(hit): r['y'] = max(r['y0'], float(ys[hit].min())); break
    else:
        r['y'] = max(r['y0'], 1900.0)
    late += r['y'] > r['y0']
json.dump(roads, open(RF, 'w'), separators=(',', ':'))
print('post_build: vie ritardate', late)
print('post_build: parti', len(d['parts']), 'di cui fatte a mano', len(custom))
# Niente laghi come buchi nella terra (con il rilievo diventavano crateri): i fori interni si chiudono.
land_ = json.load(open(f'{D}/land.json'))
for q_ in land_:
    if isinstance(q_, dict): q_['holes'] = []
json.dump(land_, open(f'{D}/land.json', 'w'), separators=(',', ':'))
# laghi e bacini a quota zero nel rilievo (buchi neri a cratere): quota interpolata dai bordi
import numpy as np
from scipy import ndimage
import shapely
z_ = np.load(f'{D}/dem.npz'); DEM = z_['D'].astype(float); X0, Y0, CL = float(z_['x0']), float(z_['y0']), float(z_['cell'])
inner = unary_union_ = None
from shapely.ops import unary_union
inner = unary_union([Polygon(q_['ext'] if isinstance(q_, dict) else q_).buffer(0) for q_ in land_]).buffer(-60)
low = DEM <= 1.0
yy, xx = np.nonzero(low); ins = shapely.contains_xy(inner, X0 + xx * CL, Y0 + yy * CL)
cand = np.zeros_like(low); cand[yy[ins], xx[ins]] = True
lab, nl = ndimage.label(cand); fill = np.zeros_like(low)
for i_, sl_ in enumerate(ndimage.find_objects(lab), 1):
    sl2 = tuple(slice(max(0, s.start - 4), s.stop + 4) for s in sl_); m_ = lab[sl2] == i_
    ring_ = ndimage.binary_dilation(m_, iterations=3) & ~m_
    if ring_.any() and np.median(DEM[sl2][ring_]) > 8.0: fill[sl2] |= ndimage.binary_dilation(m_, iterations=2)
for _ in range(800):
    av = ndimage.uniform_filter(DEM, 3); DEM[fill] = av[fill]
kw = {k_: z_[k_] for k_ in z_.files}; kw['D'] = DEM.astype(z_['D'].dtype); np.savez_compressed(f'{D}/dem.npz', **kw)
print('post_build: rilievo, celle di lago riempite', int(fill.sum()))
# 1849: paese piu' piccolo e sparso; nella Yerba Buena Cove niente vie ne' case prima della colmata (1851)
import random as _rn
PLAZA = L(37.7949, -122.4056); PH_ = json.load(open(f'{D}/landphases.json'))
cove_ = unary_union([Polygon(q_['r']).buffer(8) for q_ in PH_ if 'Cove' in q_.get('name', '')])
for n_ in ('buildings', 'hist', 'roads'):
    B_ = json.load(open(f'{D}/{n_}.json')); r_ = _rn.Random(1849); late_ = 0
    for b_ in B_:
        if b_['y'] >= 1851.0: continue
        g_ = Polygon(b_['r']).buffer(0); c_ = g_.representative_point(); far_ = math.dist((c_.x, c_.y), PLAZA)
        new_ = None
        if g_.intersects(cove_): new_ = 1851.1
        elif b_["y"] < 1849.6 and far_ < 1600 and r_.random() > (0.3 if far_ < 220 else 0.1 if far_ < 450 else 0.04): new_ = 1851.02 + 0.3 * r_.random()
        if new_ is None: continue
        if 'd' in b_: new_ = min(new_, b_['d'] - 0.05)
        if new_ > b_['y']: b_['y'] = round(new_, 3); late_ += 1
    json.dump(B_, open(f'{D}/{n_}.json', 'w')); print('post_build: 1849 rimandati', n_, late_)
# Alcatraz: scogli a terrazze (l'isola non e' un foglio piatto) e il forte del 1854-1909 (cittadella e cannoni).
from shapely.geometry import LineString
isl = Polygon([(-514, 5919), (-411, 5938), (-376, 5905), (-183, 5784), (-100, 5618), (-105, 5601), (-174, 5565), (-215, 5566), (-271, 5618), (-438, 5728), (-516, 5896)])
d = json.load(open(F))
if not any(x.get('name') == 'Alcatraz rock' for x in d['parts']):
    for x in d['parts']:
        if x.get('name', '').startswith('Alcatraz'):
            for k_ in ('z0', 'z1', 'zb'):
                if k_ in x: x[k_] += 12.0
    gz_ = [round(isl.centroid.x, 1), round(isl.centroid.y, 1)]
    def add(name, g, z0, z1, c, y, die=None):
        q = dict(t='prism', name=name, a=STONE, y=y, gz=gz_, r=[[round(a, 2), round(b, 2)] for a, b in list(g.exterior.coords)[:-1]], z0=z0, z1=z1, c=c)
        if die: q['d'] = die
        d['parts'].append(q)
    for off, z0, z1, c in ((-4, -2.0, 4.0, '#8a7f6c'), (-13, 4.0, 8.0, '#968a74'), (-24, 8.0, 12.0, '#a2967f')):
        g = isl.buffer(off, join_style=1).simplify(4)
        for h_ in (g.geoms if g.geom_type == 'MultiPolygon' else [g]): add('Alcatraz rock', h_, z0, z1, c, 0)
    cx_, cy_ = L(37.8267, -122.4230); ang = math.radians(-40); ux, uy = math.cos(ang), math.sin(ang)
    def box(du, dv, l, w):
        x, y = cx_ + ux * du - uy * dv, cy_ + uy * du + ux * dv
        return Polygon([(x + ux * a - uy * b, y + uy * a + ux * b) for a, b in ((-l / 2, -w / 2), (l / 2, -w / 2), (l / 2, w / 2), (-l / 2, w / 2))])
    add('Alcatraz fort', box(0, 0, 62, 30), 12.0, 24.0, '#9b7560', 1854.0, 1909.0)
    add('Alcatraz fort', box(0, 0, 66, 34), 24.0, 25.2, '#b8ad9b', 1854.3, 1909.0)
    rim = isl.buffer(-15).exterior
    for i_ in range(18):   # cannoni sul bordo: basamento chiaro e canna scura verso il mare
        pt = rim.interpolate(i_ / 18, normalized=True); ox, oy = pt.x - isl.centroid.x, pt.y - isl.centroid.y; n_ = math.hypot(ox, oy) or 1; ox, oy = ox / n_, oy / n_
        add('Alcatraz fort', pt.buffer(5, resolution=2), 8.0, 13.0, '#b8ad9b', 1854.0, 1909.0)
        add('Alcatraz fort', LineString([(pt.x, pt.y), (pt.x + ox * 11, pt.y + oy * 11)]).buffer(1.3, cap_style=2), 13.0, 15.5, '#2e2c2a', 1854.6, 1909.0)
    json.dump(d, open(F, 'w'), separators=(',', ':'))
    print('post_build: Alcatraz scogli e forte')
# parco del Golden Gate: il bosco sulle dune dal 1871 (non quando arrivano le case)
CF = 'city_sanfrancisco.json'; C_ = json.load(open(CF)); C_['parks_fixed'] = [[-8100, -1250, -2300, 20, 1875.0]]; C_['phase_seam'] = 6.0
json.dump(C_, open(CF, 'w'), separators=(',', ':'))
# moli: gli edifici oltre la riva (solo lungo il porto) poggiano su un impalcato collegato a terra, non galleggiano;
# Pier 48/50 non prima del 1920; le vie che restano nell'acqua si tolgono.
from shapely.ops import unary_union, nearest_points
from shapely.prepared import prep
LAND = unary_union([(Polygon(q['ext'], q.get('holes', [])) if isinstance(q, dict) else Polygon(q)).buffer(0) for q in json.load(open(f'{D}/land.json'))])
LAND = LAND.buffer(45, join_style=2).buffer(-45, join_style=2)
dry = prep(LAND.buffer(15))
bl = json.load(open(f'{D}/buildings.json'))
p50 = L(37.7735, -122.3829)
piers = []
for b in bl:
    if b['y'] >= 9000: continue
    q = Polygon(b['r']).buffer(0); c = q.representative_point()
    if dry.intersects(c): continue
    if math.dist((c.x, c.y), p50) < 450 and b['y'] < 1920: b['y'] = 1920.0
    piers.append((b['y'], q, c))
json.dump(bl, open(f'{D}/buildings.json', 'w'))
decks_p = []
for y, q, c in piers:
    shore = nearest_points(LAND, c)[0]
    deck = unary_union([q.buffer(7, join_style=2), LineString([(c.x, c.y), (shore.x, shore.y)]).buffer(6, cap_style=2)]).simplify(1.5)
    for g in (deck.geoms if deck.geom_type == 'MultiPolygon' else [deck]):
        decks_p.append((y, g, shore))
d = json.load(open(F))
d['parts'] = [x for x in d['parts'] if x.get('name') != 'Pier deck']
for y, g, sh in decks_p:
    d['parts'].append(dict(t='prism', name='Pier deck', a=STONE, y=y, gz=[round(sh.x, 1), round(sh.y, 1)],
                           r=[[round(x, 2), round(z, 2)] for x, z in list(g.exterior.coords)[:-1]], z0=-1.0, z1=0.35, c='#8d8577'))
json.dump(d, open(F, 'w'), separators=(',', ':'))
roads = json.load(open(RF))
keep = [r for r in roads if dry.intersects(Polygon(r['r']).representative_point())]
json.dump(keep, open(RF, 'w'), separators=(',', ':'))
print('post_build: moli', len(piers), 'vie in acqua tolte', len(roads) - len(keep))
# anni dello schedule durante l'incendio: salgono in modo continuo (tre giorni), non a due scatti
SF = 'schedule_sanfrancisco.json'
S = json.load(open(SF)); ys_ = S['years']
ta = next(t for t, y in ys_ if y >= 1906.2935); tb = next(t for t, y in ys_ if y >= 1906.32)
keys = [k for k in ys_ if k[0] < ta + 1.0] + [[ta + 2.0, 1906.2952], [tb - 0.6, 1906.3048], [tb, 1906.33]] + [k for k in ys_ if k[0] > tb + 0.01]
S['years'] = keys
json.dump(S, open(SF, 'w'), separators=(',', ':'))
print('post_build: incendio negli anni dello schedule fra', round(ta, 1), 'e', round(tb, 1), 's')
# ogni scheda deve inquadrare il suo soggetto: dove la regia generale lo lascia fuori campo, la camera (stesso angolo) si
# allontana un poco (max 1,35x) e si sposta verso il soggetto, con passaggi morbidi (niente scatti fra una scheda e l'altra).
ST = json.load(open('cities/sanfrancisco/story.json'))
TG = {c['title']: c.get('target') for c in ST['montaggio']['cards']}
HERO = {t for h in ST['regia']['orbit']['hero'] for t in h['titles']}
cam = S.get('cam0') or S['cam']; S['cam0'] = cam
ct = np.array([k[0] for k in cam]); pos = np.array([k[1] for k in cam], float); tgt = np.array([k[2] for k in cam], float)
grid = np.arange(0.0, S['duration'] + 0.01, 0.25)
P = np.column_stack([np.interp(grid, ct, pos[:, i]) for i in range(3)]); T = np.column_stack([np.interp(grid, ct, tgt[:, i]) for i in range(3)])
keys_t, keys_v = [0.0], [(0.0, 0.0, 1.0)]
for c in S['cards']:
    spec = TG.get(c['title']) or ''
    if not spec.startswith('area:') or c['title'] in HERO:   # schede su monumento/incendio: l'inquadratura della regia resta com'e'
        keys_t += [c['t_in'], c['t_out']]; keys_v += [(0.0, 0.0, 1.0)] * 2; continue
    a = json.loads(spec[5:]); q = L(a[0], a[1])
    m = (grid >= c['t_in']) & (grid <= c['t_out'])
    dist = float(np.linalg.norm(P[m] - T[m], axis=1).mean()); look = T[m].mean(axis=0)
    dx, dy = q[0] - look[0], q[1] - look[1]; off = math.hypot(dx, dy); ok = 0.2 * dist
    z = min(1.35, max(1.0, off / (0.42 * dist))) if off > ok else 1.0
    k = max(0.0, off - ok * z) / off if off > 1 else 0.0
    keys_t += [c['t_in'], c['t_out']]; keys_v += [(dx * k, dy * k, z)] * 2
end = (S.get('end_plan') or {}).get('recap'); end = end[0] if end else S['duration']
keys_t += [max(end, keys_t[-1] + 4.0), S['duration'] + 4.0]; keys_v += [(0.0, 0.0, 1.0)] * 2
V = np.column_stack([np.interp(grid, keys_t, [v[i] for v in keys_v]) for i in range(3)])
ker = np.exp(-0.5 * (np.arange(-24, 25) / 9.0) ** 2); ker /= ker.sum()
V = np.column_stack([np.convolve(np.pad(V[:, i], 24, mode='edge'), ker, 'valid') for i in range(3)])
# dove lo spostamento farebbe sparire la citta' (acqua, parchi vuoti) si torna verso la regia generale
sys.path.insert(0, '.')
from kit import view_gate as VG
PTS = VG.points(D); Yk = np.array(S['years'], float); yr = np.interp(grid, Yk[:, 0], Yk[:, 1])
for it in range(4):
    w = np.ones(len(grid))
    for i in range(0, len(grid), 2):
        if np.abs(V[i, :2]).max() < 50: continue
        nt = T[i] + (V[i, 0], V[i, 1], 0.0)
        if VG.coverage(PTS, yr[i], nt + (P[i] - T[i]) * V[i, 2], nt, 35) < VG.THR * 1.5: w[max(0, i - 12):i + 13] = 0.55
    if w.min() == 1.0: break
    w = np.convolve(np.pad(w, 24, mode='edge'), ker, 'valid')
    V[:, 0] *= w; V[:, 1] *= w; V[:, 2] = 1 + (V[:, 2] - 1) * w
out = []
for k_, (p_, t_) in enumerate(zip(pos, tgt)):
    dx, dy, z = (float(np.interp(ct[k_], grid, V[:, i])) for i in range(3))
    nt = t_ + (dx, dy, 0.0); np_ = nt + (p_ - t_) * z
    out.append([cam[k_][0], [round(float(v), 1) for v in np_], [round(float(v), 1) for v in nt]] + cam[k_][3:])
# le inquadrature dedicate (regia.orbit.hero) restano quelle: la scheda vicina non le trascina
W_ = np.zeros(len(grid))
for c in S['cards']:
    if c['title'] in HERO: W_ = np.maximum(W_, np.clip(np.minimum((grid - (c['t_in'] - 1.0)) / 1.5, (c['t_out'] + 1.0 - grid) / 1.5), 0.0, 1.0))
for k_, key in enumerate(out):
    w_ = float(np.interp(ct[k_], grid, W_)); w_ = w_ * w_ * (3 - 2 * w_)
    for j_, raw in ((1, pos[k_]), (2, tgt[k_])): key[j_] = [round(float(v * (1 - w_) + r_ * w_), 1) for v, r_ in zip(key[j_], raw)]
S['cam'] = out
json.dump(S, open(SF, 'w'), separators=(',', ':'))
sp = np.linalg.norm(np.diff(V[:, :2], axis=0), axis=1) / 0.25
print('post_build: camera sulle schede, spostamento massimo %.0f m, velocita\' massima %.0f m/s' % (np.abs(V[:, :2]).max(), sp.max()))
