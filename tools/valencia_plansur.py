"""Plan Sur (1964-69): il cantiere del nuovo alveo avanza a tratti da ovest (monte) al mare; argini ocra e scavo scuro.
Il vecchio letto asciutto (1970-85) diventa ghiaia chiara. Riscrive history.water in cities/valencia/story.json (idempotente):
hist_kit ne fa landphases.json. L'acqua compare a 1969.97 (deviazione del 22/12/1969). Uso (radice repo): python3 tools/valencia_plansur.py"""
import json, math
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union, substring

P = 'cities/valencia/story.json'; NAME = 'New Turia channel'; N = 14; Y0, Y1, END = 1964.0, 1968.9, 1969.97
KX, KY = 111320 * math.cos(math.radians(39.47)), 110900.0
txt = open(P).read(); S = json.loads(txt); W = S['history']['water']
full = [p for p in W if p['name'] == NAME + ' (field)' and p['to'] == Y0]
if not full:
    raise SystemExit('gia\' fatto')
ring = [(lo * KX, la * KY) for la, lo in full[0]['ring']]; poly = Polygon(ring).buffer(0)
# sponda: meta' anello, fra i due punti estremi (ovest = monte, est = mare)
i = min(range(len(ring)), key=lambda k: ring[k][0]); j = max(range(len(ring)), key=lambda k: ring[k][0])
side = LineString(ring[i:j + 1] if i < j else ring[i:] + ring[:j + 1])
if side.length > poly.length * 0.7:
    side = LineString((ring[j:i + 1] if j < i else ring[j:] + ring[:i + 1])[::-1])
src = full[0].get('src'); out = []
for p in W:
    if p['name'].startswith(NAME): continue
    if p['name'].startswith('Old Turia bed (dry)'): p['c'] = 'drybed'
    out.append(p)


def add(g, a, b, c, nm):
    for q in getattr(g, 'geoms', [g]):
        if q.geom_type == 'Polygon' and q.area > 200:
            r = [[round(y / KY, 6), round(x / KX, 6)] for x, y in q.exterior.coords][:-1]
            e = {'name': nm, 'ring': r, 'from': a, 'to': b, 'c': c, 'conf': 'medium'}
            if src is not None: e['src'] = src
            out.append(e)


done = Polygon()
for k in range(N):
    seg = substring(side, k / N, (k + 1) / N, normalized=True).buffer(320)
    piece = (poly.difference(done) if k == N - 1 else poly.intersection(seg).difference(done))
    done = unary_union([done, piece])
    y = round(Y0 + (Y1 - Y0) * k / (N - 1), 2)
    trench = piece.intersection(poly.buffer(-38))
    add(piece, -9999, y, 'field', f'{NAME} (field) {k}')
    add(piece.difference(trench), y, END, 'site', f'{NAME} (banks) {k}')
    add(trench, y, END, 'dig', f'{NAME} (trench) {k}')
S['history']['water'] = out
open(P, 'w').write(json.dumps(S, indent=1, ensure_ascii=False) + ('\n' if txt.endswith('\n') else ''))
print('tratti', N, 'voci', len(out), 'lunghezza sponda', int(side.length))
