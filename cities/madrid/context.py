#!/usr/bin/env python3
"""Madrid: contesto rurale e cantieri (opt-in: build_render disegna DATA/context.json solo se esiste).
Uso: python3 cities/madrid/context.py data_madrid -> scrive data_madrid/context.json e data_madrid_src/context.json.gz
Voci: ["q", col, y, d, z, anello] piano | ["b", col, y, d, z0, z1, anello] prisma | ["r", col, y, d, z0, h, 4 punti] tetto a capanna |
["t", col, y, d, x, y, r, h] albero; ultimo elemento opzionale in "f": monumento di cui segue l'anno proprio.
Regola: ogni cosa sparisce (d) quando li' compare un edificio vero; niente sull'acqua."""
import sys, json, math, random, gzip
from shapely.geometry import Polygon, Point, LineString, box, MultiPoint
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely.prepared import prep

D = sys.argv[1] if len(sys.argv) > 1 else 'data_madrid'
rnd = random.Random(1561)
land = json.load(open(f'{D}/land.json'))
L = unary_union([(Polygon(r['ext'], r.get('holes', [])) if isinstance(r, dict) else Polygon(r)).buffer(0) for r in land])
PONDS = [Polygon(p) for p in json.load(open('cities/madrid/ponds.json'))]   # laghetti spianati da dem.py, dipinti qui
W = box(-6000, -6000, 6000, 9000).difference(L).union(unary_union(PONDS))   # acqua
WP = prep(W.buffer(3))
# edifici veri (catasto, predecessori, monumenti): anno in cui occupano il posto
occ, yrs = [], []
for f in ('buildings', 'hist'):
    for b in json.load(open(f'{D}/{f}.json')):
        try: g = Polygon(b['r'])
        except Exception: continue
        occ.append(g); yrs.append(float(b.get('y', 2000)))
LMJ = json.load(open(f'{D}/landmarks.json'))['parts']
for p in LMJ:
    if 'r' in p and len(p['r']) > 2 and p.get('z0', 0) < 3:
        occ.append(Polygon(p['r'])); yrs.append(float(p['y']))
for lm_ in json.load(open('cities/madrid/story.json'))['landmarks']:   # dentro il monumento (campo dello stadio, corti) niente campi ne' alberi
    n_ = lm_['name']
    if 'wall' in n_.lower() or n_.startswith('Puente') or not lm_.get('phases'): continue
    pts_ = [c for p in LMJ if p['name'] == n_ and 'r' in p and p.get('z0', 0) < 3 for c in p['r']]
    h_ = MultiPoint(pts_).convex_hull
    if h_.geom_type == 'Polygon': occ.append(h_); yrs.append(float(lm_['phases'][0]['y']))
TR = STRtree(occ)
import numpy as np
z_ = np.load(f'{D}/dem.npz'); DD, gx0, gy0, gc = z_['D'], float(z_['x0']), float(z_['y0']), float(z_['cell'])
gy_, gx_ = np.gradient(DD, gc); SL = np.hypot(gx_, gy_)
def slope(x, y): return float(SL[int(round((y - gy0) / gc)), int(round((x - gx0) / gc))])

def until(g, cap, pad=7.0):
    q = g.buffer(pad)
    ys = [yrs[i] for i in TR.query(q, predicate='intersects')]
    return min([cap] + ys)

items = []
def add(kind, col, y, g_for_test, cap, *rest, follow=None, d=None):
    if WP.intersects(g_for_test): return False
    dd = until(g_for_test, cap) if d is None else d
    if dd <= y + 5 and follow is None: return False
    it = [kind, col, round(y, 1), round(dd, 1), *rest]
    if follow: it.append({'f': follow})
    items.append(it); return True

def ring(g): return [[round(x, 1), round(y, 1)] for x, y in list(g.exterior.coords)[:-1]]

def rect(cx, cy, l, w, a):
    c, s = math.cos(a), math.sin(a)
    return Polygon([(cx + c * u - s * v, cy + s * u + c * v) for u, v in ((-l / 2, -w / 2), (l / 2, -w / 2), (l / 2, w / 2), (-l / 2, w / 2))])

