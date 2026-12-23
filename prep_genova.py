# Genova, dati per build_render.py (adattato da prep_roma.py).
# Edifici di oggi da OSM. Anno di costruzione:
#   1) centro storico: Comune di Genova, "Centro Storico: epoca prevalente edifici" (CC BY 4.0), classi per SECOLO (XII..XX): anno estratto a caso nel secolo
#   2) fuori: ISTAT 2011 sezioni di censimento (E8..E16), estratto a caso con le proporzioni della sezione
# Uscite in DATA: buildings.json, roads.json, land.json, parks.json, dem.npz, year_stats.json
# Uso: python prep_genova.py RAW_DIR DATA_DIR city_genova.json
#      python prep_genova.py --coast file.osm.pbf RAW_DIR/coast.json     (tutta la linea di costa dell'estratto)
import json, math, sys, os, random, csv, glob, collections
import numpy as np

if sys.argv[1] == '--coast':
    import osmium
    class C(osmium.SimpleHandler):
        L = []
        def way(self, w):
            if w.tags.get('natural') != 'coastline': return
            pts = [[n.location.lon, n.location.lat] for n in w.nodes if n.location.valid()]
            if len(pts) > 1: self.L.append(pts)
    h = C(); h.apply_file(sys.argv[2], locations=True, idx='flex_mem')
    json.dump(h.L, open(sys.argv[3], 'w')); print('[coast] tratti', len(h.L)); sys.exit()

import shapefile, pyproj, rasterio
from shapely.geometry import shape, Polygon, Point, box, LineString
from shapely.ops import unary_union, polygonize, substring, transform as stransform
from shapely.strtree import STRtree
from shapely.prepared import prep
from shapely import contains_xy
from scipy import ndimage
from scipy.spatial import cKDTree

SRC, DATA, CFG = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
os.makedirs(DATA, exist_ok=True)
LAT0, LON0 = CFG['lat0'], CFG['lon0']; KX = math.cos(math.radians(LAT0)) * 111320; KY = 110540
R = CFG.get('radius_m', 10000); HALF = CFG.get('land_half_m', 40000)
def loc_xy(lon, lat): return ((np.asarray(lon) - LON0) * KX, (np.asarray(lat) - LAT0) * KY)
def loc(g): return stransform(lambda x, y, z=None: loc_xy(x, y), g)
rnd = random.Random(7)
CLIP = box(-R, -R, R, R)

# ---------- terra e acqua (il mare in OSM non e' un poligono: si ricava dalla linea di costa, terra a sinistra) ----------
BOX = box(-HALF, -HALF, HALF, HALF)
segs = []
for co in json.load(open(f'{SRC}/coast.json')):
    c = loc(LineString(co)).intersection(BOX)
    for g in getattr(c, 'geoms', [c]):
        if g.geom_type == 'LineString' and g.length > 1: segs.append(g)
polys = list(polygonize(unary_union(segs + [BOX.exterior])))
sp = []
for g in segs:
    cs = list(g.coords)
    for (x0, y0), (x1, y1) in zip(cs, cs[1:]):
        d = math.hypot(x1 - x0, y1 - y0)
        if d >= 0.5: sp.append(((x0 + x1) / 2, (y0 + y1) / 2, -(y1 - y0) / d, (x1 - x0) / d))
