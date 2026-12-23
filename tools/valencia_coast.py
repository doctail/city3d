"""Valencia (22 dic 2026): mare e porto nel DATA + DEM lisciato. Si lancia UNA volta dalla radice del repo:
  python3 tools/valencia_coast.py <cartella_temporanea>
1) mare: poligono acqua di ESA WorldCover 2021 (CC BY 4.0) collegato al bordo est, tagliato da data_valencia_src/land.json (prima non c'era mare).
2) porto: la terra di oggi a est della spiaggia naturale torna a fasi (history.water di story.json, c 'rock' = banchina); date [Likely], sagome di oggi.
3) DEM: Copernicus contiene le altezze degli edifici (salti 0-20 m in pianura): mediana+gauss, e quota 0 vicino ad acqua, Jardi del Turia e Citta' delle Arti
   (le lastre attorno alle vasche si spezzavano).
4) strade dentro le fasi del porto: non prima della banchina."""
import gzip, json, math, os, sys
import numpy as np
import rasterio
from rasterio.features import shapes
from rasterio.windows import from_bounds
from scipy import ndimage
from shapely import contains_xy
from shapely.geometry import Point, Polygon, shape, box
from shapely.ops import unary_union

TMP = sys.argv[1]; SRC = 'data_valencia_src'; STORY = 'cities/valencia/story.json'
LAT0, LON0 = 39.4753, -0.3758; H = 13000.0
KX = math.cos(math.radians(LAT0)) * 111320.0; KY = 110540.0
xy = lambda lon, lat: ((lon - LON0) * KX, (lat - LAT0) * KY)
ll = lambda x, y: [round(LAT0 + y / KY, 6), round(LON0 + x / KX, 6)]
rd = lambda n: json.load(gzip.open(f'{SRC}/{n}.json.gz', 'rt'))


def wr(name, data):
    with gzip.GzipFile(f'{SRC}/{name}.gz', 'wb', mtime=0) as g: g.write(data)


parts = lambda g: [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > 0]
land = rd('land')
base = unary_union([Polygon(r['ext'], r.get('holes', [])).buffer(0) for r in land])
if not base.contains(Point(8000, 0)): sys.exit('mare gia\' tagliato: niente da fare')
story = json.load(open(STORY))

# ------------------------------------------------------------------ mare
wc = f'{TMP}/wc.npz'
if not os.path.exists(wc):
    url = 'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39W003_Map.tif'
    with rasterio.open(url) as d:
        w = from_bounds(LON0 - H / KX, LAT0 - H / KY, LON0 + H / KX, LAT0 + H / KY, d.transform).round_offsets().round_lengths()
        np.savez_compressed(wc, a=d.read(1, window=w), t=np.array(d.window_transform(w)[:6]))
z = np.load(wc); a = z['a']; t = z['t']
water = ndimage.binary_opening((a == 80) | (a == 0))
lab, _ = ndimage.label(water)
ids = np.unique(lab[:, -1]); sea = np.isin(lab, ids[ids > 0])
tr = rasterio.Affine(*t)
sea_g = unary_union([shape(g) for g, v in shapes(sea.astype(np.uint8), mask=sea, transform=tr) if v])
from shapely.ops import transform as stransform
sea_g = stransform(lambda lon, lat, z=None: ((np.asarray(lon) - LON0) * KX, (np.asarray(lat) - LAT0) * KY), sea_g).buffer(0).simplify(6).buffer(0)
# il canale del Turia nuovo ha gia' le sue fasi (campo, cantiere, acqua): il mare non lo risale
chan = unary_union([Polygon([xy(p[1], p[0]) for p in w['ring']]).buffer(0) for w in story['history']['water'] if w['name'].startswith('New Turia')])
sea_g = sea_g.difference(chan.buffer(40).intersection(box(-H, -H, 3700, H)))
sea_g = unary_union([p for p in parts(sea_g) if p.area > 20000])
new_base = base.difference(sea_g)

# ------------------------------------------------------------------ porto a fasi
EAST = Polygon([(4850, -1350), (4500, -2300), (4250, -3200), (3950, -4500), (3700, -5800), (3600, -6300), (9500, -6300), (9500, -1350)])
port = new_base.intersection(EAST)
zones = [   # (nome, zona, da anno)
    ('Port: inner basin moles', box(3000, -3300, 5050, -1350), 1860),
    ('Port: outer moles', box(5050, -3300, 5750, -1350), 1910),
    ('Port: central docks', box(3000, -4600, 6500, -1350), 1950),
    ('Port: southern and outer port', box(3000, -6400, 9500, -1350), 1990)]
