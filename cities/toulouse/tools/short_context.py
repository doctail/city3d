# Case vere attorno al monumento per lo Short (piante e altezze di oggi, da buildings.json).
# Uso: python short_context.py DATA_DIR  -> tools/monument_short/modelli/toulouse_capitole_contesto.json
import json, math, os, sys
from shapely.geometry import Polygon, box
F, ROT = (6.0, -5.0), math.radians(-7.0)        # centro della facciata reale; rotazione verso il modello
c, s = math.cos(ROT), math.sin(ROT)
keep_out = box(-2, -55, 48, 55)                  # pianta del modello
out = []
for b in json.load(open(os.path.join(sys.argv[1], 'buildings.json'))):
    r = [(c * (x - F[0]) - s * (y - F[1]), s * (x - F[0]) + c * (y - F[1])) for x, y in b['r']]
    if 'd' in b or len(r) < 3 or math.hypot(*r[0]) > 420: continue
    g = Polygon(r).buffer(0)
    if g.is_empty or g.intersection(keep_out).area > .15 * g.area: continue
    out.append({'r': [[round(x, 1), round(y, 1)] for x, y in r], 'h': round(b['h'], 1)})
json.dump(out, open(os.path.join(os.path.dirname(__file__), '../../../tools/monument_short/modelli/toulouse_capitole_contesto.json'), 'w'), separators=(',', ':'))
print(len(out))
