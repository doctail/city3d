# Niente case sull'acqua prima dei riempimenti: ogni edificio (vero o predecessore) dentro una fase di story.history.water
# nasce solo quando il terreno esiste e muore quando torna acqua. Idempotente (y_w0/d_w0 = valori di partenza).
import json, os, random, sys
from shapely.geometry import Polygon, Point
from shapely import STRtree
D = sys.argv[1]
ph = [p for p in json.load(open(f'{D}/landphases.json')) if p.get('name') not in ('pier_fix', 'rail_yard')]; G = [Polygon(p['r']).buffer(0) for p in ph]; T = STRtree(G)
for name in ('buildings', 'hist', 'roads'):
    if name == 'roads' and not os.path.exists(f'{D}/roads.json'): continue
    B = [b_ for b_ in json.load(open(f'{D}/{name}.json')) if not b_.get('w_copy')]; late = gone = 0; extra = []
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
        # finestre di terra sotto l'edificio, unite; tra due finestre c'e' acqua (terra -> scavo/marea -> riempimento)
        iv = []
        for f_, t_ in sorted((p['from'], p['to']) for p in hit):
            if iv and f_ <= iv[-1][1]: iv[-1][1] = max(iv[-1][1], t_)
            else: iv.append([f_, t_])
        d = b.get('d') or 99999
        live = [(max(b['y'], f_), min(d, t_) if t_ < 9999 else d) for f_, t_ in iv]
        live = [(u, v) for u, v in live if v > u]
        if live and live[0] == (b['y'], d): continue
        b['y_w0'], b['d_w0'] = b['y'], b.get('d')
        if not live: b['y'], b['d'] = 99998.0, 99999.0; gone += 1; continue
        b['y'] = live[0][0]; late += 1
        if live[0][1] < 99999: b['d'] = live[0][1]
        else: b.pop('d', None)
        if name != 'roads':   # la finestra successiva (riempimento): l'edificio ricompare
            for u, v in live[1:]:
                c2 = dict(b, y=u, w_copy=1); c2.pop('y_w0'); c2.pop('d_w0'); c2.pop('d', None)
                if v < 99999: c2['d'] = v
                extra.append(c2)
    B += extra
    json.dump(B, open(f'{D}/{name}.json', 'w'), separators=(',', ':'))
    print(f'[fix_water] {name}: {late} posticipati, {gone} mai mostrati')

# moli: gli edifici veri di oggi fuori dalla costa e fuori dalle fasi stanno su banchine: lastra di terra sotto, dalla loro data
from shapely.ops import unary_union
L = unary_union([Polygon(r).buffer(0) for r in json.load(open(f'{D}/land.json'))])
ph = [p for p in ph if p.get('name') not in ('pier_fix', 'rail_yard')]; n = 0
for b in json.load(open(f'{D}/buildings.json')):
    if b['y'] >= 9000 or len(b['r']) < 3: continue
    c = Point(sum(p[0] for p in b['r']) / len(b['r']), sum(p[1] for p in b['r']) / len(b['r']))
    if L.contains(c) or len(T.query(c, predicate='intersects')): continue
    q = Polygon(b['r']).buffer(4, join_style=2)
    ph.append({'r': [[round(x, 2), round(y, 2)] for x, y in q.exterior.coords][:-1], 'from': b['y'], 'to': 99999, 'c': 'urban', 'name': 'pier_fix'}); n += 1
json.dump(ph, open(f'{D}/landphases.json', 'w'), separators=(',', ':'))
print(f'[fix_water] moli: {n} banchine')

# scalo ferroviario della Back Bay (oggi Prudential Center): ghiaia dal riempimento al 1963, solo sopra terra gia' di riempimento
import math
C = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../city_boston.json')))
def xy(lat, lon): return ((lon - C['lon0']) * 111320 * math.cos(math.radians(C['lat0'])), (lat - C['lat0']) * 111320)
yard = Polygon([xy(*p) for p in ((42.3490, -71.0852), (42.3484, -71.0790), (42.3468, -71.0762), (42.3452, -71.0800), (42.3460, -71.0857))])
fill = unary_union([Polygon(p['r']).buffer(0.5) for p in ph if p['to'] >= 99999 and p['from'] <= 1872 and Polygon(p['r']).intersects(yard)])
g = yard.intersection(fill); k = 0
for q in getattr(g, 'geoms', [g]):
    if q.geom_type == 'Polygon' and q.area > 400:
        ph.append({'r': [[round(x, 2), round(y, 2)] for x, y in q.exterior.coords][:-1], 'from': 1872, 'to': 1963, 'c': 'site', 'name': 'rail_yard'}); k += 1
json.dump(ph, open(f'{D}/landphases.json', 'w'), separators=(',', ':'))
print(f'[fix_water] scalo Back Bay: {k} poligoni, {g.area:.0f} m2')