phases = []; done = Polygon()
for name, zn, y in zones:
    g = port.intersection(zn).difference(done); done = done.union(port.intersection(zn))
    phases.append((name, g, y, 99999))
# darsena dell'America's Cup (2006): acqua di oggi a ovest della spiaggia, prima era terra
cup = sea_g.intersection(box(3400, -2150, 4400, -1350)).difference(EAST)
phases.append(("Port: America's Cup canal not yet dug", cup, -9999, 2006))
# il resto del porto sta a ovest della spiaggia naturale (nel DATA e' terra di base): invariato
new_base = new_base.difference(port)
entries = []
for name, g, a_, b_ in phases:
    n = 0
    for p in parts(g.buffer(-2).buffer(2).simplify(5)):
        if p.area < 800: continue
        n += 1
        # i buchi (specchi d'acqua interni) si aprono in strisce sottili: un anello solo per voce
        todo = [p]
        while todo:
            q = todo.pop()
            if q.interiors:
                cx = q.interiors[0].centroid.x; bx0, by0, bx1, by1 = q.bounds
                for half in (box(bx0 - 1, by0 - 1, cx, by1 + 1), box(cx, by0 - 1, bx1 + 1, by1 + 1)):
                    todo += parts(q.intersection(half))
                continue
            entries.append({'name': f'{name} {len(entries) + 1}', 'ring': [ll(*c) for c in list(q.exterior.coords)[:-1]], 'from': a_, 'to': b_, 'c': 'rock',
                            'src': ['S34'], 'conf': 'low', 'note': 'banchine di oggi (ESA WorldCover 2021), anno di costruzione per gruppi: approssimato'})
    print(name, n, 'pezzi, ha', round(g.area / 1e4))
story['history']['water'] = [w for w in story['history']['water'] if not w['name'].startswith('Port:')] + entries
story['city'].setdefault('style', {})['rock_ground'] = '#77726a'   # banchine del porto: cemento
json.dump(story, open(STORY, 'w'), ensure_ascii=False, indent=1)
wr('land.json', json.dumps([{'ext': [[round(x, 1), round(y, 1)] for x, y in list(p.exterior.coords)[:-1]],
                             'holes': [[[round(x, 1), round(y, 1)] for x, y in list(h.coords)[:-1]] for h in p.interiors]} for p in parts(new_base)]).encode())

# ------------------------------------------------------------------ strade del porto non prima della banchina
for nm in ('roads', 'roads_orig'):
    roads = rd(nm); n = 0
    for r in roads:
        xs = [p[0] for p in r['r']]; ys = [p[1] for p in r['r']]
        if max(xs) < 3400: continue
        for _, g, a_, b_ in phases[:4]:
            if a_ > r['y'] and np.mean(contains_xy(g, xs, ys)) > 0.3: r['y'] = a_; n += 1
    print(nm, 'strade spostate', n)
    wr(f'{nm}.json', json.dumps(roads).encode())

# ------------------------------------------------------------------ DEM
import io
zz = np.load(io.BytesIO(gzip.open(f'{SRC}/dem.npz.gz').read()))
D = zz['D'].astype(float); x0, y0, cell = float(zz['x0']), float(zz['y0']), float(zz['cell'])
S = ndimage.gaussian_filter(ndimage.median_filter(D, size=11, mode='nearest'), 4)
GX, GY = np.meshgrid(x0 + np.arange(D.shape[1]) * cell, y0 + np.arange(D.shape[0]) * cell)
flat = [Polygon([xy(p[1], p[0]) for p in w['ring']]).buffer(0) for w in story['history']['water']]
flat.append(box(700, -2900, 3200, -900))   # Citta' delle Arti e delle Scienze
wet = ~contains_xy(new_base, GX, GY) | contains_xy(unary_union(flat), GX, GY)
dist = ndimage.distance_transform_edt(~wet) * cell
S = np.clip(S, 0, None) * np.clip((dist - 60) / 500, 0, 1)
out = {k: zz[k] for k in zz.files}; out['D'] = S.astype(zz['D'].dtype)
b = io.BytesIO(); np.savez_compressed(b, **out); wr('dem.npz', b.getvalue())
print('DEM max', round(float(S.max()), 1), 'prima', round(float(D.max()), 1))
