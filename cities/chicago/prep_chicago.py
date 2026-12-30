# Chicago, dati edifici: DATA/buildings.json [{r (anello locale m, aperto), h, y}], raggio 10 km da State & Madison.
# Uso: python prep_chicago.py RAW_DIR DATA_DIR   (RAW: g10.geojson, b.csv, s.csv, res/con/com/par.csv, osmg.json; vedi DATI.md)
import csv, json, math, os, re, sys, collections, random, gzip
import numpy as np
from scipy.spatial import cKDTree
from shapely.geometry import shape, Polygon, Point
from shapely.ops import unary_union
from shapely.strtree import STRtree
from pyproj import Transformer
RAW, DATA = sys.argv[1], sys.argv[2]; os.makedirs(DATA, exist_ok=True)
LAT0, LON0 = 41.8819, -87.6278; KX = math.cos(math.radians(LAT0)) * 111320; KY = 110540
rnd = random.Random(3)
def num(s):
    try: return float(re.sub(r'[^\d.\-]', '', str(s).split(';')[0]))
    except: return 0.0
def rd(f): return csv.DictReader(open(os.path.join(RAW, f)))
def loc(c): return [((x - LON0) * KX, (y - LAT0) * KY) for x, y in c]
# ---- anni Cook per particella (pin10) ----
CY = {}
def add(p, y):
    y = int(num(y)); k = re.sub(r'\D', '', p)[:10]
    if 1830 <= y <= 2026 and len(k) == 10: CY[k] = min(y, CY.get(k, 9999))
for f in ('res.csv', 'con.csv'):
    for r in rd(f): add(r['pin'], r['char_yrblt'])
for r in rd('com.csv'):
    for p in (r['keypin'] + ',' + r['pins']).split(','): add(p.strip(), r['yearbuilt'])
P = {r['pin10']: (num(r['x_3435']), num(r['y_3435'])) for r in rd('par.csv') if r['x_3435']}
PK = list(P); pt = cKDTree([P[k] for k in PK])
XY = {r['bldg_id']: (num(r['x_coord']), num(r['y_coord'])) for r in rd('b.csv')}
def cook(x, y, R=80):
    d, i = pt.query((x, y), distance_upper_bound=R)
    return CY.get(PK[i], 0) if d < R else 0
# ---- sagome comunali ----
B = []; st = collections.Counter()
for f in json.load(open(os.path.join(RAW, 'g10.geojson')))['features']:
    p, g = f['properties'], f['geometry']
    if not g: st['senza_geometria'] += 1; continue
    a, sq = num(p.get('shape_area')), num(p.get('bldg_sq_fo'))
    if a < 800 and sq == 0: st['scartati_garage'] += 1; continue
    y = int(num(p.get('year_built'))); src = 'sagoma'
    if not 1830 <= y <= 2026:
        y = cook(*XY.get(p['bldg_id'], (0, 0))) if a >= 800 else 0; src = 'cook' if y else 'vicini'
    h = num(p.get('stories')) * 3.3
    for q in (lambda s: list(s.geoms) if s.geom_type == 'MultiPolygon' else [s])(shape(g)):
        ring = Polygon(loc(q.exterior.coords)).simplify(0.5)
        if ring.area >= 12: B.append(dict(p=ring, h=h, y=y, src=src))
# ---- torri OSM (sagoma e altezza) ----
def poly(e):
    ways = [e['geometry']] if 'geometry' in e else [m['geometry'] for m in e.get('members', []) if m.get('role') == 'outer' and 'geometry' in m]
    from shapely.ops import polygonize, linemerge
    from shapely.geometry import LineString
    L = [LineString(loc([(n['lon'], n['lat']) for n in w])) for w in ways if len(w) > 1]
    out = list(polygonize(unary_union(L))) if L else []
    return max(out, key=lambda q: q.area) if out else None
