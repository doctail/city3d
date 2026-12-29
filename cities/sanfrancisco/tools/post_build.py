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
