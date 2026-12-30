# Venezia, dati per build_render.py (formato di prep_genova.py). Fonte: Overture Maps (OSM, ODbL).
#   terra  = terraferma (da linea di costa) MENO laguna, mare, canali e rii: le isole sono i buchi della laguna
#   anni   = STIMA per zona (story.history.zones) e per bonifica (story.history.water): nessun dato per edificio
#   rilievo = piatto (la laguna e' piatta; il DSM contiene gli edifici): terra ~1,5 m sopra l'acqua
# Uscite in DATA: buildings.json, roads.json, bridges.json, land.json, parks.json, dem.npz, year_stats.json
# Uso: python prep_venezia.py RAW_DIR DATA_DIR cities/venezia/story.json
import collections, json, math, os, random, sys
import numpy as np
import pyarrow.parquet as pq
import shapely
from shapely.geometry import Polygon, Point, box, LineString
from shapely.ops import unary_union, substring, transform as stransform
from shapely.prepared import prep

SRC, DATA, ST = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
os.makedirs(DATA, exist_ok=True)
C = ST['city']; LAT0, LON0, R = C['lat0'], C['lon0'], C.get('radius_m', 9000)
KX = math.cos(math.radians(LAT0)) * 111320; KY = 110540
rnd = random.Random(7)
HALF = 22000; BOX = box(-HALF, -HALF, HALF, HALF); CLIP = box(-R, -R, R, R)
def loc(g): return shapely.transform(g, lambda a: (a - (LON0, LAT0)) * (KX, KY))
def L(lat, lon): return ((lon - LON0) * KX, (lat - LAT0) * KY)
def load(n):
    t = pq.read_table(f'{SRC}/{n}.parquet'); d = {c: t[c].to_pylist() for c in t.column_names}
    d['g'] = shapely.from_wkb(d.pop('geometry')); return d
def polys(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and not q.is_empty]
def rr(q, nd=1): return [[round(x, nd), round(y, nd)] for x, y in list(q.exterior.coords)[:-1]]

# ---------- terra e acqua ----------
LND, WAT = load('land'), load('water')
main = [loc(g) for g, s, c in zip(LND['g'], LND['subtype'], LND['class']) if s == 'land' and c == 'land']
assert main, 'manca il poligono della terraferma'
main = unary_union([shapely.make_valid(g).intersection(BOX) for g in main])
wet, lines = [], []
for g, c in zip(WAT['g'], WAT['class']):
    if g.geom_type.endswith('Polygon'):
        if c in ('lagoon', 'ocean', 'canal', 'river', 'water', 'basin', 'pond', 'reservoir', 'stream', 'moat', 'lake'):
            wet.append(shapely.make_valid(loc(g)).intersection(BOX))
    elif g.geom_type == 'LineString' and c in ('canal', 'tidal_channel', 'moat'):
        lines.append(loc(g))
LANDG = main.difference(unary_union(wet))
CITY_BOX = box(*L(45.39, 12.28), *L(45.50, 12.45))     # isole: qui i rii sono linee, si allargano a 6 m
lines = [l for l in lines if CITY_BOX.intersects(l)]
LANDG = LANDG.difference(unary_union([l.buffer(3.0, cap_style=2) for l in lines]))
LANDG = unary_union([q for q in polys(shapely.make_valid(LANDG)) if q.area > 150])
land = []
for q in polys(LANDG):
    s = q.simplify(0.7 if CITY_BOX.intersects(q) and q.distance(Point(0, 0)) < 5000 else 6.0)
    for p in polys(shapely.make_valid(s)):
        if p.area < 150: continue
        land.append({'ext': rr(p), 'holes': [[[round(x, 1), round(y, 1)] for x, y in list(h.coords)[:-1]] for h in p.interiors if Polygon(h).area > 30]})
json.dump(land, open(f'{DATA}/land.json', 'w'))
LANDG = unary_union([shapely.make_valid(Polygon(r['ext'], r['holes'])) for r in land])
LP = prep(LANDG)
# terra a tasselli di 400 m: intersezioni veloci (un solo multipoligono enorme costava ore)
def tiles(g, x0, y0, x1, y1):
    if g.is_empty: return
    if max(x1 - x0, y1 - y0) <= 400 or shapely.get_num_coordinates(g) < 80: yield g; return
    for bx in (((x0, y0, (x0 + x1) / 2, y1), ((x0 + x1) / 2, y0, x1, y1)) if x1 - x0 >= y1 - y0 else ((x0, y0, x1, (y0 + y1) / 2), (x0, (y0 + y1) / 2, x1, y1))):
        yield from tiles(shapely.clip_by_rect(g, *bx), *bx)
TL = [p for t in tiles(LANDG, -HALF, -HALF, HALF, HALF) for p in polys(shapely.make_valid(t))]
TT = shapely.STRtree(TL)
def on_land(q): return sum(q.intersection(TL[i]).area for i in TT.query(q))
print('[prep] terra: poligoni', len(land), '| rii-linea', len(lines), flush=True)

