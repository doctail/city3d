"""Area (m2) of each fort footprint (union of landmark parts alive in year y) that falls on water, per year.
Land(y) = same logic as qa/water_count.py (land.json closed with land_close, minus landphases, plus active phases).
Uso: python3 cities/marseille/qa/fort/measure_fort.py [DATA] [anni]   (DATA default data_marseille; YB_FORT=1 -> applica anche fort_base.json se in DATA)"""
import json, sys, os, math
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
D = sys.argv[1] if len(sys.argv) > 1 else R + '/data_marseille'
LC = json.load(open(R + '/city_marseille.json')).get('land_close', 45)
land = unary_union([(Polygon(r['ext'], r.get('holes', [])) if isinstance(r, dict) else Polygon(r)).buffer(0) for r in json.load(open(D + '/land.json'))]).buffer(LC, join_style=2).buffer(-LC, join_style=2)
PH = json.load(open(D + '/landphases.json'))
base = land.difference(unary_union([Polygon(p['r']).buffer(0) for p in PH]))
def land_at(y, extra=True):
    g = unary_union([base] + [Polygon(p['r']).buffer(0).buffer(1.5, join_style=2) for p in PH if p['from'] <= y < p['to']])
    if extra and os.path.exists(D + '/fort_base.json'):
        g = unary_union([g] + [Polygon(p['r']).buffer(0) for p in json.load(open(D + '/fort_base.json')) if p['from'] <= y < p['to']])
    return g
LM = json.load(open(D + '/landmarks.json'))
def foot(p):
    if p.get('r'): return Polygon(p['r']).buffer(0)
    return Point(p['cx'], p['cy']).buffer(p['rad'], 8)
def fp_at(name, y):
    return unary_union([foot(p) for p in LM['parts'] if p['name'] == name and p['y'] <= y and (p.get('d') is None or p['d'] > y)])
if __name__ == '__main__':
    yrs = [float(v) for v in (sys.argv[2].split(',') if len(sys.argv) > 2 else '1447,1500,1660,1665,1700,1800,1900,1943.0,1990,2026'.split(','))]
    for n in ['Fort Saint-Jean', 'Fort Saint-Nicolas', "King Rene's Tower"]:
        for y in yrs:
            f = fp_at(n, y)
            if f.is_empty: continue
            w = f.difference(land_at(y)); print(f'{n:20s} {y:7.0f} footprint {f.area:8.0f} m2  su acqua {w.area:7.0f} m2 ({100*w.area/f.area:4.1f}%)')
