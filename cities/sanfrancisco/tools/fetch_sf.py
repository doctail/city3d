# San Francisco: data.sf.gov + Census -> DATA/{buildings,land,parks,roads}.json (formato build_render.py).
# Uso: python fetch_sf.py DATA_DIR
# Sagome+altezze: ynuv-fyni (LiDAR 2010). Anni: roll 2025 wv5m-vpq2 unito per block+lot. Lotti nuovi senza sagoma: acdm-wktn.
import io, json, math, os, sys, time, random, zipfile, collections
import numpy as np, requests, shapefile
from shapely.geometry import shape, LineString, Polygon, MultiPolygon, box
from shapely.ops import unary_union
from scipy.spatial import cKDTree
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
LAT0, LON0 = 37.7749, -122.4194
KX = math.cos(math.radians(LAT0)) * 111320; KY = 110540
def P(c): return [round((c[0] - LON0) * KX, 2), round((c[1] - LAT0) * KY, 2)]
def log(*a): print('[sf]', *a, flush=True)
def soda(rid, select, where=None, lim=50000):
    off = 0
    while True:
        q = {'$select': select, '$limit': lim, '$offset': off, '$order': ':id'}
        if where: q['$where'] = where
        for t in range(5):
            try:
                r = requests.get(f'https://data.sf.gov/resource/{rid}.json', params=q, timeout=300); r.raise_for_status(); rows = r.json(); break
            except Exception as e:
                log('retry', rid, off, e); time.sleep(5 + 10 * t)
        else: raise RuntimeError('download fallito ' + rid)
        yield from rows
        if len(rows) < lim: return
        off += lim
def polys(g):
    if not g: return []
    g = shape(g)
    return [p for p in (g.geoms if isinstance(g, MultiPolygon) else [g]) if isinstance(p, Polygon) and not p.is_empty]
def ring(p, simp=0.000004): return [P(c) for c in list(p.simplify(simp).exterior.coords)[:-1]]
def num(v):
    try: return float(v)
    except (TypeError, ValueError): return 0.0

# anni per particella (i condomini hanno molte righe: anno minimo valido)
years, imp = {}, {}
for r in soda('wv5m-vpq2', 'parcel_number,year_property_built,assessed_improvement_value', "closed_roll_year='2025'"):
    k = r.get('parcel_number'); y = int(num(r.get('year_property_built')))
    if k and 1776 <= y <= 2026: years[k] = min(y, years.get(k, 9999))
    if k: imp[k] = imp.get(k, 0) + num(r.get('assessed_improvement_value'))
log('particelle con anno', len(years))

B, used = [], set()
for r in soda('ynuv-fyni', 'mblr,hgt_median_m,shape', lim=20000):
    k = (r.get('mblr') or '')[2:]; h = num(r.get('hgt_median_m'))
    for p in polys(r.get('shape')):
        pts = ring(p)
        if len(pts) >= 3: B.append({'r': pts, 'h': round(h, 1), 'y': years.get(k, 0), 'k': k})
    used.add(k)
log('sagome', len(B), 'con anno', sum(1 for b in B if b['y']))

# particelle edificate dopo il 2010 senza sagoma LiDAR: un volume sul lotto (arretrato), marcato 'lot'
new = {k for k, y in years.items() if y >= 2010 and k not in used and imp.get(k, 0) > 0}
seen = set(); added = 0
for r in soda('acdm-wktn', 'blklot,mapblklot,shape', lim=20000):
    k = r.get('blklot')
    if k not in new: continue
    for p in polys(r.get('shape')):
        key = (r.get('mapblklot'), round(p.centroid.x, 5), round(p.centroid.y, 5))
        if key in seen: continue
        seen.add(key); q = p.buffer(-0.00003)
        if q.is_empty or q.geom_type != 'Polygon': q = p
        B.append({'r': ring(q), 'h': 18.0, 'y': years[k], 'k': k, 'lot': 1}); added += 1
log('lotti nuovi aggiunti', added)

# de-arrotondamento del picco 1900 (e altri) + anni mancanti dai 6 vicini (stesso metodo di prep_nyc.py)
rnd = random.Random(3)
C = np.array([np.mean(b['r'], axis=0) for b in B])
raw = [b['y'] for b in B]; cnt = collections.Counter(v for v in raw if v)
def ratio(v): return cnt[v] / max(1.0, float(np.median([cnt.get(v + d, 0) for d in (-4, -3, -2, -1, 1, 2, 3, 4)])))
SP = {v: (8 if ratio(v) <= 20 else 12) for v in cnt if ratio(v) > 4 and cnt[v] > 1000}
def spread(v):
    if v == 1900: return rnd.randint(1888, 1905)
    if v == 1906: return rnd.randint(1906, 1909)
    if v in SP: return min(2026, v + rnd.randint(-SP[v], SP[v]))
    if v % 10 == 0: return min(2026, v + rnd.randint(-4, 4))
    return v
