# Parchi (DATA/parks.json, lista di anelli): toglie le parti su ACQUA (land.json chiusa con land_close) e sotto gli edifici attuali (buildings.json, +2 m),
# cosi' gli alberi (lift/scala di city_X.json) non finiscono sull'acqua ne' sui tetti. Un anello per pezzo senza buchi (i buchi si tagliano con linee orizzontali).
# Uso: python tools/pulisci_parchi.py DATA_DIR city_X.json   (idempotente: salva parks_prefiltro.json.gz la prima volta e parte sempre da quello)
import json, sys, os, gzip, shutil
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union, split
from shapely.strtree import STRtree
D, C = sys.argv[1], json.load(open(sys.argv[2])); LC = C.get('land_close', 45)
land = unary_union([(Polygon(r['ext'], r.get('holes', [])) if isinstance(r, dict) else Polygon(r)).buffer(0) for r in json.load(open(f'{D}/land.json'))]).buffer(LC, join_style=2).buffer(-LC, join_style=2)
bk, fn = f'{D}/parks_prefiltro.json.gz', f'{D}/parks.json'
if not os.path.exists(bk):
    with open(fn, 'rb') as f, gzip.open(bk, 'wb') as g: shutil.copyfileobj(f, g)
P = json.load(gzip.open(bk))
bl = unary_union([Polygon(b['r']).buffer(2.0, join_style=2) for b in json.load(open(f'{D}/buildings.json')) if len(b['r']) > 2]) if os.path.exists(f'{D}/buildings.json') else Polygon()
def holeless(g, depth=0):
    if g.is_empty: return []
    if isinstance(g, Polygon):
        if not g.interiors or depth > 6: return [Polygon(g.exterior)] if not g.interiors else [g]
        h = max(g.interiors, key=lambda i: Polygon(i).area); y = Polygon(h).centroid.y; x0, _, x1, _ = g.bounds
        out = []
        for part in split(g, LineString([(x0 - 1, y), (x1 + 1, y)])).geoms: out += holeless(part, depth + 1)
        return out
    out = []
    for q in getattr(g, 'geoms', []): out += holeless(q, depth)
    return out
new = []; a0 = a1 = 0
for r in P:
    p = Polygon(r).buffer(0); a0 += p.area
    g = p.intersection(land).difference(bl)
    for q in holeless(g):
        if isinstance(q, Polygon) and q.area > 150 and not q.interiors:
            a1 += q.area; new.append([[round(x, 1), round(y, 1)] for x, y in list(q.exterior.coords)[:-1]])
json.dump(new, open(fn, 'w'))
print(f'[parchi] {len(P)} anelli -> {len(new)}; area {a0 / 1e4:.0f} -> {a1 / 1e4:.0f} ha')
