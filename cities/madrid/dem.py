#!/usr/bin/env python3
"""Madrid: rilievo da Copernicus GLO-30 (tile N40 W004), meno spianato di quello portato da yb/integ.
Uso: python3 cities/madrid/dem.py data_madrid tile.tif -> data_madrid/dem.npz e data_madrid_src/dem.npz.gz
Tile: https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N40_00_W004_00_DEM/Copernicus_DSM_COG_10_N40_00_W004_00_DEM.tif
Differenze dal default del kit: apertura 90 m (non 150), gaussiana 1,3 celle (non 4: cancellava scarpata del Palazzo e valloni),
pianoro liscio sotto i monumenti (niente sepolti). Esagerazione 1,6 invariata."""
import sys, json, math, gzip, io
import numpy as np, tifffile
from scipy import ndimage as nd
from shapely.geometry import Polygon, MultiPoint
from shapely.ops import unary_union
from shapely import contains_xy

D_, tif = sys.argv[1], sys.argv[2]
C = json.load(open('city_madrid.json')); LA0, LO0 = C['lat0'], C['lon0']
KX, KY = math.cos(math.radians(LA0)) * 111320, 110540
HALF, CELL, FLAT, EXAG, TAPER = 20000.0, 30.0, 3.0, 1.6, 100.0
t = tifffile.imread(tif).astype(np.float64); ny, nx = t.shape
xs = np.arange(-HALF, HALF + 1, CELL); GX, GY = np.meshgrid(xs, xs)
S = nd.map_coordinates(t, [(41.0 - (LA0 + GY / KY)) * (ny - 1), ((LO0 + GX / KX) + 4.0) * (nx - 1)], order=1)
G = nd.gaussian_filter(nd.grey_opening(S, size=(3, 3)), 1.3)
land = json.load(open(f'{D_}/land.json'))
# laghetti (Casa de Campo) lontani dal fiume: come "acqua" stavano a quota zero in fondo a una buca di 40 m. Si tolgono dai buchi di terra,
# si spiana il loro letto alla quota della riva piu' bassa e context.py li ridipinge sopra (cities/madrid/ponds.json).
PONDS = [Polygon(p) for p in json.load(open('cities/madrid/ponds.json'))]
for r in land:
    r['holes'] = [h for h in r.get('holes', []) if not any(Polygon(h).intersection(q).area > 0.5 * q.area for q in PONDS)]
js = json.dumps(land, separators=(',', ':'))
open(f'{D_}/land.json', 'w').write(js)
with open('data_madrid_src/land.json.gz', 'wb') as f: f.write(gzip.compress(js.encode(), 9, mtime=0))
L = unary_union([(Polygon(r['ext'], r.get('holes', [])) if isinstance(r, dict) else Polygon(r)).buffer(0) for r in land])
water = ~contains_xy(L, GX, GY)
sea = float(np.median(S[water & (np.hypot(GX, GY) < 3500)]))   # livello del Manzanares in citta'
wet = nd.binary_dilation(water, iterations=1)
dist = nd.distance_transform_edt(~wet) * CELL
tp = np.clip(dist / TAPER, 0, 1); tp = tp * tp * (3 - 2 * tp)
eb = HALF - np.maximum(np.abs(GX), np.abs(GY)); e = np.clip(eb / 2500.0, 0, 1); e = e * e * (3 - 2 * e)
D = EXAG * np.maximum(G - sea - FLAT, 0.0) * tp * e
# pianoro sotto ogni monumento (mediana dell'impronta, raccordo di 60 m): la parte sta sul minimo del rilievo sotto di se'
LM = json.load(open(f'{D_}/landmarks.json'))['parts']
names = {p.get('name') for p in LM}
for n in sorted(names):
    if not n or 'wall' in n.lower() or n.startswith('Puente'): continue
    pts = [c for p in LM if p.get('name') == n and 'r' in p for c in p['r']]
    h = MultiPoint(pts).convex_hull
    if h.geom_type != 'Polygon': continue
    core = contains_xy(h.buffer(25), GX, GY)
    if not core.any(): continue
    v = float(np.median(D[core]))
    d_ = nd.distance_transform_edt(~core) * CELL
    w = np.clip(1 - d_ / 60.0, 0, 1) * tp   # sull'acqua resta zero
    D = D * (1 - w) + v * w
for q in PONDS:
    core = contains_xy(q.buffer(35), GX, GY); rim = contains_xy(q.buffer(75).difference(q.buffer(35)), GX, GY)
    v = float(np.percentile(D[rim], 10))
    d_ = nd.distance_transform_edt(~core) * CELL
    w = np.clip(1 - d_ / 180.0, 0, 1) * tp
    D = D * (1 - w) + v * w
    print(f'  laghetto a quota {v:.1f} m')
np.savez_compressed(f'{D_}/dem.npz', D=D.astype(np.float32), x0=float(xs[0]), y0=float(xs[0]), cell=CELL)
raw = open(f'{D_}/dem.npz', 'rb').read()
with open('data_madrid_src/dem.npz.gz', 'wb') as f: f.write(gzip.compress(raw, 9, mtime=0))
print(f'dem Madrid: fiume {sea:.1f} m, massimo {D.max():.0f} m')
for nm, (la, lo) in {'Palazzo': (40.4180, -3.7143), 'Plaza Mayor': (40.4154, -3.7074), 'Sol': (40.4169, -3.7035), 'Campo del Moro': (40.4185, -3.7200),
                     'Calle Segovia (viadotto)': (40.4138, -3.7135), 'Cibeles': (40.4193, -3.6930), 'Atocha': (40.4065, -3.6895), 'Cuatro Torres': (40.4770, -3.6878)}.items():
    x, y = (lo - LO0) * KX, (la - LA0) * KY
    print(f'  {nm:26s} spostamento {D[int((y + HALF) / CELL), int((x + HALF) / CELL)]:6.1f} m')
