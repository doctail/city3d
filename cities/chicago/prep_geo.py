# Chicago: acqua/terra, parchi, strade, ferrovie e ponti -> DATA/{land,parks,roads,bridges}.json. Stessa origine di prep_chicago.py.
# Uso: python prep_geo.py RAW_DIR DATA_DIR   (DATA_DIR con buildings.json; RAW: zip TIGER + o_roads.json, o_parks.json, o_navy.json, vedi DATI.md)
import io, json, math, os, sys, zipfile, collections
import numpy as np, shapely, shapefile
from shapely.geometry import shape, Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize, transform
from shapely.prepared import prep
from shapely.strtree import STRtree
from scipy.spatial import cKDTree
RAW, DATA = sys.argv[1], sys.argv[2]
LAT0, LON0 = 41.8819, -87.6278; KX = math.cos(math.radians(LAT0)) * 111320; KY = 110540
def loc(g): return transform(lambda x, y, z=None: ((np.asarray(x) - LON0) * KX, (np.asarray(y) - LAT0) * KY), g)
def shp(name):
    zf = zipfile.ZipFile(os.path.join(RAW, name + '.zip'))
    return shapefile.Reader(shp=io.BytesIO(zf.read(name + '.shp')), dbf=io.BytesIO(zf.read(name + '.dbf')), shx=io.BytesIO(zf.read(name + '.shx')))
def polys(g): return [q for q in getattr(g, 'geoms', [g]) if isinstance(q, Polygon) and not q.is_empty]
def ring(c): return [[round(x, 1), round(y, 1)] for x, y in list(c)[:-1]]
def tri(q): return [ring(t.exterior.coords) for t in shapely.constrained_delaunay_triangles(q).geoms if t.area > 0.05]
def save(n, o): json.dump(o, open(os.path.join(DATA, n + '.json'), 'w'), separators=(',', ':'))
# ---- terra = contee (TIGER 500k) meno AREAWATER, riquadro +-40 km ----
CO = ['17031', '17043', '17097', '17197', '18089']; BOX = box(-40000, -40000, 40000, 40000)
land = unary_union([loc(shape(s.shape.__geo_interface__)) for s in shp('cb_2023_us_county_500k').iterShapeRecords() if s.record['GEOID'] in CO]).intersection(BOX)
water = []
for c in CO:
    for s in shp(f'tl_2023_{c}_areawater').iterShapes():
        g = loc(shape(s.__geo_interface__))
        if g.intersects(BOX): water.append(g.buffer(0))
W = unary_union(water); land = land.difference(W)
# Navy Pier (contorno OSM, way 24800238): molo storico del 1916, nei dati Census e' acqua
NP = unary_union([p for e in json.load(open(os.path.join(RAW, 'o_navy.json')))['elements'] if e.get('id') == 24800238
                  for p in [Polygon([((n['lon'] - LON0) * KX, (n['lat'] - LAT0) * KY) for n in e['geometry']])]])
assert NP.area > 1000, 'Navy Pier mancante'
land = unary_union([land, NP.buffer(2)]).simplify(1.0)
L = [q for q in polys(land) if q.area > 500]
save('land', [{'ext': ring(q.exterior.coords), 'holes': [ring(h.coords) for h in q.interiors if Polygon(h).area > 200]} for q in L])
land = unary_union(L); LP = prep(land)
B = json.load(open(os.path.join(DATA, 'buildings.json')))
C = np.array([np.mean(b['r'], axis=0) for b in B]); BY = np.array([b['y'] for b in B], float); bt = cKDTree(C)
# edifici sull'acqua: via (regola: 0). Su Navy Pier restano, con anno 1916
keep = []; tolti = []
for b, c in zip(B, C):
    p = Point(c)
    if NP.buffer(5).contains(p): b['y'] = 1916 if b['h'] < 30 else b['y']; keep.append(b)   # le torri all'ingresso (Lake Point) tengono il loro anno
    elif LP.contains(p): keep.append(b)
    else: tolti.append(b)
B = keep; save('buildings', B)
C = np.array([np.mean(b['r'], axis=0) for b in B]); BY = np.array([b['y'] for b in B], float); bt = cKDTree(C)
def urban_year(x, y):
    for rad in (120, 300):
        ii = bt.query_ball_point([x, y], rad)
        if len(ii) >= 3: return float(np.percentile(BY[ii], 20))
    d, i = bt.query([x, y], distance_upper_bound=700)
    return float(BY[i]) if i < len(BY) else None
