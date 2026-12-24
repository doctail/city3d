"""Edifici di oggi (e predecessori) su terra riempita dopo il loro anno estratto a caso: l'anno sale a quello del riempimento. Idempotente."""
import json, os, random, sys
from shapely import STRtree
from shapely.geometry import Polygon, Point
from shapely.prepared import prep
D = sys.argv[1]
ph = [(p['from'], Polygon(p['r']).buffer(1.5)) for p in json.load(open(f'{D}/landphases.json'))]
tree = STRtree([q for _, q in ph])
for f in ('buildings.json', 'hist.json'):
    B = json.load(open(f'{D}/{f}')); n = 0; rnd = random.Random(11)
    for b in B:
        r = b['r']; c = Point(sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r))
        hit = [ph[i][0] for i in tree.query(c, predicate='intersects')]
        if not hit: continue
        y = max(hit)
        if b['y'] < y:
            b['y'] = round(y + 1 + rnd.random() * 14, 2); n += 1
            if b.get('d') and b['d'] <= b['y']: b['d'] = round(b['y'] + 0.01, 2)
    json.dump(B, open(f'{D}/{f}', 'w'), separators=(',', ':')); print(f, n, 'edifici spostati dopo il riempimento')
# strade: non prima della terra su cui stanno; parchi su terra riempita (senza anno): tolti
B = json.load(open(f'{D}/roads.json')); n = 0
U = [q for _, q in ph]
for b in B:
    q = Polygon(b['r']).buffer(0)
    hit = [i for i in tree.query(q, predicate='intersects') if q.intersection(U[i]).area > 0.2 * q.area]
    if hit and b['y'] < max(ph[i][0] for i in hit): b['y'] = float(max(ph[i][0] for i in hit)) + 2; n += 1
json.dump(B, open(f'{D}/roads.json', 'w'), separators=(',', ':')); print('roads.json', n, 'tratti spostati')
K = json.load(open(f'{D}/parks.json'))
keep = [r for r in K if not len(tree.query(Polygon(r).buffer(0).representative_point(), predicate='intersects'))]
json.dump(keep, open(f'{D}/parks.json', 'w'), separators=(',', ':')); print('parks.json', len(K) - len(keep), 'tolti')
# strade moderne non prima della citta': visibili solo quando attorno (60 m) ci sono almeno 4 edifici
A = []
for f in ('buildings.json', 'hist.json'):
    A += [(sum(p[0] for p in b['r']) / len(b['r']), sum(p[1] for p in b['r']) / len(b['r']), b['y']) for b in json.load(open(f'{D}/{f}'))]
AT = STRtree([Point(x, y) for x, y, _ in A]); n = 0
B = json.load(open(f'{D}/roads.json'))
for b in B:
    q = Polygon(b['r']).buffer(0)
    ys = sorted(A[i][2] for i in AT.query(q.buffer(60), predicate='intersects'))
    y = ys[3] if len(ys) >= 4 else 1900.0
    if b['y'] < y: b['y'] = float(round(y, 1)); n += 1
json.dump(B, open(f'{D}/roads.json', 'w'), separators=(',', ':')); print('roads.json', n, 'tratti dopo le case')
# solo Genova (24/12): via gli edifici col centro (media dei vertici) sull'acqua in un qualunque anno di vita. Nessuna eccezione per moli storici.
from shapely.ops import unary_union
C = json.load(open('city_genova.json'))
P = lambda r: Polygon(r).buffer(0)
base = unary_union([(Polygon(r['ext'], r.get('holes', [])) if isinstance(r, dict) else Polygon(r)).buffer(0) for r in json.load(open(f'{D}/land.json'))])
base = base.buffer(C['land_close'], join_style=2).buffer(-C['land_close'], join_style=2)
PH = json.load(open(f'{D}/landphases.json'))
for p in PH: base = base.difference(P(p['r']))
cuts = sorted({float(p[k]) for p in PH for k in ('from', 'to')})
lands = {}
def land_at(y):
    key = tuple(i for i, p in enumerate(PH) if p['from'] <= y < p['to'])
    if key not in lands: lands[key] = prep(unary_union([base] + [P(PH[i]['r']).buffer(1.5, join_style=2) for i in key]))
    return lands[key]
def dry(b):
    r = b['r']; c = Point(sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r)); end = b.get('d') or 9999
    return all(land_at(y).contains(c) for y in [b['y']] + [v for v in cuts if b['y'] < v < end] if y < end)
for f in ('buildings.json', 'hist.json'):
    B = json.load(open(f'{D}/{f}')); keep = [b for b in B if dry(b)]
    json.dump(keep, open(f'{D}/{f}', 'w'), separators=(',', ':')); print(f, len(B) - len(keep), 'edifici sull\'acqua tolti')
