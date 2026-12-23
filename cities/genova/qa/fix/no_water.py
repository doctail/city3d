"""Edifici di oggi (e predecessori) su terra riempita dopo il loro anno estratto a caso: l'anno sale a quello del riempimento. Idempotente."""
import json, os, random, sys
from shapely import STRtree
from shapely.geometry import Polygon, Point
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
