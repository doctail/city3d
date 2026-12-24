# Firenze, territorio: rilievo, boschi/oliveti veri (ESA WorldCover 2021, CC BY 4.0), Cascine (1563), viali del Poggi.
# Riscrive in DATA: dem.npz, woods.npz, green.json, parks.json, roads.json (viali). Rilanciabile. Lo chiama prep_firenze.py.
# Uso: python prep_firenze_terr.py RAW_DIR DATA_DIR city_firenze.json
import json, math, sys, os, glob, random
import numpy as np
import shapely
import rasterio
from shapely.geometry import shape, Polygon, box, LineString
from shapely.ops import unary_union, substring, transform as stransform
from shapely import contains_xy
from scipy import ndimage

SRC, DATA, CFG = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
LAT0, LON0 = CFG['lat0'], CFG['lon0']; KX = math.cos(math.radians(LAT0)) * 111320; KY = 110540
R = CFG.get('radius_m', 9000)
def loc(g): return stransform(lambda x, y, z=None: ((np.asarray(x) - LON0) * KX, (np.asarray(y) - LAT0) * KY), g)
def feats(n): return [(f['properties'], loc(shape(f['geometry']))) for f in json.load(open(f'{SRC}/{n}'))['features']]
def polys(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and not q.is_empty]
def rings(q): return [[round(x, 1), round(y, 1)] for x, y in list(q.exterior.coords)[:-1]]
rnd = random.Random(11)
story = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), CFG['story'])))
env = feats('osm_env.geojson')
W = unary_union([g.buffer(0) for p, g in env if g.geom_type in ('Polygon', 'MultiPolygon')
                 and (p.get('natural') == 'water' or p.get('waterway') == 'riverbank' or p.get('landuse') in ('basin', 'reservoir')) and g.area > 400])

# ---------- rilievo: in piana apertura larga (il DSM tiene gli isolati e faceva gobbe in centro), sui colli stretta ----------
C = 30.0; X0 = Y0 = -(R + 3000); n = int(2 * (R + 3000) / C) + 1
gx, gy = np.meshgrid(X0 + np.arange(n) * C, Y0 + np.arange(n) * C)
lon = LON0 + gx / KX; lat = LAT0 + gy / KY
Z = np.zeros(gx.shape)
for tif in glob.glob(f'{SRC}/dem/*.tif'):
    with rasterio.open(tif) as ds:
        cc, rr = ~ds.transform * (lon, lat); cc = np.floor(cc).astype(int); rr = np.floor(rr).astype(int)
        ok = (rr >= 0) & (rr < ds.height) & (cc >= 0) & (cc < ds.width)
        A = ds.read(1); Z[ok] = A[rr[ok], cc[ok]]
assert Z.max() > 100, 'DEM vuoto'
hill = ndimage.gaussian_filter(ndimage.grey_opening(Z, size=3), 0.8)
flat = ndimage.gaussian_filter(ndimage.grey_opening(Z, size=9), 3.0)
w = np.clip((ndimage.gaussian_filter(ndimage.grey_opening(Z, size=9), 2.0) - 58.0) / 25.0, 0, 1)
Zg = flat * (1 - w) + hill * w
EX = CFG.get('dem_exag', 2.2)
H = np.maximum(Zg - CFG.get('dem_base', 45.0), 0)
D = np.where(H < 250, EX * H, EX * 250 + 1.3 * (H - 250))     # colli vicini a tutto volume, montagne lontane meno esagerate
D[contains_xy(W, gx, gy)] = 0
D = ndimage.gaussian_filter(D, 0.7)
def level(x, y): return float(D[int(round((y - Y0) / C)), int(round((x - X0) / C))])
for lm in story['landmarks']:      # spianate: la terrazza del Piazzale e i forti stanno in piano
    if lm['kind'] not in ('firenze_piazzale', 'firenze_fortezza'): continue
    P = loc(Polygon([(lo, la) for la, lo in lm['footprint']]))
    z = level(P.centroid.x, P.centroid.y)
    dist = shapely.distance(P, shapely.points(gx, gy))
    wf = np.clip(1.0 - (dist - 18.0) / 110.0, 0, 1); wf = wf * wf * (3 - 2 * wf)     # raccordo dolce, niente gradino a quadretti
    D = D * (1 - wf) + z * wf
    print('[terr] spianata', lm['name'], 'quota %.0f m' % z, flush=True)