# ---------- zone e bonifiche della story ----------
Z = []
for z in ST['history']['zones']:
    p = Polygon([L(*pt) for pt in z['ring']]).buffer(0); Z.append((p, prep(p), z['born'], z['name']))
Z.sort(key=lambda q: q[2][0])
WR = [(Polygon([L(*pt) for pt in w['ring']]).buffer(0), float(w['from']), w['name']) for w in ST['history']['water']]
SPAN = {'Stazione Marittima port': (1880, 1970), "Sant'Elena reclaimed land": (1925, 1960), 'Tronchetto island': (1960, 2000), 'Sacca Fisola': (1962, 1985)}

def pick(u, table):
    for p, a, b in table:
        if u < p: return rnd.uniform(a, b)
        u -= p
    return rnd.uniform(table[-1][1], table[-1][2])

def year_of(c):
    """(anno STIMATO, etichetta)."""
    for p, y0, nm in WR:
        if p.contains(c):
            a, b = SPAN.get(nm, (y0, y0 + 40)); return rnd.uniform(max(a, y0) + 0.3, b), 'bonifica'
    z = next((q for q in Z if q[1].contains(c)), None)
    lon, lat = LON0 + c.x / KX, LAT0 + c.y / KY
    if z is None:
        d, i = min((q[0].distance(c), k) for k, q in enumerate(Z))
        if d < 130: z = Z[i]
    if z:
        b0, b1 = z[2]; base = rnd.uniform(b0, b1)
        y = pick(rnd.random(), [(0.07, base, base + 150), (0.30, 1300, 1500), (0.43, 1500, 1800), (0.12, 1800, 1920), (0.08, 1920, 2000)])
        return max(y, base + rnd.uniform(0, 30)), 'zona'
    if lat < 45.433 and lon > 12.352: return pick(rnd.random(), [(0.03, 1500, 1850), (0.45, 1880, 1945), (0.52, 1945, 2000)]), 'lido'
    if lat > 45.473 and lon > 12.39: return pick(rnd.random(), [(0.15, 1100, 1400), (0.45, 1400, 1800), (0.40, 1800, 1990)]), 'burano'
    if (lon < 12.295 and lat > 45.435) or lat > 45.49: return pick(rnd.random(), [(0.05, 1700, 1880), (0.20, 1880, 1945), (0.75, 1945, 2005)]), 'terraferma'
    if abs(c.x) < 3500 and abs(c.y) < 2500: return pick(rnd.random(), [(0.45, 1500, 1800), (0.35, 1800, 1920), (0.20, 1920, 2000)]), 'margine_centro'
    return pick(rnd.random(), [(0.25, 1500, 1850), (0.35, 1850, 1945), (0.40, 1945, 2005)]), 'isole'

# ---------- edifici ----------
B = load('building'); out = []; src = collections.Counter()
for g, h, nf in zip(B['g'], B['height'], B['num_floors']):
    g = loc(g)
    if g.geom_type == 'MultiPolygon': g = max(g.geoms, key=lambda q: q.area)
    if g.geom_type != 'Polygon' or g.area < 12 or not CLIP.contains(g.centroid): continue
    g = g.simplify(0.6); c = g.centroid; ring = rr(g, 2)
    if len(ring) < 3: continue
    if not (LP.contains(c) and LP.contains(Point(*np.mean(ring, 0))) and on_land(g.buffer(0)) > 0.6 * g.area):
        src['scartati_acqua'] += 1; continue
    y, s = year_of(c); src[s] += 1
    if h: hh = float(h)
    elif nf: hh = nf * 3.3 + 1.5
    else: hh = rnd.uniform(7, 14) if s in ('zona', 'margine_centro') else rnd.uniform(5, 11)
    out.append({'r': ring, 'h': round(max(3.0, min(hh, 60)), 1), 'y': round(y, 2)})
json.dump(out, open(f'{DATA}/buildings.json', 'w'))

