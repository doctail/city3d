# Valencia (22 dic 2026), dopo hist_valencia.py (run.sh): edifici sull'acqua per anno = 0.
# Predecessori (hist.json): tolti quelli che in un anno della loro vita cadono in acqua. Edifici di oggi (buildings.json): quelli fuori dalla terra
# di oggi (strutture nelle vasche del porto) tolti; quelli su banchine nate dopo l'anno del catasto nascono con la banchina. Idempotente.
# Uso: python tools/valencia_hist_filter.py DATA_DIR
import bisect, json, sys, os
from shapely.geometry import Polygon, Point
from shapely.prepared import prep
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit.traffic_kit import land_fn
D = sys.argv[1]; L = land_fn(D)
YEARS = sorted({1238.0} | {float(v) for p in json.load(open(f'{D}/landphases.json')) for v in (p['from'], p['to']) if 1238 < v < 2027} | {2026.0})
G = {y: prep(L(y).buffer(2)) for y in YEARS}
for name in ('hist', 'buildings'):
    B = json.load(open(f'{D}/{name}.json')); keep = []; moved = 0
    for b in B:
        if len(b['r']) < 3: keep.append(b); continue
        c = Point(sum(p[0] for p in b['r']) / len(b['r']), sum(p[1] for p in b['r']) / len(b['r']))
        d = b.get('d') or 99999
        i = bisect.bisect_right(YEARS, max(b['y'], YEARS[0])) - 1   # la terra cambia solo ai confini delle fasi
        wet = [y for y in YEARS[i:] if y < d and b['y'] < 2027 and not G[y].contains(c)]
        if not wet: keep.append(b); continue
        if name == 'buildings' and G[2026.0].contains(c):
            dry = [y for y in YEARS if y > max(wet) and G[y].contains(c)]
            if dry: b['y'] = dry[0]; moved += 1; keep.append(b)
    json.dump(keep, open(f'{D}/{name}.json', 'w'))
    print(f'[filtro acqua] {name}: {len(B)} -> {len(keep)}, spostati {moved}')
