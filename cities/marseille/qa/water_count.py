"""Edifici vivi con meno del 50% della pianta su terra, per anno (stessa logica di qa/fix/water_fix.py). Uso: python cities/marseille/qa/water_count.py [anni]"""
import json, sys, os, numpy as np, shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union
R = os.getcwd(); D = R + '/data_marseille'
LC = json.load(open(R + '/city_marseille.json')).get('land_close', 45)
land = unary_union([(Polygon(r['ext'], r.get('holes', [])) if isinstance(r, dict) else Polygon(r)).buffer(0) for r in json.load(open(D + '/land.json'))]).buffer(LC, join_style=2).buffer(-LC, join_style=2)
PH = json.load(open(D + '/landphases.json'))
base = land.difference(unary_union([Polygon(p['r']).buffer(0) for p in PH]))
land_at = lambda y: unary_union([base] + [Polygon(p['r']).buffer(0).buffer(1.5, join_style=2) for p in PH if p['from'] <= y < p['to']])
B = json.load(open(D + '/buildings.json')); H = json.load(open(D + '/hist.json'))
objs = [(o['y'], o.get('d', 99999) if o.get('d') is not None else 99999, o['r'], 'b') for o in B] + [(o['y'], o.get('d', 99999) if o.get('d') is not None else 99999, o['r'], 'h') for o in H]
Y = np.array([o[0] for o in objs], float); Dd = np.array([o[1] for o in objs], float)
polys = np.array([Polygon(o[2]).buffer(0) for o in objs], dtype=object)
yrs = [float(v) for v in (sys.argv[1].split(',') if len(sys.argv) > 1 else '-600,-500,-300,100,400,800,1200,1500,1660,1800,1900,1943.0,1950,1990,2026'.split(','))]
for y in yrs:
    idx = np.where((Y <= y) & (Dd > y))[0]; g = land_at(y); shapely.prepare(g)
    ins = shapely.contains(g, polys[idx]); bad = 0; badb = 0
    for j in np.where(~ins)[0]:
        p = polys[idx[j]]
        if p.intersection(g).area / max(p.area, 1e-6) < 0.5: bad += 1
    print(f'{y:7.0f}: {len(idx):6d} edifici vivi, {bad} sull\'acqua', flush=True)
if os.environ.get('LIST'):
    y = float(os.environ['LIST']); idx = np.where((Y <= y) & (Dd > y))[0]; g = land_at(y)
    for j in idx:
        p = polys[j]
        if not g.contains(p) and p.intersection(g).area / max(p.area, 1e-6) < 0.5:
            c = p.centroid; print(objs[j][3], round(c.x), round(c.y), round(5.3745 + c.x / (np.cos(np.radians(43.2953)) * 111320), 4), round(43.2953 + c.y / 110540, 4), 'area', round(p.area), 'y', Y[j])