np.savez_compressed(f'{DATA}/dem.npz', D=D.astype(np.float32), x0=X0, y0=Y0, cell=C)
print('[terr] rilievo max %.0f m (x%.1f)' % (D.max(), EX), flush=True)

# ---------- Cascine: poligono OSM, prati dal 1563 (tenuta di Cosimo I), viali ----------
casc = [g for p, g in env if p.get('name') == 'Parco delle Cascine'][0].buffer(0)
CY = 1563.0
green = [{'r': rings(q.simplify(2)), 'y': CY} for q in polys(casc.difference(W)) if q.area > 2000]
json.dump(green, open(f'{DATA}/green.json', 'w'))
pk = json.load(open(f'{DATA}/parks.json'))
pk = [r for r in pk if not casc.buffer(5).contains(Polygon(r).representative_point())]
json.dump(pk, open(f'{DATA}/parks.json', 'w'))

# ---------- viali: Cascine (1563), viale dei Colli e rampe del Poggi (1869) ----------
POGGI = ('Viale Michelangiolo', 'Viale Michelangelo', 'Viale Galileo', 'Viale Niccolò Machiavelli', 'Viale Giuseppe Poggi', 'Rampe Giuseppe Poggi')
new, drop, bands = [], [], {}
def add(g, y, width):
    if g.geom_type != 'LineString' or g.length < 2: return
    bands.setdefault(y, []).append(g.buffer(width / 2, cap_style=2, join_style=2))
for p, g in feats('osm_roads.geojson'):
    if p.get('name') in POGGI and not p.get('bridge'): add(g.simplify(1.0), 1869.0, 9.0 if 'Viale' in p['name'] else 5.0); drop.append(g)
    elif p.get('highway') and g.intersects(casc) and g.intersection(casc).length > 0.6 * g.length:
        add(g.simplify(1.5), CY, 8.0 if str(p.get('name', '')).startswith('Viale') else 4.0); drop.append(g)
gone = unary_union([g.buffer(3) for g in drop])
old = unary_union([Polygon(r['r']).buffer(0) for r in json.load(open(f'{DATA}/roads_orig.json' if os.path.exists(f'{DATA}/roads_orig.json') else f'{DATA}/roads.json'))
                  if not r.get('terr') and not gone.contains(Polygon(r['r']).representative_point())])
done = old
for y in sorted(bands):
    u = unary_union(bands[y]).difference(W).simplify(0.6).difference(done.buffer(0.7)); done = done.union(u)
    for q in polys(u):
        for t in (shapely.constrained_delaunay_triangles(q).geoms if q.interiors or q.area > 3000 else [q]):
            if t.area > 1: new.append({'r': rings(t), 'y': y, 'rail': 0, 'terr': 1})
for f_ in ('roads', 'roads_orig'):     # hist_kit riparte da roads_orig
    if not os.path.exists(f'{DATA}/{f_}.json'): continue
    rd = [r for r in json.load(open(f'{DATA}/{f_}.json')) if not r.get('terr') and not gone.contains(Polygon(r['r']).representative_point())]
    json.dump(rd + new, open(f'{DATA}/{f_}.json', 'w'))
print('[terr] Cascine: poligoni', len(green), '| viali', len(new), flush=True)

# ---------- boschi e oliveti veri (WorldCover classe 10 = copertura arborea), punti albero con anno ----------
wc = glob.glob(f'{SRC}/**/wc_N42E009.tif', recursive=True)
if not wc:
    import requests
    os.makedirs(f'{SRC}/far_tmp', exist_ok=True); wc = [f'{SRC}/far_tmp/wc_N42E009.tif']
    with requests.get('https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E009_Map.tif', stream=True, timeout=600) as r:
        r.raise_for_status()
        with open(wc[0], 'wb') as f:
            for c_ in r.iter_content(1 << 20): f.write(c_)