def geoms(e):
    ws = [e['geometry']] if 'geometry' in e else [m['geometry'] for m in e.get('members', []) if m.get('role') == 'outer' and 'geometry' in m]
    return [LineString([((n['lon'] - LON0) * KX, (n['lat'] - LAT0) * KY) for n in w]) for w in ws if len(w) > 1]
def osm(f): return json.load(open(os.path.join(RAW, f)))['elements']
# ---- parchi ----
pk = [p for e in osm('o_parks.json') for p in polygonize(unary_union(geoms(e))) if p.area > 1500]
PK = unary_union(pk).intersection(land).simplify(1.5)
save('parks', [r for q in polys(PK) if q.area > 1500 for r in ([ring(q.exterior.coords)] if not q.interiors else tri(q))])
# ---- strade e ferrovie (anno = 20o percentile degli edifici vicini, +2) e ponti (tratti bridge sull'acqua) ----
WID = {'motorway': 22, 'trunk': 18, 'primary': 16, 'secondary': 13, 'tertiary': 11, 'residential': 8, 'unclassified': 8, 'motorway_link': 9, 'trunk_link': 9, 'primary_link': 9}
wet = box(-12000, -12000, 12000, 12000).difference(land); WP = prep(wet)
quads = collections.defaultdict(list); br = []; st = collections.Counter()
# la maglia stradale fino al 1871 era gia' tracciata: non aspetta le case di oggi (senza, il fronte lago sud e' una massa di tetti)
PLAT = [(prep(Polygon([((lo - LON0) * KX, (la - LAT0) * KY) for la, lo in z])), y) for z, y in (
    ([[41.9110, -87.6670], [41.9110, -87.6270], [41.8850, -87.6210], [41.8530, -87.6200], [41.8530, -87.6670]], 1850),
    ([[41.9250, -87.6870], [41.9250, -87.6330], [41.8920, -87.6120], [41.8230, -87.6030], [41.8230, -87.6870]], 1862))]
for e in osm('o_roads.json'):
    t = e.get('tags', {}); rail = 'railway' in t; w = 6 if rail else WID.get(t.get('highway'), 8)
    for g in geoms(e):
        ys = [v for v in (urban_year(*g.interpolate(f, normalized=True).coords[0]) for f in (0.2, 0.5, 0.8)) if v is not None]
        if not ys: st['senza_anno_saltate'] += 1; continue
        y = 1960 if t.get('highway', '').startswith('motorway') else min(2026, int(np.median(ys)) + 2) // 2 * 2   # autostrade urbane: 1955-62
        if not rail and not t.get('highway', '').startswith('motorway'):
            y = min(y, next((py for pz, py in PLAT if pz.contains(g.interpolate(0.5, normalized=True))), y))
        if t.get('bridge') not in (None, 'no') and WP.intersects(g): br.append((g.buffer(w / 2 + 1, cap_style=2), y)); st['ponti'] += 1; continue
        for p, q in zip(g.coords, g.coords[1:]):
            s = LineString([p, q])
            if s.length < 1 or math.hypot(*s.coords[0]) > 10200 or not LP.contains(s.interpolate(0.5, normalized=True)): continue
            quads[(y, int(rail))].append(s.buffer(w / 2, cap_style=3))
save('bridges', [{'r': ring(q.exterior.coords), 'y': int(y)} for g, y in br for q in polys(g) if q.area >= 5])
TILE = 1500.0; roads = []
for rail in (0, 1):
    keys = sorted(k for k in quads if k[1] == rail); U = {k: unary_union(quads[k]).intersection(land).simplify(0.4) for k in keys}
    for ix in range(-8, 8):
        for iy in range(-8, 8):
            tb = box(ix * TILE, iy * TILE, (ix + 1) * TILE, (iy + 1) * TILE); done = Polygon()
            for k in keys:
                if not U[k].intersects(tb): continue
                u = U[k].intersection(tb)
                if done.area: u = u.difference(done)
                if u.is_empty: continue
                done = unary_union([done, u])
                roads += [{'r': r, 'y': k[0], 'rail': rail} for q in polys(u) if q.area >= 5 for r in tri(q)]
save('roads', roads)
# ---- controllo: edifici con il centro in acqua (dopo la pulizia) ----
M = {'edifici': len(B), 'edifici_su_acqua_tolti': len(tolti), 'edifici_su_acqua': sum(not LP.contains(Point(c)) for c in C),
     'terra_poligoni': len(L), 'parchi': len(polys(PK)), 'strade_triangoli': len(roads), **st}
json.dump(M, open(os.path.join(DATA, 'misure_geo.json'), 'w'), indent=1)
json.dump([], open(os.path.join(RAW, 'su_acqua.json'), 'w'))
print(json.dumps(M))