def tree(x, y, yr, cap, col=None, r=None):
    r = r or rnd.uniform(2.6, 4.6)
    add('t', col or rnd.choice(['#4f7a2e', '#5d8a34', '#6b8f3a', '#46692c']), yr, Point(x, y).buffer(r), cap, round(x, 1), round(y, 1), round(r, 1), round(r * rnd.uniform(1.5, 2.3), 1))

def house(x, y, a, yr, cap, l=None):
    l = l or rnd.uniform(9, 17); w = rnd.uniform(6, 9); g = rect(x, y, l, w, a)
    h = rnd.uniform(4, 6.5)
    wall = rnd.choice(['#e8d6b0', '#d9bd8e', '#eee3cb', '#cfa97c']); roof = rnd.choice(['#b4603f', '#a8553a', '#c27650'])
    if add('b', wall, yr, g, cap, 0.0, round(h, 1), ring(g)):
        items.append(['r', roof, items[-1][2], items[-1][3], round(h, 1), round(w * 0.3, 1), ring(rect(x, y, l + 1, w + 1, a))])

# ---------- campagna a parcelle ----------
FIELD = ['#b7a866', '#a9a25c', '#93a14e', '#9fab57', '#bfb06f', '#a0925a', '#88994a', '#ad9861']
FUR = ['#8f7e48', '#76853c', '#a3904f', '#6f8238']
def countryside(cx, cy, R, y0, cap, dens=1.0):
    ang = 0.22
    ca, sa = math.cos(ang), math.sin(ang)
    stepx, stepy = 105, 74
    for i in range(-int(R / stepx) - 1, int(R / stepx) + 2):
        for j in range(-int(R / stepy) - 1, int(R / stepy) + 2):
            u = i * stepx + rnd.uniform(-14, 14) + (j % 3) * 27; v = j * stepy + rnd.uniform(-9, 9)
            x, y = cx + ca * u - sa * v, cy + sa * u + ca * v
            if math.hypot(x - cx, y - cy) > R or rnd.random() > dens: continue
            a = ang + rnd.uniform(-0.12, 0.12) + (math.pi / 2 if rnd.random() < 0.25 else 0)
            l, w = rnd.uniform(62, 98), rnd.uniform(38, 64)
            g = rect(x, y, l, w, a)
            if slope(x, y) > 0.13: continue   # niente campi sulle scarpate: li' si vede il terreno
            kind = rnd.random()
            col = rnd.choice(FIELD)
            if not add('q', col, y0, g, cap, 0.7 + rnd.random() * 0.15, ring(g)): continue
            d = items[-1][3]
            c, s = math.cos(a), math.sin(a)
            if kind < 0.45:   # coltivo a filari
                fc = rnd.choice(FUR); n = int(w // 9)
                for k in range(n):
                    o = -w / 2 + 6 + k * 9
                    q = rect(x - s * o, y + c * o, l - 8, 2.6, a)
                    items.append(['q', fc, y0, d, 1.05, ring(q)])
            elif kind < 0.62:   # orto / frutteto
                for k in range(int(l // 13)):
                    for m in range(int(w // 13)):
                        u2, v2 = -l / 2 + 8 + k * 13, -w / 2 + 8 + m * 13
                        tree(x + c * u2 - s * v2, y + s * u2 + c * v2, y0, d, '#5d8a34', 2.6)
            if rnd.random() < 0.35:   # siepe d'alberi sul confine
                for k in range(int(l // 11)):
                    u2, v2 = -l / 2 + 5 + k * 11 + rnd.uniform(-3, 3), w / 2 + 3
                    tree(x + c * u2 - s * v2, y + s * u2 + c * v2, y0, d)
            if rnd.random() < 0.035:
                house(x + rnd.uniform(-20, 20), y + rnd.uniform(-15, 15), a, y0, d)

countryside(-550, -450, 2900, 800, 1935)                # intorno alla citta' antica, ai ponti e ad Atocha
countryside(1330, 3990, 900, 1700, 1990, 0.85)          # Chamartin (Bernabeu)
countryside(1370, 6650, 900, 1700, 2100, 0.45)          # testata nord (Cuatro Torres)
for _ in range(2200):                                   # alberature moderne intorno alle torri
    a_, r_ = rnd.uniform(0, 6.283), 90 + 750 * rnd.random() ** 0.7
    tree(1370 + r_ * math.cos(a_), 6650 + r_ * math.sin(a_), 1960, 2100)

# ---------- rive del Manzanares: filari e mulini ----------
near = box(-3300, -3300, 900, 1500)
for g in getattr(W, 'geoms', [W]):
    g = g.intersection(near)
    for part in getattr(g, 'geoms', [g]):
        if part.is_empty or part.geom_type != 'Polygon': continue
        line = part.exterior
        for off, gap in ((9, 8.0), (21, 11.0), (36, 17.0)):
            off_l = part.buffer(off).exterior; n = int(off_l.length // gap)
            for k in range(n):
                p = off_l.interpolate(k * gap + rnd.uniform(-3, 3))
                if near.contains(p) and rnd.random() < 0.8: tree(p.x + rnd.uniform(-3, 3), p.y + rnd.uniform(-3, 3), 800, 1945, r=rnd.uniform(3.2, 5.6))
        mill = part.buffer(16).exterior
        for k in range(int(mill.length // 520)):
            p = mill.interpolate(k * 520 + 130); q = mill.interpolate(k * 520 + 160)
            if near.contains(p): house(p.x, p.y, math.atan2(q.y - p.y, q.x - p.x), 900, 1935, l=18)

# ---------- strade di terra verso i ponti e la porta di Atocha, con casali ----------
def road(pts, yr, cap, w=9.0):
    ln = LineString(pts)
    for k in range(int(ln.length // 24) + 1):
        a, b = ln.interpolate(k * 24), ln.interpolate(min(ln.length, k * 24 + 26))
        if a.distance(b) < 1: continue
        an = math.atan2(b.y - a.y, b.x - a.x); g = rect((a.x + b.x) / 2, (a.y + b.y) / 2, a.distance(b) + 2, w, an)
        add('q', '#d9c392', yr, g, cap, 1.25, ring(g))
    for k in range(int(ln.length // 75)):
        p = ln.interpolate(k * 75 + rnd.uniform(0, 40)); q = ln.interpolate(min(ln.length, k * 75 + 50))
        an = math.atan2(q.y - p.y, q.x - p.x); s = rnd.choice([-1, 1]); o = rnd.uniform(16, 34)
        if rnd.random() < 0.6: house(p.x - math.sin(an) * o * s, p.y + math.cos(an) * o * s, an, yr, cap)
        for t_ in range(3):
            tree(p.x + math.sin(an) * 9 * s + t_ * 12 * math.cos(an), p.y - math.cos(an) * 9 * s + t_ * 12 * math.sin(an), yr, cap)

def ends(name):
    pts = [c for p in LMJ if p['name'] == name and 'r' in p for c in p['r']]
    r = MultiPoint(pts).minimum_rotated_rectangle.exterior.coords
    m = [((r[i][0] + r[i + 1][0]) / 2, (r[i][1] + r[i + 1][1]) / 2) for i in range(4)]
    return max(((a, b) for a in m for b in m), key=lambda t: math.dist(*t))

for name, town, yr in (('Puente de Segovia', (-1040, -250), 800), ('Puente de Toledo', (-560, -620), 800)):
    a, b = ends(name)
    if math.dist(a, town) > math.dist(b, town): a, b = b, a
    road([town, (a[0] * 0.8 + town[0] * 0.2, a[1] * 0.8 + town[1] * 0.2), a], yr, 1900)
    ux, uy = (b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)
    road([b, (b[0] + ux * 260, b[1] + uy * 260), (b[0] + ux * 650 - uy * 120, b[1] + uy * 650 + ux * 120)], yr, 1900)
    for end, s in ((a, -1), (b, 1)):
        for _ in range(16):
            x = end[0] + ux * s * rnd.uniform(15, 130) - uy * rnd.choice([-1, 1]) * rnd.uniform(16, 90)
            y = end[1] + uy * s * rnd.uniform(15, 130) + ux * rnd.choice([-1, 1]) * rnd.uniform(16, 90)
            house(x, y, math.atan2(uy, ux) + rnd.uniform(-0.3, 0.3), 900, 1900)
road([(100, -420), (500, -780), (1010, -1120)], 800, 1900)
for _ in range(34):   # casali intorno alla prima Atocha
    x, y = 1100 + rnd.uniform(-260, 260), -1200 + rnd.uniform(-230, 230)
    if math.hypot(x - 1100, y + 1200) > 100: house(x, y, rnd.uniform(-0.2, 0.2) + 0.5, 1700, 1935)

# ---------- 1109: campo almoravide sotto le mura (tradizione del Campo del Moro, S73): tende e stendardi per il tempo del cartello ----------
cx_, cy_ = -1330.0, 215.0
for k in range(90):
    x, y = cx_ + rnd.uniform(-130, 120), cy_ + rnd.uniform(-190, 190)
    a = rnd.uniform(-0.3, 0.3); g = rect(x, y, 11, 8, a)
    if add('r', rnd.choice(['#f2ead8', '#f2ead8', '#d9cdb0', '#a8342c']), 1105, g, 1126, 1.4, 6.5, ring(g), d=1126) and k % 7 == 0:
        add('b', '#5a3a22', 1105, rect(x + 9, y, 0.9, 0.9, 0), 1126, 0.0, 15.0, ring(rect(x + 9, y, 0.9, 0.9, 0)), d=1126)
        add('b', '#a8342c', 1105, rect(x + 12, y, 6, 0.7, 0), 1126, 11.0, 15.0, ring(rect(x + 12, y, 6, 0.7, 0)), d=1126)

# ---------- cantieri: basamento, ponteggi e gru dove il monumento deve ancora salire ----------
story = json.load(open('cities/madrid/story.json'))
for lm in story['landmarks']:
    name = lm['name']
    if name.startswith(('Alcázar', 'Atocha Iron')) or 'wall' in name.lower() or not lm.get('phases'): continue
    parts = [p for p in LMJ if p['name'] == name and 'r' in p]
    if not parts: continue
    hull = MultiPoint([c for p in parts if p.get('z0', 0) < 3 for c in p['r']]).convex_hull
    if hull.geom_type != 'Polygon': continue
    ph = lm['phases'][-1] if name == 'Almudena Cathedral' else lm['phases'][0]
    a, b = float(ph['y']), float(ph['y1']); d = a + 0.7 * (b - a); y0 = a - 0.5
    modern = a > 1930
    wood, stone, crane = ('#8d9096', '#bdb8ae', '#e8a21c') if modern else ('#8a6236', '#d8cdb4', '#6f4a26')
    H = min(30.0, max(10.0, max(float(p.get('z1') or 0) for p in parts) * 0.45))
    def put(kind, col, g, *rest):
        for q in getattr(g, 'geoms', [g]):
            if q.is_empty or q.geom_type != 'Polygon' or WP.intersects(q): continue
            items.append([kind, col, round(y0, 2), round(d, 2), *rest, ring(q), {'f': name}])
    put('b', stone, hull.difference(W.buffer(4)), 0.0, 1.4)
    edge = hull.buffer(3.5, join_style=2).exterior
    n = max(8, int(edge.length // 9))
    pts = [edge.interpolate(edge.length * k / n) for k in range(n)]
    for k, p in enumerate(pts):
        put('b', wood, rect(p.x, p.y, 1.1, 1.1, 0), 0.0, round(H * rnd.uniform(0.85, 1.1), 1))
        q = pts[(k + 1) % n]; an = math.atan2(q.y - p.y, q.x - p.x)
        for lv in (0.4, 0.75):
            put('b', wood, rect((p.x + q.x) / 2, (p.y + q.y) / 2, p.distance(q), 1.0, an), round(H * lv, 1), round(H * lv + 0.6, 1))
    c = hull.centroid; mnx, mny, mxx, mxy = hull.bounds
    for sx, sy in ((mnx - 9, mny - 9), (mxx + 9, mxy + 9)):
        ch = H * 1.7; an = math.atan2(c.y - sy, c.x - sx); jl = math.dist((sx, sy), (c.x, c.y)) * 0.7
        put('b', crane, rect(sx, sy, 2.2, 2.2, 0), 0.0, round(ch, 1))
        put('b', crane, rect(sx + math.cos(an) * jl / 2, sy + math.sin(an) * jl / 2, jl, 1.4, an), round(ch, 1), round(ch + 1.4, 1))
        put('b', wood, rect(sx + math.cos(an) * jl, sy + math.sin(an) * jl, 0.5, 0.5, 0), round(ch * 0.55, 1), round(ch, 1))
    for _ in range(14):   # pietre e legname accatastati
        p = hull.buffer(rnd.uniform(9, 20)).exterior.interpolate(rnd.random(), normalized=True)
        put('b', rnd.choice([stone, wood]), rect(p.x, p.y, rnd.uniform(4, 9), rnd.uniform(2, 4), rnd.random() * 3), 0.0, round(rnd.uniform(1.2, 3), 1))

js = json.dumps(items, separators=(',', ':'))
open(f'{D}/context.json', 'w').write(js)
with open('data_madrid_src/context.json.gz', 'wb') as f: f.write(gzip.compress(js.encode(), 9, mtime=0))
import collections
print('contesto', len(items), dict(collections.Counter(i[0] for i in items)))

# ---------- scarpate e versanti: tinta di terra e macchie, perche' il rilievo si legga (pendenza dal DEM, cities/madrid/dem.py) ----------
from shapely import constrained_delaunay_triangles
n0 = len(items)
for lo_, col_ in ((0.15, '#94884e'), (0.27, '#7f6b41')):
    cells = [box(gx0 + (j - 0.5) * gc, gy0 + (i - 0.5) * gc, gx0 + (j + 0.5) * gc, gy0 + (i + 0.5) * gc)
             for i, j in zip(*np.nonzero(SL > lo_)) if math.hypot(gx0 + j * gc + 700, gy0 + i * gc + 300) < 3000]
    reg = unary_union(cells).buffer(35).buffer(-38).simplify(12).difference(W.buffer(5))
    for part in getattr(reg, 'geoms', [reg]):
        if part.is_empty or part.area < 4000: continue
        bx0, by0, bx1, by1 = part.bounds
        for i in range(int((bx1 - bx0) // 60) + 1):
            for j in range(int((by1 - by0) // 60) + 1):
                piece = part.intersection(box(bx0 + i * 60, by0 + j * 60, bx0 + i * 60 + 60, by0 + j * 60 + 60))
                for q in getattr(piece, 'geoms', [piece]):
                    if q.is_empty or q.geom_type != 'Polygon' or q.area < 30: continue
                    zz = 0.9 if lo_ < 0.2 else 1.0
                    for t in constrained_delaunay_triangles(q).geoms:
                        if t.area > 4: add('q', col_, 800, t, 2100, zz, ring(t))
                    for _ in range(int(q.area // 1100)):
                        x, y = q.bounds[0] + rnd.random() * (q.bounds[2] - q.bounds[0]), q.bounds[1] + rnd.random() * (q.bounds[3] - q.bounds[1])
                        if q.contains(Point(x, y)): tree(x, y, 800, 2100, rnd.choice(['#566b2c', '#68732f', '#4d6129']), rnd.uniform(1.8, 3.4))
for q in PONDS:   # sponda di sabbia e specchio d'acqua (il lago della Casa de Campo nasce nel Cinquecento)
    for col_, g_, z_ in (('#b9a77c', q.buffer(9).simplify(4), 1.35), ('#47656f', q.simplify(3), 1.6)):
        items.append(['q', col_, 1560, 2100, z_, ring(g_)])
js = json.dumps(items, separators=(',', ':'))
open(f'{D}/context.json', 'w').write(js)
with open('data_madrid_src/context.json.gz', 'wb') as f: f.write(gzip.compress(js.encode(), 9, mtime=0))
print('con versanti', len(items), '(+%d)' % (len(items) - n0))
