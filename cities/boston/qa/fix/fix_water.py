# Niente case sull'acqua prima dei riempimenti: ogni edificio (vero o predecessore) dentro una fase di story.history.water
# nasce solo quando il terreno esiste e muore quando torna acqua. Idempotente (y_w0/d_w0 = valori di partenza).
import json, os, random, sys
from shapely.geometry import Polygon, Point
from shapely import STRtree
D = sys.argv[1]
ph = json.load(open(f'{D}/landphases.json')); G = [Polygon(p['r']).buffer(0) for p in ph]; T = STRtree(G)
for name in ('buildings', 'hist', 'roads'):
    if name == 'roads' and not os.path.exists(f'{D}/roads.json'): continue
    B = json.load(open(f'{D}/{name}.json')); late = gone = 0
    THIN = {'First houses of 1630': 0.6, 'Cambridge village': 0.7, 'Roxbury': 0.7, 'Dorchester': 0.8, 'Somerville farms and village': 0.75, 'Charlestown': 0.35, 'East Boston': 0.35, 'South Boston': 0.3, 'Cambridgeport and East Cambridge': 0.35}   # villaggi radi
    R = random.Random(1630)
    for b in B:
        if 'y_w0' in b: b['y'] = b.pop('y_w0'); d = b.pop('d_w0'); b.pop('d', None) if d is None else b.__setitem__('d', d)
        if len(b.get('r', [])) < 3 or b['y'] >= 9000: continue
        if name == 'hist' and R.random() < THIN.get(b.get('zone'), 0):
            b['y_w0'], b['d_w0'] = b['y'], b.get('d'); b['y'], b['d'] = 99998.0, 99999.0; gone += 1; continue
        c = Point(sum(p[0] for p in b['r']) / len(b['r']), sum(p[1] for p in b['r']) / len(b['r']))
        hit = [ph[i] for i in T.query(c, predicate='intersects')]
        if not hit: continue
        a = min(p['from'] for p in hit); z = max(p['to'] for p in hit); d = b.get('d') or 99999
        y2, d2 = max(b['y'], a), min(d, z) if z < 9999 else d
        if y2 == b['y'] and d2 == d: continue
        b['y_w0'], b['d_w0'] = b['y'], b.get('d')
        if d2 <= y2: b['y'], b['d'] = 99998.0, 99999.0; gone += 1
        else:
            b['y'] = y2; late += 1
            if d2 < 99999: b['d'] = d2
    json.dump(B, open(f'{D}/{name}.json', 'w'), separators=(',', ':'))
    print(f'[fix_water] {name}: {late} posticipati, {gone} mai mostrati')
