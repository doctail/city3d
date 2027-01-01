# Case vere attorno al monumento per lo Short (piante e altezze di oggi, da buildings.json).
# Uso: python short_context.py DATA_DIR  -> tools/monument_short/modelli/toulouse_<nome>_contesto.json
import json, math, os, sys
from shapely.geometry import Polygon, box
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..'))
from kit import geo
# nome: (centro reale in metri, rotazione verso il modello, pianta del modello)
P = geo.Proj.of(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../story.json'))))
M = {'capitole': ((6.0, -5.0), -7.0, (-2, -55, 48, 55)), 'saint_sernin': (P.L(43.60838, 1.44197), -8.0, (-61, -36, 63, 36))}
for name, (F, rot, pl) in M.items():
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); keep_out = box(*pl); out = []
    for b in json.load(open(os.path.join(sys.argv[1], 'buildings.json'))):
        r = [(c * (x - F[0]) - s * (y - F[1]), s * (x - F[0]) + c * (y - F[1])) for x, y in b['r']]
        if 'd' in b or len(r) < 3 or math.hypot(*r[0]) > 420: continue
        g = Polygon(r).buffer(0)
        if g.is_empty or g.intersection(keep_out).area > .15 * g.area: continue
        out.append({'r': [[round(x, 1), round(y, 1)] for x, y in r], 'h': round(b['h'], 1)})
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../tools/monument_short/modelli/toulouse_%s_contesto.json' % name), 'w'), separators=(',', ':'))
    print(name, len(out))