def sample(x, y):
    lo = LON0 + x / KX; la = LAT0 + y / KY
    with rasterio.open(wc[0]) as ds:
        win = rasterio.windows.from_bounds(lo.min() - 0.001, la.min() - 0.001, lo.max() + 0.001, la.max() + 0.001, ds.transform).round_offsets().round_lengths()
        A = ds.read(1, window=win); T = ds.window_transform(win)
    cc, rr = ~T * (lo, la)
    return A[np.clip(rr.astype(int), 0, A.shape[0] - 1), np.clip(cc.astype(int), 0, A.shape[1] - 1)]
# maschera per la tinta del suolo (20 m)
MC = 20.0; MR = R + 1000; mn = int(2 * MR / MC)
mx, my = np.meshgrid(-MR + (np.arange(mn) + 0.5) * MC, -MR + (np.arange(mn) + 0.5) * MC)
mask = ndimage.gaussian_filter((sample(mx, my) == 10).astype(np.float32), 1.0)
# edifici: niente alberi sopra o addosso
occ = np.zeros((int(2 * MR / 8), int(2 * MR / 8)), bool)
for b in json.load(open(f'{DATA}/buildings.json')):
    xs = [p[0] for p in b['r']]; ys = [p[1] for p in b['r']]
    i0, i1 = int((min(xs) - 5 + MR) // 8), int((max(xs) + 5 + MR) // 8); j0, j1 = int((min(ys) - 5 + MR) // 8), int((max(ys) + 5 + MR) // 8)
    if i1 >= 0 and j1 >= 0: occ[max(j0, 0):j1 + 1, max(i0, 0):i1 + 1] = True
def scatter(step, keep, seed):
    g = np.random.default_rng(seed)
    x, y = np.meshgrid(np.arange(-R, R, step), np.arange(-R, R, step))
    x = (x + g.uniform(-0.45, 0.45, x.shape) * step).ravel(); y = (y + g.uniform(-0.45, 0.45, y.shape) * step).ravel()
    ok = keep(x, y); x, y = x[ok], y[ok]
    ok = sample(x, y) == 10; x, y = x[ok], y[ok]
    ok = ~contains_xy(W.buffer(4), x, y) & ~occ[((y + MR) // 8).astype(int), ((x + MR) // 8).astype(int)]
    return x[ok], y[ok]
road_near = unary_union([Polygon(r['r']) for r in new]).buffer(4)
# colli e campagna: un albero ogni ~26 m (7 km dal Duomo), piu' rado fino a 9 km
x1, y1 = scatter(26.0, lambda x, y: (np.hypot(x, y) < 6500) & ~contains_xy(casc.buffer(10), x, y) & ~contains_xy(road_near, x, y), 3)
x2, y2 = scatter(44.0, lambda x, y: (np.hypot(x, y) >= 6500) & (np.hypot(x, y) < R), 4)
# Cascine: fitte, dal 1563
x3, y3 = scatter(13.0, lambda x, y: contains_xy(casc.buffer(-4), x, y) & ~contains_xy(road_near, x, y), 5)
x = np.r_[x1, x2, x3]; y = np.r_[y1, y2, y3]
yr = np.r_[np.full(len(x1) + len(x2), -100.0), np.full(len(x3), CY)]
g = np.random.default_rng(9)
s = np.r_[g.uniform(4.0, 7.0, len(x1)), g.uniform(6.5, 11.0, len(x2)), g.uniform(4.5, 7.5, len(x3))]
np.savez_compressed(f'{DATA}/woods.npz', x=x.astype(np.float32), y=y.astype(np.float32), s=s.astype(np.float32), yr=yr.astype(np.float32),
                    mask=(mask * 255).astype(np.uint8), box=np.array([-MR, -MR, MR, MR], np.float32))
print('[terr] alberi: colli %d, lontani %d, Cascine %d' % (len(x1), len(x2), len(x3)), flush=True)