kt = cKDTree([a[:2] for a in sp])
landp = []
for pg in polys:
    votes = tot = 0
    n = min(max(8, int(pg.exterior.length // 400)), 40)
    for k in range(n):
        pt = pg.exterior.interpolate((k + 0.5) / n, normalized=True)
        d, i = kt.query((pt.x, pt.y))
        if d > 1.0: continue
        a = sp[i]; votes += 1 if pg.contains(Point(a[0] + 3 * a[2], a[1] + 3 * a[3])) else -1; tot += 1
    if (tot and votes > 0) or (not tot and pg.area > 1e8): landp.append(pg)
E = json.load(open(f'{SRC}/osm_env.geojson'))['features']
water, parks = [], []
for ft in E:
    p = ft['properties']
    if p.get('natural') == 'coastline' or ft['geometry']['type'] not in ('Polygon', 'MultiPolygon'): continue
    g = loc(shape(ft['geometry'])).buffer(0)
    if g.is_empty: continue
    if p.get('natural') == 'water' or p.get('waterway') == 'riverbank' or p.get('landuse') in ('basin', 'reservoir'):
        if g.area > 400: water.append(g)
    elif p.get('leisure') in ('park', 'garden') and g.area > 3000: parks.append(g)
LANDG = unary_union(landp).buffer(0).difference(unary_union(water))
W = BOX.difference(LANDG)
land = []
for q in getattr(LANDG, 'geoms', [LANDG]):
    if q.geom_type != 'Polygon' or q.area < 100: continue
    q = q.simplify(1.0)
    land.append({'ext': [[round(x, 1), round(y, 1)] for x, y in list(q.exterior.coords)[:-1]],
                 'holes': [[[round(x, 1), round(y, 1)] for x, y in list(h.coords)[:-1]] for h in q.interiors if Polygon(h).area > 100]})
json.dump(land, open(f'{DATA}/land.json', 'w'))
pk = [[[round(x, 1), round(y, 1)] for x, y in list(q.simplify(2).exterior.coords)[:-1]]
      for g in parks for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > 3000]
json.dump(pk, open(f'{DATA}/parks.json', 'w'))
print('[prep] costa', len(segs), 'poligoni terra', len(landp), '/', len(polys), '| terra nel raggio %.0f%%' % (100 * LANDG.intersection(CLIP).area / CLIP.area), '| parchi', len(pk), flush=True)

# ---------- centro storico: epoca per secolo ----------
SEC = {'XII secolo': (1100, 1199), 'XIII secolo': (1200, 1299), 'XIV secolo': (1300, 1399), 'XV secolo': (1400, 1499),
       'XVI secolo': (1500, 1599), 'XVII secolo': (1600, 1699), 'XVIII secolo': (1700, 1799), 'XIX secolo': (1800, 1899), 'XX secolo': (1900, 1999)}
base = glob.glob(f'{SRC}/epoca_cs/*.shp')[0][:-4]
tc = pyproj.Transformer.from_crs(pyproj.CRS.from_wkt(open(base + '.prj').read()), 4326, always_xy=True)
rd = shapefile.Reader(base, encoding='latin-1')
cs_g, cs_c = [], []
for sr in rd.iterShapeRecords():
    k = sr.record['EPOCA']
    if k not in SEC: continue
    g = stransform(lambda x, y, z=None: loc_xy(*tc.transform(x, y)), shape(sr.shape.__geo_interface__)).buffer(0)
    if not g.is_empty: cs_g.append(g); cs_c.append(k)
cs_tree = STRtree(cs_g)
CS_AREA = unary_union([g.buffer(12) for g in cs_g])
print('[prep] centro storico: poligoni con secolo', len(cs_g), 'su', len(rd), flush=True)
def cs_year(pt):
    idx = cs_tree.query(pt, predicate='within')
    if len(idx) == 0:
        i = int(cs_tree.nearest(pt))
        if cs_g[i].distance(pt) > (40 if CS_AREA.contains(pt) else 5): return None
        idx = [i]
    a, b = SEC[cs_c[int(idx[0])]]
    return rnd.uniform(a, b + 0.99)

# ---------- ISTAT: sezioni con epoche ----------
EP = [('E8', 1600, 1918), ('E9', 1919, 1945), ('E10', 1946, 1960), ('E11', 1961, 1970), ('E12', 1971, 1980),
      ('E13', 1981, 1990), ('E14', 1991, 2000), ('E15', 2001, 2005), ('E16', 2006, 2011)]
cnt = {}
f = glob.glob(f'{SRC}/istat_dati/Sezioni*/R07_indicatori_2011_sezioni.csv')[0]
for row in csv.DictReader(open(f, encoding='latin-1'), delimiter=';'):
    try: v = [int(row[k] or 0) for k, _, _ in EP]
    except ValueError: continue
    if sum(v): cnt[int(row['SEZ2011'])] = v
shp_path = glob.glob(f'{SRC}/istat_basi/*/*.shp')[0]
utm = pyproj.Transformer.from_crs(pyproj.CRS.from_wkt(open(shp_path[:-4] + '.prj').read()), 4326, always_xy=True)
shp = shapefile.Reader(shp_path, encoding='latin-1')
fi = [f_[0] for f_ in shp.fields[1:]].index('SEZ2011')
sez_g, sez_v = [], []
bb_lon = (LON0 - (R + 2000) / KX, LON0 + (R + 2000) / KX); bb_lat = (LAT0 - (R + 2000) / KY, LAT0 + (R + 2000) / KY)
for sr in shp.iterShapeRecords():
    sid = int(sr.record[fi])
    if sid not in cnt: continue
    x0, y0, x1, y1 = sr.shape.bbox
    lo, la = utm.transform((x0 + x1) / 2, (y0 + y1) / 2)
    if not (bb_lon[0] < lo < bb_lon[1] and bb_lat[0] < la < bb_lat[1]): continue
    g = stransform(lambda x, y, z=None: loc_xy(*utm.transform(x, y)), shape(sr.shape.__geo_interface__)).buffer(0)
    if g.is_empty: continue
    sez_g.append(g); sez_v.append(cnt[sid])
tree = STRtree(sez_g)
print('[prep] sezioni ISTAT', len(sez_g), flush=True)

# ASSUNZIONE (non e' un dato): ISTAT dice solo "prima del 1919"; fuori dal centro storico lo si distribuisce cosi'
def pre1919_year(): return rnd.uniform(1600, 1840) if rnd.random() < 0.15 else rnd.uniform(1840, 1918.99)

def istat_year(c):
    idx = tree.query(c, predicate='within')
    if len(idx) == 0:
        idx = tree.query(c.buffer(80), predicate='intersects')
        if len(idx) == 0: return None
    v = sez_v[int(idx[0])]; u = rnd.random() * sum(v)
    for (k, a, b), n in zip(EP, v):
        if u < n: break
        u -= n
    return pre1919_year() if k == 'E8' else rnd.uniform(a, b + 0.99)

def era_h(y, t):
    if t.get('height'):
        try: return float(str(t['height']).split()[0].replace(',', '.'))
        except ValueError: pass
    if t.get('building:levels'):
        try: return float(t['building:levels']) * 3.3 + 1.5
        except ValueError: pass
    if y < 1500: return rnd.uniform(11, 18)
    if y < 1870: return rnd.uniform(13, 21)
    if y < 1960: return rnd.uniform(15, 23)
    if y < 1990: return rnd.uniform(18, 28)
    return rnd.uniform(10, 20)

# ---------- edifici ----------
land_prep = prep(LANDG)
out = []; src_n = collections.Counter()
for ft in json.load(open(f'{SRC}/osm_buildings.geojson'))['features']:
    t = ft['properties']
    if t.get('building') in ('roof', 'construction', 'ruins') or 'building:part' in t: continue
    g = loc(shape(ft['geometry']))
    if g.geom_type == 'MultiPolygon': g = max(g.geoms, key=lambda q: q.area)
    if g.geom_type != 'Polygon' or g.area < CFG.get('min_area_m2', 12) or not CLIP.contains(g.centroid): continue
    g = g.simplify(0.6); c = g.centroid
    ring = [[round(x, 2), round(yy, 2)] for x, yy in list(g.exterior.coords)[:-1]]
    if len(ring) < 3: continue
    if not (land_prep.contains(c) and land_prep.contains(Point(*np.mean(ring, 0)))): src_n['scartati_acqua'] += 1; continue
    y = cs_year(c); s = 'comune_cs'
    if y is None: y = istat_year(c); s = 'istat2011'
    if y is None: y = rnd.uniform(1950, 2005); s = 'senza_dato'
    src_n[s] += 1
    out.append({'r': ring, 'h': round(min(era_h(y, t), 120), 1), 'y': round(y, 2)})
json.dump(out, open(f'{DATA}/buildings.json', 'w'))
ys = np.array([b['y'] for b in out])
per = {int(k): int(v) for k, v in zip(*np.unique((ys // 100) * 100, return_counts=True))}
json.dump({'edifici': len(out), 'fonte': dict(src_n), 'per_secolo': per, 'classi_cs': dict(collections.Counter(cs_c))}, open(f'{DATA}/year_stats.json', 'w'), indent=1)
print('[prep] edifici', len(out), dict(src_n), 'per secolo:', per, flush=True)

# ---------- strade: anno = primo edificio vicino (cella 120 m) ----------
CELL = 120; cmin = {}
for b in out:
    k = (int(b['r'][0][0] // CELL), int(b['r'][0][1] // CELL)); cmin[k] = min(cmin.get(k, 9999), b['y'])
WID = {'motorway': 16, 'trunk': 14, 'primary': 11, 'secondary': 9, 'tertiary': 7.5, 'residential': 5.5, 'unclassified': 5,
       'living_street': 4, 'pedestrian': 5, 'service': 3.5, 'motorway_link': 7, 'trunk_link': 7, 'primary_link': 7, 'secondary_link': 6, 'tertiary_link': 6}
roads = []; Wp = prep(W)
for ft in json.load(open(f'{SRC}/osm_roads.geojson'))['features']:
    p = ft['properties']; hw = p.get('highway'); rail = 1 if p.get('railway') else 0
    if not rail and hw not in WID: continue
    if hw == 'service' and rnd.random() < 0.7: continue
    g = loc(shape(ft['geometry']))
    if g.geom_type != 'LineString' or not CLIP.intersects(g): continue
    g = g.simplify(1.5); pts = list(g.coords)
    w = 6.0 if rail else WID[hw]
    y = min(cmin.get((int(x // CELL) + dx, int(yy // CELL) + dy), 9999)
            for x, yy in pts[::max(1, len(pts) // 4)] for dx in (-1, 0, 1) for dy in (-1, 0, 1))
    if y >= 9999: y = 1960 if hw in ('motorway', 'trunk', 'primary', 'motorway_link', 'trunk_link') else 9999
    if rail: y = max(y, 1854)   # ferrovia Torino-Genova, 1853-54
    if y >= 9999: continue
    n_ = max(1, int(g.length // 250) + 1)
    for i in range(n_):
        seg = substring(g, i * g.length / n_, (i + 1) * g.length / n_)
        if seg.length < 1: continue
        q = seg.buffer(w / 2, cap_style=2, join_style=2).simplify(0.5)
        if q.geom_type != 'Polygon' or q.area < 4 or Wp.intersects(q): continue
        roads.append({'r': [[round(x, 1), round(yy, 1)] for x, yy in list(q.exterior.coords)[:-1]], 'y': round(y, 1), 'rail': rail})
json.dump(roads, open(f'{DATA}/roads.json', 'w'))
print('[prep] strade', len(roads), flush=True)

# ---------- rilievo: Copernicus GLO-30 (DSM: apertura morfologica per togliere gli edifici), quota sul mare ----------
C = 30.0; X0 = Y0 = -(R + 3000); n = int(2 * (R + 3000) / C) + 1
gx, gy = np.meshgrid(X0 + np.arange(n) * C, Y0 + np.arange(n) * C)
lon = LON0 + gx / KX; lat = LAT0 + gy / KY
Z = np.zeros(gx.shape)
for tif in glob.glob(f'{SRC}/dem/*.tif'):
    with rasterio.open(tif) as ds:
        cc, rr = ~ds.transform * (lon, lat); cc = np.floor(cc).astype(int); rr = np.floor(rr).astype(int)
        ok = (rr >= 0) & (rr < ds.height) & (cc >= 0) & (cc < ds.width)
        A = ds.read(1); Z[ok] = A[rr[ok], cc[ok]]
Z = ndimage.gaussian_filter(ndimage.grey_opening(Z, size=3), 1.0)
D = CFG.get('dem_exag', 1.2) * np.maximum(Z - CFG.get('dem_base', 2.0), 0)
D[contains_xy(W, gx, gy)] = 0
D = ndimage.gaussian_filter(D, 0.8)
np.savez_compressed(f'{DATA}/dem.npz', D=D.astype(np.float32), x0=X0, y0=Y0, cell=C)
print('[prep] rilievo max %.0f m (esagerato)' % D.max(), flush=True)