Y = np.array([spread(v) if v else 0 for v in raw])
k = Y > 0; tree = cKDTree(C[k]); ky = Y[k]; how = collections.Counter()
for i in np.where(~k)[0]:
    d, ix = tree.query(C[i], k=6, distance_upper_bound=150); ok = ix[d < np.inf]
    if len(ok): Y[i] = int(np.median(ky[ok])) + rnd.randint(-2, 2); how['vicini'] += 1
    else: Y[i] = int(np.median(ky)) + rnd.randint(-3, 3); how['mediana'] += 1
    Y[i] = min(2026, Y[i])
H = np.array([b['h'] for b in B]); hk = H >= 2; ht = cKDTree(C[hk]); hv = H[hk]
for i in np.where(~hk)[0]:
    d, ix = ht.query(C[i], k=6, distance_upper_bound=150); ok = ix[d < np.inf]
    H[i] = float(np.median(hv[ok])) if len(ok) else 7.0
json.dump([{'r': b['r'], 'h': round(float(H[i]), 1), 'y': int(Y[i])} for i, b in enumerate(B) if not Polygon(b['r']).buffer(0).is_empty], open(f'{OUT}/buildings.json', 'w'), separators=(',', ':'))
json.dump({'edifici': len(B), 'con_anno': int(sum(1 for v in raw if v)), 'stimati': dict(how), 'lotti_nuovi': added,
           'prima_1906': int((Y < 1906).sum()), 'h_max': float(H.max()), 'picchi': SP}, open(f'{OUT}/misure_sf.json', 'w'), indent=1)

# strade (anno = 15o percentile degli edifici vicini)
bt = cKDTree(C); roads = []
for r in soda('3psu-pn9h', 'line,active,layer,classcode', lim=20000):
    if not r.get('line') or r.get('active') in (False, 'False', 'false'): continue
    g = shape(r['line'])
    for l in getattr(g, 'geoms', [g]):
        pts = [P(c) for c in l.simplify(0.00001).coords]
        if len(pts) < 2: continue
        d, ix = bt.query(np.mean(pts, axis=0), k=12, distance_upper_bound=250); ok = ix[d < np.inf]
        rib = LineString(pts).buffer(4.5, cap_style='flat', join_style='mitre')
        if rib.geom_type != 'Polygon' or rib.area < 1: continue
        roads.append({'r': [[round(x, 2), round(y, 2)] for x, y in list(rib.exterior.coords)[:-1]], 'y': int(np.percentile(Y[ok], 15)) if len(ok) else 1950, 'rail': 0})
json.dump(roads, open(f'{OUT}/roads.json', 'w'), separators=(',', ':')); log('strade', len(roads))

parks = [ring(p, 0.00002) for r in soda('3nje-yn2u', 'the_geom') for p in polys(r.get('the_geom')) if p.area > 2e-7]
json.dump(parks, open(f'{OUT}/parks.json', 'w')); log('parchi', len(parks))

# terra: contee Census meno le acque
def shp(url):
    base = url.rsplit('/', 1)[1][:-4]
    z = requests.get(url, timeout=300); z.raise_for_status(); zf = zipfile.ZipFile(io.BytesIO(z.content))
    return shapefile.Reader(shp=io.BytesIO(zf.read(base + '.shp')), dbf=io.BytesIO(zf.read(base + '.dbf')))
area = box(LON0 - 0.45, LAT0 - 0.36, LON0 + 0.45, LAT0 + 0.36)
land, ids = [], []
for sr in shp('https://www2.census.gov/geo/tiger/GENZ2023/shp/cb_2023_us_county_500k.zip').iterShapeRecords():
    rec = sr.record.as_dict(); g = shape(sr.shape.__geo_interface__)
    if rec.get('STATEFP') == '06' and g.intersects(area): land.append(g.intersection(area)); ids.append(rec['GEOID'])
water = []
for gid in ids:
    for s in shp(f'https://www2.census.gov/geo/tiger/TIGER2023/AREAWATER/tl_2023_{gid}_areawater.zip').iterShapes():
        g = shape(s.__geo_interface__)
        if g.intersects(area) and g.area > 1e-7: water.append(g.buffer(0))
L = unary_union(land).difference(unary_union(water))
out = []
for q in getattr(L, 'geoms', [L]):
    if not isinstance(q, Polygon) or q.area < 2e-7: continue
    q = q.simplify(0.00004)
    out.append({'ext': [P(c) for c in list(q.exterior.coords)[:-1]], 'holes': [[P(c) for c in list(h.coords)[:-1]] for h in q.interiors if Polygon(h).area > 2e-7]})
json.dump(out, open(f'{OUT}/land.json', 'w'), separators=(',', ':')); log('terra', len(out), 'contee', ids)
log('FATTO')
