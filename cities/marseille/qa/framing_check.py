"""Inquadratura: per ogni secondo, il punto guardato dalla camera e' dentro l'estensione della citta' di quell'anno? Uso: python cities/marseille/qa/framing_check.py [schedule.json] (dalla radice del repo)."""
import json, sys, math, bisect, os
sys.path.insert(0, os.getcwd())
from kit import regia_kit as R, geo
st = geo.load_story('marseille'); D = R.Data(st, 'data_marseille')
sc = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'schedule_marseille.json'))
cam = sc['cam']; ts = [c[0] for c in cam]; Y = sc['years']
def yat(t):
    for (a, ya), (b, yb) in zip(Y, Y[1:]):
        if a <= t <= b: return ya + (yb - ya) * (t - a) / max(b - a, 1e-9)
    return Y[-1][1]
bad = []
T = int((sc.get('end_plan') or {}).get('cta', [sc['duration'] - 12])[0])
for t in range(0, T):
    c = cam[min(bisect.bisect_left(ts, t), len(cam) - 1)]; (mx, my), r = D.extent(yat(t), (-460, 350))
    d = math.hypot(c[2][0] - mx, c[2][1] - my); lim = 1.3 * r + 250
    if d > lim: bad.append((t, round(d), round(lim)))
runs = []; 
for t, d, l in bad:
    if runs and t - runs[-1][1] <= 1: runs[-1][1] = t
    else: runs.append([t, t])
print(f'{len(bad)} s di {T} con lo sguardo fuori dalla citta\' dell\'anno; tratti >=4 s:', [(a, b) for a, b in runs if b - a >= 3])

# punto guardato in acqua (costa dell'anno: land.json chiusa + fasi dei bacini): secondi con lo sguardo sul mare
import numpy as np
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
D0 = 'data_marseille'; LC = json.load(open('city_marseille.json')).get('land_close', 45)
land = unary_union([(Polygon(r['ext'], r.get('holes', [])) if isinstance(r, dict) else Polygon(r)).buffer(0) for r in json.load(open(D0 + '/land.json'))]).buffer(LC, join_style=2).buffer(-LC, join_style=2)
PH = json.load(open(D0 + '/landphases.json')); base = land.difference(unary_union([Polygon(p['r']).buffer(0) for p in PH]))
sea = []; lands = {}
for t in range(0, T):
    y = yat(t); key = tuple(int(p['from'] <= y < p['to']) for p in PH)
    if key not in lands: lands[key] = unary_union([base] + [Polygon(p['r']).buffer(0).buffer(1.5, join_style=2) for p, k in zip(PH, key) if k])
    c = cam[min(bisect.bisect_left(ts, t), len(cam) - 1)]
    if not lands[key].buffer(150).contains(Point(c[2][0], c[2][1])): sea.append(t)
runs = []
for t in sea:
    if runs and t - runs[-1][1] <= 1: runs[-1][1] = t
    else: runs.append([t, t])
print(f"{len(sea)} s con lo sguardo sul mare (oltre 150 m dalla costa dell'anno); tratti >=3 s:", [(a, b) for a, b in runs if b - a >= 2])
