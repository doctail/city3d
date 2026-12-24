# Conta (e con --fix sposta) gli edifici col centro sull'acqua: mare di land.json + landphases (terra posteriore) + fiumi floods.json.
# Uso: python cities/palermo/tools/no_water.py data_palermo [--fix]
# --fix: in un fiume l'edificio nasce dopo l'interramento (+1..15 anni); in mare aperto viene tolto.
import json, random, sys
import numpy as np
from shapely import contains_xy, prepare
from shapely.geometry import Polygon
from shapely.ops import unary_union
D = sys.argv[1]; FIX = '--fix' in sys.argv; rnd = random.Random(11)
P = lambda r, h=(): Polygon(r, h).buffer(0)
land = unary_union([P(q['ext'], q.get('holes', [])) for q in json.load(open(f'{D}/land.json'))]).simplify(1).buffer(8, 2).buffer(-8, 2)
LP = json.load(open(f'{D}/landphases.json'))
if LP: land = land.difference(unary_union([P(p['r']) for p in LP]))
late = [(p['from'], p.get('to', 9999), P(p['r'])) for p in LP]
rivers = [(f['y'], f['y1'], P(f['ring'] if 'ring' in f else f['r'])) for f in json.load(open(f'{D}/floods.json'))]
for name in ('buildings.json', 'hist.json'):
    B = json.load(open(f'{D}/{name}'))
    X = np.array([sum(p[0] for p in b['r']) / len(b['r']) for b in B]); Y = np.array([sum(p[1] for p in b['r']) / len(b['r']) for b in B])
    born = np.array([b['y'] for b in B], float); died = np.array([b.get('d') or 9999 for b in B], float); lim = np.zeros(len(B))
    for y0, y1, g in rivers:
        h = contains_xy(g, X, Y) & (born < y1) & (died > y0); lim[h] = np.maximum(lim[h], y1)
    for y0, _, g in late:   # terra che non esiste ancora
        h = contains_xy(g, X, Y) & (born < y0); lim[h] = np.maximum(lim[h], y0)
    sea = np.ones(len(B), bool)
    for g in [land] + [g for _, _, g in late]:
        for q in getattr(g, 'geoms', [g]):
            prepare(q); sea &= ~contains_xy(q, X, Y)
    print(name, len(B), 'edifici | in fiume o su terra non ancora nata:', int((lim > 0).sum()), '| in mare:', int(sea.sum()), flush=True)
    if FIX:
        out = []
        for i, b in enumerate(B):
            if sea[i]: continue
            if lim[i] > 0:
                b['y'] = round(float(lim[i]) + 1 + rnd.random() * 14, 2)
                if b.get('d') and b['d'] <= b['y']: continue
            out.append(b)
        json.dump(out, open(f'{D}/{name}', 'w'), separators=(',', ':')); print('  dopo la correzione:', len(out))