O = []
for e in json.load(open(os.path.join(RAW, 'osmg.json')))['elements']:
    t = e.get('tags', {}); g = poly(e)
    if g is None or t.get('building') == 'construction' or g.centroid.distance(Point(0, 0)) > 10000: continue
    h = num(t.get('height')) or num(t.get('building:levels')) * 3.3
    sd = (re.findall(r'(?:18|19|20)\d\d', t.get('start_date', '')) or [''])[0]
    O.append(dict(p=g.simplify(0.5), h=h, sd=int(sd or 0), name=t.get('name', ''), part='building' not in t))
O.sort(key=lambda o: (o['part'], -o['p'].area))
T = []
for o in O:
    d = next((u for u in T if u['p'].buffer(3).intersection(o['p']).area > 0.5 * min(o['p'].area, u['p'].area)), None)
    if d: d['h'] = max(d['h'], o['h']); d['sd'] = d['sd'] or o['sd']; d['name'] = d['name'] or o['name']
    else: T.append(o)
# anno e altezza architettonica verificati: CTBUH (skyscrapercenter.com/city/chicago, solo completati) -> torri_ctbuh.csv
CT = [r for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'torri_ctbuh.csv'))) if r['lat']]
CTP = [Point((float(r['lon']) - LON0) * KX, (float(r['lat']) - LAT0) * KY) for r in CT]
used = set()
for o in T:   # T e' ordinato per grandezza: a ogni torre il CTBUH piu' vicino, preferendo altezza simile
    near = [(CTP[i].distance(o['p']) + abs(num(CT[i]['altezza_m']) - o['h']), i) for i in range(len(CT)) if i not in used and CTP[i].distance(o['p']) < 60]
    if near:
        i = min(near)[1]
        if abs(num(CT[i]['altezza_m']) - o['h']) < max(60, 0.35 * o['h']):
            used.add(i); o['ct'] = CT[i]; o['name'] = CT[i]['nome']; o['h'] = num(CT[i]['altezza_m']) or o['h']
# parti senza CTBUH che sono pezzi di una torre gia' presa, o alte >=150 m ma ignote al CTBUH: scartate (restano le sagome comunali)
big = [o for o in T if 'ct' in o]
T = [o for o in T if 'ct' in o or not (any(o['p'].distance(u['p']) < 30 for u in big) and not o['name']) and not (o['h'] >= 150 and not o['name']) and not o['name'].startswith('400 Lake Shore')]
inv = Transformer.from_crs(4326, 3435, always_xy=True)
tree = STRtree([b['p'] for b in B]); drop = set(); rows = []
for o in T:
    c = o['p'].representative_point(); lon, lat = LON0 + c.x / KX, LAT0 + c.y / KY
    hit = [i for i in tree.query(o['p']) if B[i]['p'].intersection(o['p']).area > 0.4 * min(B[i]['p'].area, o['p'].area)]
    drop.update(hit)
    tid = f'{lat:.4f}_{lon:.4f}'
    old = max(hit, key=lambda i: B[i]['p'].intersection(o['p']).area) if hit else None
    sag = B[old] if old is not None and B[old]['h'] >= 0.5 * o['h'] and B[old]['src'] == 'sagoma' else None
    ck = cook(*inv.transform(lon, lat), R=200)
    if 'ct' in o: y, src = int(o['ct']['anno']), 'ctbuh'
    elif o['sd']: y, src = o['sd'], 'osm'
    elif sag: y, src = sag['y'], 'sagoma'
    elif ck: y, src = ck, 'cook'
    else: y, src = 0, 'vicini'
    o.update(y=y, src=src, id=tid, lat=lat, lon=lon); st['torri'] += 1
    rows.append(o)
