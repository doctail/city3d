"""Siviglia (orbit): 0 edifici sull'acqua. Uso: python water_fix.py DATA_DIR city_sevilla.json (dopo kit hist build; idempotente).
1) banchina di Triana (Calle Betis): land.json e' un po' piu' largo del fiume vero -> terra sotto i palazzi di oggi che cadono in acqua;
2) aree a fasi (laguna dell'Alameda, meandri): l'edificio nasce quando arriva la terra, muore quando torna l'acqua."""
import json, sys
from shapely.geometry import Polygon, mapping
from shapely.ops import unary_union
from shapely.prepared import prep
from shapely.validation import make_valid
D = sys.argv[1]; C = json.load(open(sys.argv[2])); J = lambda n: json.load(open(f'{D}/{n}.json')); LC = C.get('land_close', 45)
LAND = J('land'); PH = J('landphases'); PHU = unary_union([Polygon(p['r']).buffer(0) for p in PH])
base = lambda L: unary_union([(Polygon(r['ext'], r.get('holes', [])) if isinstance(r, dict) else Polygon(r)).buffer(0) for r in L]).buffer(LC, join_style=2).buffer(-LC, join_style=2)
B = J('buildings'); H = J('hist'); land = base(LAND); pl = prep(land)
wet = [Polygon(b['r']) for b in B if not pl.contains(Polygon(b['r']).centroid) and not PHU.contains(Polygon(b['r']).centroid)]
if wet:
    add = unary_union([p.buffer(0) for p in wet]).buffer(9, join_style=2).buffer(-3, join_style=2)
    for g in getattr(add, 'geoms', [add]): LAND.append([[round(x, 1), round(y, 1)] for x, y in g.exterior.coords[:-1]])
    json.dump(LAND, open(f'{D}/land.json', 'w')); land = base(LAND)
dry = prep(make_valid(land.difference(PHU))); phs = [(prep(Polygon(p['r']).buffer(0).buffer(1.5, join_style=2)), p['from'], p['to']) for p in PH]
def fix(items):
    keep, moved, drop = [], 0, 0
    for b in items:
        c = Polygon(b['r']).centroid
        if dry.contains(c): keep.append(b); continue
        wins = [(a, z) for g, a, z in phs if g.contains(c)]; y = b['y']; d = b.get('d') or 99999
        cand = sorted({y} | {a for a, z in wins if y < a < d})
        y2 = next((t for t in cand if any(a <= t < z for a, z in wins)), None)
        if y2 is None: drop += 1; continue
        end = y2
        while True:
            z = max((z for a, z in wins if a <= end < z), default=None)
            if z is None: break
            end = z
        if y2 != y: b['y'] = y2; moved += 1
        if end < d: b['d'] = end
        keep.append(b)
    return keep, moved, drop
B2, m1, x1 = fix(B); H2, m2, x2 = fix(H)
json.dump(B2, open(f'{D}/buildings.json', 'w')); json.dump(H2, open(f'{D}/hist.json', 'w'))
print(f'[water_fix] terra aggiunta sotto {len(wet)} edifici; ritardati {m1}+{m2}, tolti {x1}+{x2}', flush=True)
