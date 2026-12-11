#!/usr/bin/env python3
"""NYC 3D Building Model (DoITT/OTI 2014, CityGML 'DA_WISE') -> profilo a fette di un edificio, in metri locali della citta'.
Uso: python tools/nyc3d_profile.py ESTRATTO.json BIN OUT.json [--step 3]
ESTRATTO.json: poligoni (EPSG:2263, piedi) di un'area, prodotto da estrai_citygml.py (stesso formato: [{bin, polys}]).
Sezione a quota z = unione delle proiezioni dei poligoni di tetto (|nz|>0.3) la cui quota media e' >= z (edifici a gradoni).
Dati: NYC OTI, uso libero (attribuzione). Coordinate locali: kit.geo.Proj della story NYC."""
import json, sys
import numpy as np
from pyproj import Transformer
from shapely.geometry import Polygon
from shapely.ops import unary_union
sys.path.insert(0, '.')
from kit import geo

FT = 0.3048
src, BIN, out = sys.argv[1], sys.argv[2], sys.argv[3]
step = float(sys.argv[sys.argv.index('--step') + 1]) if '--step' in sys.argv else 3.0
story = json.load(open('cities/nyc/story.json')); P = geo.Proj.of(story)
T = Transformer.from_crs(2263, 4326, always_xy=True)
b = [x for x in json.load(open(src)) if x['bin'] == BIN][0]
polys = [np.array(p) for p in b['polys']]
zg = min(p[:, 2].min() for p in polys)
roofs = []
for p in polys:
    if len(p) < 4: continue
    a = p[:-1]; n = np.cross(a[1] - a[0], a[2] - a[0]); nn = np.linalg.norm(n)
    if nn < 1e-9: continue
    if abs(n[2] / nn) > 0.3 and p[:, 2].max() > zg + 3: roofs.append(p)
def loc(xy):
    lon, lat = T.transform(xy[0], xy[1]); return P.L(lat, lon)
items = []
for p in roofs:
    pts = [loc(v[:2]) for v in p]
    g = Polygon(pts).buffer(0)
    if not g.is_empty and g.area > 0.2: items.append(((p[:, 2].mean() - zg) * FT, g))
H = max(z for z, _ in items)
slices = []; z = 0.0
while z < H - 1e-6:
    z1 = min(H, z + step); zm = (z + z1) / 2
    g = unary_union([g for zz, g in items if zz >= zm])
    if not g.is_empty:
        parts = [g] if g.geom_type == 'Polygon' else list(g.geoms)
        for q in parts:
            q = q.simplify(0.25)
            if q.area > 0.3: slices.append({'z0': round(z, 2), 'z1': round(z1, 2), 'r': [[round(x, 2), round(y, 2)] for x, y in q.exterior.coords][:-1]})
    z = z1
json.dump({'bin': BIN, 'height_m': round(H, 1), 'ground_ft': round(zg, 1), 'step': step, 'slices': slices, 'src': 'NYC OTI 3-D Building Model (2014) via NYC Open Data tnru-abg2'}, open(out, 'w'))
print(len(slices), 'fette, altezza', round(H, 1), 'm')
