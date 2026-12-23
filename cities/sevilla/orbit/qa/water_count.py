"""Edifici sull'acqua anno per anno (stessa logica terra/fasi/clear di build_render.py). Uso: python water_count.py [data_dir] [city.json]"""
import json, sys
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely.prepared import prep
from shapely.validation import make_valid
D = sys.argv[1] if len(sys.argv) > 1 else 'data_sevilla'; C = json.load(open(sys.argv[2] if len(sys.argv) > 2 else 'city_sevilla.json'))
J = lambda n: json.load(open(f'{D}/{n}.json'))
LC = C.get('land_close', 45)
land = unary_union([(Polygon(r['ext'], r.get('holes', [])) if isinstance(r, dict) else Polygon(r)).buffer(0) for r in J('land')]).buffer(LC, join_style=2).buffer(-LC, join_style=2)
PH = J('landphases'); land = make_valid(land.difference(unary_union([Polygon(p['r']).buffer(0) for p in PH])))
LM = J('landmarks'); clr = prep(unary_union([Polygon(r).buffer(0) for r in LM['clear'] if not isinstance(r, dict)]))
items = J('buildings') + J('hist'); cen = []
for b in items:
    c = Polygon(b['r']).centroid
    if not clr.contains(c): cen.append((c, b['y'], b.get('d') or 99999))
base = prep(land); off = [(c, y, d) for c, y, d in cen if not base.contains(c)]
for yr in [1248, 1300, 1500, 1575, 1700, 1800, 1850, 1900, 1915, 1930, 1945, 1949, 1955, 1975, 1983, 1988, 1992, 2000, 2010, 2026]:
    ph = prep(unary_union([Polygon(p['r']).buffer(0).buffer(1.5, join_style=2) for p in PH if p['from'] <= yr < p['to']] or [Polygon()]))
    bad = [c for c, y, d in off if y <= yr < d and not ph.contains(c)]
    print(yr, len(bad), [(round(c.x), round(c.y)) for c in bad[:4]], flush=True)
