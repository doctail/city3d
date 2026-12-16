"""Scrive in cities/marseille/story.json history.water la base rocciosa dei forti (idempotente: sostituisce le voci "<Forte> rock base").
Per ogni forte: impronta massima delle parti del monumento (data_marseille/landmarks.json) + margine 10 m, meno la terra gia' presente
(land.json chiusa con land_close, come build_render) -> SOLO la parte che oggi e' acqua. Entra come landphase 'rock' (calcare grigio-beige, build_render) dal primo anno del forte:
prima dell'anno e dove c'e' gia' terra non cambia nulla. Uso: python3 make_fort_base.py [--write] [DATA]"""
import json, sys, os
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..')); sys.path.insert(0, R)
from kit.geo import Proj
args = [x for x in sys.argv[1:] if not x.startswith('--')]
D = args[0] if args else R + '/data_marseille'
SP = R + '/cities/marseille/story.json'
story = json.load(open(SP)); P = Proj.of(story)
LC = json.load(open(R + '/city_marseille.json')).get('land_close', 45)
land = unary_union([(Polygon(r['ext'], r.get('holes', [])) if isinstance(r, dict) else Polygon(r)).buffer(0) for r in json.load(open(D + '/land.json'))]).buffer(LC, join_style=2).buffer(-LC, join_style=2)
LM = json.load(open(D + '/landmarks.json'))
MARGIN = 10.0
FORTS = {'Fort Saint-Jean': 'S2'}   # Saint-Nicolas misurato 0 m2 su acqua (qa/fort/REPORT): nessuna base
def foot(p): return Polygon(p['r']).buffer(0) if p.get('r') else Point(p['cx'], p['cy']).buffer(p['rad'], 8)
new = []
for name in FORTS:
    ps = [p for p in LM['parts'] if p['name'] == name]
    y0 = min(p['y'] for p in ps)
    fp = unary_union([foot(p) for p in ps]).buffer(MARGIN, quad_segs=4)
    water = fp.difference(land)
    for g in getattr(water, 'geoms', [water]):
        if g.geom_type != 'Polygon' or g.area < 20: continue
        ring = [list(map(lambda v: round(v, 6), P.inv(x, y))) for x, y in list(g.simplify(0.3).exterior.coords)[:-1]]
        new.append({'name': name + ' rock base', 'ring': ring, 'from': float(int(y0) - 1), 'to': 2030, 'c': 'rock', 'conf': 'medium', 'src': ['S2', 'S21'],
                    'note': f'{name} stands on a rocky spur with sea on three sides; the footprint of the landmark model (+{MARGIN:.0f} m margin) must rest on rock, not on water. Only the part that is sea in the land polygon ({g.area:.0f} m2) is added, from one year before the fort\'s first year (1659: the model starts to grow at 1659.95 during the zoom).'})
        print(name, 'pezzo', round(g.area), 'm2 da', y0)
w = [x for x in story['history']['water'] if not x.get('name', '').endswith(' rock base')]
story['history']['water'] = w + new
if '--write' in sys.argv:
    open(SP, 'w').write(json.dumps(story, indent=1, ensure_ascii=False) + '\n'); print('scritto', SP, len(new), 'voci')