st['sagome_sostituite'] = len(drop)
B = [b for i, b in enumerate(B) if i not in drop] + [dict(p=o['p'], h=o['h'], y=o['y'], src='ctbuh' if 'ct' in o else o['src']) for o in T]
bt = STRtree([b['p'] for b in B]); extra = 0
for i, r in enumerate(CT):
    if i in used or num(r['altezza_m']) < 100 or CTP[i].distance(Point(0, 0)) > 10000: continue
    near = [j for j in bt.query(CTP[i].buffer(40)) if B[j]['p'].distance(CTP[i]) < 35 and B[j]['src'] != 'ctbuh']
    if not near: st['ctbuh_senza_sagoma'] += 1; continue
    j = max(near, key=lambda j: (B[j]['p'].distance(CTP[i]) == 0, B[j]['p'].area))
    B[j] = dict(p=B[j]['p'], h=num(r['altezza_m']), y=int(r['anno']), src='ctbuh'); extra += 1
st['ctbuh_su_sagoma'] = extra
# ---- anni e altezze mancanti: mediana dei 6 vicini entro 150 m (poi il piu' vicino) ----
C = np.array([(b['p'].centroid.x, b['p'].centroid.y) for b in B])
for key, jit, flag in (('y', 2, 'anno_stimato'), ('h', 0, 'altezza_stimata')):
    V = np.array([b[key] for b in B], float); k = V > 0; tree2 = cKDTree(C[k]); kv = V[k]
    for i in np.where(~k)[0]:
        d, ix = tree2.query(C[i], k=6, distance_upper_bound=150); ok = ix[d < np.inf]
        v = float(np.median(kv[ok])) if len(ok) else float(kv[tree2.query(C[i])[1]])
        B[i][key] = min(2026, int(round(v)) + rnd.randint(-jit, jit)) if key == 'y' else round(v, 1)
        st[flag] += 1
# ---- anni tondi/segnaposto (stesso metodo di prep_nyc.py) ----
cnt = collections.Counter(b['y'] for b in B)
def ratio(v): return cnt.get(v, 0) / max(1.0, float(np.median([cnt.get(v + d, 0) for d in (-4, -3, -2, -1, 1, 2, 3, 4)])))
SP = {v: (20 if ratio(v) > 20 else 8) for v in cnt if ratio(v) > 4 and cnt[v] > 1000}
for b in B:
    if b['src'] in ('ctbuh', 'osm'): continue
    v = b['y']
    if v in SP: b['y'] = min(2026, v + rnd.randint(-SP[v], SP[v]))
    elif v % 10 == 0: b['y'] = min(2026, v + rnd.randint(-5, 4))
out = []
for b in B:
    r = [[round(x, 1), round(y, 1)] for x, y in list(b['p'].exterior.coords)[:-1]]
    out.append({'r': r, 'h': round(float(b['h']), 1), 'y': int(b['y'])})
json.dump(out, open(os.path.join(DATA, 'buildings.json'), 'w'), separators=(',', ':'))
src = collections.Counter(b['src'] for b in B)
M = {'edifici': len(out), 'fonte_anno': dict(src), 'picchi_spalmati': SP, **st,
     'anno_min_max': [min(o['y'] for o in out), max(o['y'] for o in out)],
     'decenni': dict(sorted(collections.Counter(o['y'] // 10 * 10 for o in out).items())),
     'h_max': max(o['h'] for o in out)}
json.dump(M, open(os.path.join(DATA, 'misure_chicago.json'), 'w'), indent=1)
tb = out[-len(T):]; idx = {id(o): k for k, o in enumerate(T)}
M['torri_con_ctbuh'] = len(used)
json.dump(M, open(os.path.join(DATA, 'misure_chicago.json'), 'w'), indent=1)
with open(os.path.join(DATA, 'torri.csv'), 'w') as f:
    w = csv.writer(f); w.writerow(['nome', 'lat', 'lon', 'altezza_m', 'anno', 'fonte_anno'])
    for o in sorted(rows, key=lambda o: -o['h']):
        w.writerow([o['name'], round(o['lat'], 5), round(o['lon'], 5), round(o['h']), tb[idx[id(o)]]['y'], o['src']])
print(json.dumps(M))