# ---------- strade, calli e ponti: anno = primo edificio vicino (cella 60 m) ----------
CELL = 60; cmin = {}
for b in out:
    k = (int(b['r'][0][0] // CELL), int(b['r'][0][1] // CELL)); cmin[k] = min(cmin.get(k, 9999), b['y'])
def near_year(pts):
    return min((cmin.get((int(x // CELL) + dx, int(y // CELL) + dy), 9999) for x, y in pts for dx in (-1, 0, 1) for dy in (-1, 0, 1)), default=9999)
WID = {'motorway': 14, 'trunk': 12, 'primary': 10, 'secondary': 8, 'tertiary': 7, 'residential': 4.5, 'unclassified': 4.5,
       'living_street': 3.5}   # niente calli/footway: il suolo urbano le fa gia' e i nastri sovrapposti davano quadretti neri
CALLI = {'pedestrian': 3.0, 'footway': 2.2, 'steps': 2.2, 'path': 1.8}    # solo per i ponti
LAGOON_LINKS = [LineString([L(*p) for p in b['line']]) for b in ST['history']['bridges']] + [Point(L(45.43802, 12.33592)).buffer(20)]   # Rialto: monumento + story
S = load('segment'); roads, bridges = [], []
for g, st_, cl, fl in zip(S['g'], S['subtype'], S['class'], S['road_flags']):
    g = loc(g)
    if st_ not in ('road', 'rail') or g.geom_type != 'LineString' or not CLIP.intersects(g) or g.length < 1: continue
    rail = 1 if st_ == 'rail' else 0
    if not rail and cl not in WID and cl not in CALLI: continue
    w = 5.0 if rail else WID.get(cl) or CALLI[cl]
    br = [(f.get('between') or [0, 1]) for f in (fl or []) if 'is_bridge' in (f.get('values') or [])]
    if any('is_tunnel' in (f.get('values') or []) for f in (fl or [])): continue
    for a, b in br:     # ponti corti sui rii; i lunghi (Liberta', Accademia, Costituzione) li fa la story con la loro data
        seg = substring(g, a, b, normalized=True)
        if seg.geom_type != 'LineString' or not 2 < seg.length < 90 or any(l.distance(seg.centroid) < 45 for l in LAGOON_LINKS): continue
        y = near_year(list(seg.coords))
        if y < 9999: bridges.append({'r': rr(seg.buffer(max(w, 3.0) / 2, cap_style=2)), 'y': round(y, 1), 'd': None})
    if cl in CALLI and not rail: continue
    n_ = max(1, int(g.length // 120) + 1)
    for i in range(n_):
        seg = substring(g, i * g.length / n_, (i + 1) * g.length / n_)
        if seg.length < 1: continue
        q = seg.simplify(0.5).buffer(w / 2, cap_style=2, join_style=2).simplify(0.3)
        if q.geom_type != 'Polygon' or q.area < 4 or on_land(q) < 0.85 * q.area: continue
        pts = [seg.interpolate(t, normalized=True).coords[0] for t in (0, 0.5, 1)]
        y = near_year(pts)
        if rail: y = max(y if y < 9999 else 1861.5, 1861.5)
        if y >= 9999: continue
        roads.append({'r': rr(q), 'y': round(y, 1), 'rail': rail})
# piazze e campi: selciato (stesso colore delle strade), uniti per non sovrapporsi
pz = []
for g, c in zip(load('land_use')['g'], load('land_use')['class']):
    if c in ('pedestrian', 'plaza') and g.geom_type.endswith('Polygon'): pz.append(shapely.make_valid(loc(g)))
for q in polys(unary_union([p for p in pz if CLIP.intersects(p)])):
    q = q.simplify(0.5)
    for t in (shapely.constrained_delaunay_triangles(q).geoms if q.interiors else [q]):
        if t.area < 6 or on_land(t) < 0.85 * t.area: continue
        y = near_year(list(t.exterior.coords))
        if y < 9999: roads.append({'r': rr(t), 'y': round(y, 1), 'rail': 0})
json.dump(roads, open(f'{DATA}/roads.json', 'w'))
json.dump(bridges, open(f'{DATA}/bridges.json', 'w'))
for f in ('bridges_orig.json', 'roads_orig.json', 'landphases_orig.json'):
    if os.path.exists(f'{DATA}/{f}'): os.remove(f'{DATA}/{f}')

# ---------- verde ----------
LU = load('land_use'); parks = []
for d, keys in ((LU, ('park', 'garden', 'cemetery')), (LND, ('wood', 'forest'))):
    for g, c in zip(d['g'], d['class']):
        if c not in keys or not g.geom_type.endswith('Polygon'): continue
        v = shapely.make_valid(loc(g))
        q = unary_union([v.intersection(TL[i]) for i in TT.query(v)]) if CLIP.intersects(v) else Polygon()
        parks += [rr(p.simplify(2)) for p in polys(q) if p.area > 1200 and CLIP.contains(p.centroid) and p.simplify(2).geom_type == 'Polygon']
json.dump(parks, open(f'{DATA}/parks.json', 'w'))
cell = 100.0; x0 = -(R + 3000); n = int(-2 * x0 / cell) + 1
np.savez_compressed(f'{DATA}/dem.npz', D=np.zeros((n, n), np.float32), x0=x0, y0=x0, cell=cell)
ys = np.array([b['y'] for b in out])
per = {int(k): int(v) for k, v in zip(*np.unique((ys // 100) * 100, return_counts=True))}
json.dump({'edifici': len(out), 'fonte': dict(src), 'per_secolo_STIMA': per}, open(f'{DATA}/year_stats.json', 'w'), indent=1)
print('[prep] edifici', len(out), dict(src), '| strade', len(roads), '| ponti', len(bridges), '| parchi', len(parks), flush=True)
