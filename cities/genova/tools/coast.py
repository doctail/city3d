"""history.water di Genova = (mare oltre la vecchia linea di costa, tracciata a mano) x (terra di oggi, DATA/land.json).
Uso: python cities/genova/tools/coast.py [DATA]   (riscrive story.json -> history.water; date e costa approssimate)"""
import json, math, os, random, sys
from shapely.geometry import Polygon, box
from shapely.ops import unary_union, split
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'data_genova')
P = os.path.join(ROOT, 'cities/genova/story.json'); S = json.load(open(P))
la0, lo0 = S['city']['lat0'], S['city']['lon0']; k = math.cos(math.radians(la0)) * 111320.0
xy = lambda la, lo: ((lo - lo0) * k, (la - la0) * 110540.0)
ll = lambda x, y: [round(la0 + y / 110540.0, 6), round(lo0 + x / k, 6)]
# costa prima dei riempimenti, da ovest a est (lat, lon)
COAST = [(44.4150, 8.822), (44.4235, 8.840), (44.4195, 8.855), (44.4150, 8.870), (44.4125, 8.8780), (44.4110, 8.8820), (44.4094, 8.8900),
         (44.4090, 8.9000), (44.4072, 8.9028), (44.4060, 8.9035), (44.4051, 8.9027), (44.4043, 8.9033), (44.4035, 8.9041), (44.4037, 8.9051),
         (44.4044, 8.9054), (44.4047, 8.9064), (44.4057, 8.9060), (44.4067, 8.9071), (44.4078, 8.9078), (44.4090, 8.9090), (44.4130, 8.9120),
         (44.4152, 8.9175), (44.4148, 8.9200), (44.4137, 8.9235), (44.4115, 8.9268), (44.4092, 8.9280), (44.4070, 8.9270),
         (44.4062, 8.9243), (44.4054, 8.9245), (44.4050, 8.9272), (44.4020, 8.9305), (44.3990, 8.9335), (44.3965, 8.9370),
         (44.3957, 8.9420), (44.3945, 8.9480), (44.3900, 8.9520)]
def natural(pts, step=60.0, amp=0.16, depth=3):
    """Costa morbida e frastagliata: spline di Catmull-Rom sui punti a mano + spostamento casuale (seme fisso) dei punti medi."""
    P = [pts[0]] + pts + [pts[-1]]; out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        n = max(1, int(math.dist(b, c) / step))
        for i in range(n):
            t = i / n
            out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    out.append(pts[-1]); rnd = random.Random(5)
    for _ in range(depth):
        nxt = [out[0]]
        for a, b in zip(out, out[1:]):
            L = math.dist(a, b)
            if L > 12:
                k_ = rnd.uniform(-amp, amp) * min(L, 90.0) / L
                nxt.append(((a[0] + b[0]) / 2 - (b[1] - a[1]) * k_, (a[1] + b[1]) / 2 + (b[0] - a[0]) * k_))
            nxt.append(b)
        out = nxt
    return out
sea = Polygon(natural([xy(*p) for p in COAST]) + [xy(44.370, 8.952), xy(44.370, 8.822)]).buffer(0)
land = unary_union([Polygon(r['ext'], r.get('holes', [])).buffer(0) if isinstance(r, dict) else Polygon(r).buffer(0) for r in json.load(open(os.path.join(D, 'land.json')))])
made = sea.intersection(land)
# pezzetti di molo/terra staccati che restano in mare prima dei riempimenti: vanno con la loro fascia
rest = land.difference(made.buffer(2))
bits = [g for g in getattr(rest, 'geoms', [rest]) if g.area < 40000 and g.intersects(sea.buffer(150))]
made = unary_union([made] + bits); sea = unary_union([sea] + [g.buffer(1) for g in bits])
def band(lo_a, lo_b, la_a=44.36, la_b=44.44): return box(*xy(la_a, lo_a), *xy(la_b, lo_b))
BANDS = [  # nome, riquadro, anno, fonte
    ('Inner harbour quays', band(8.915, 8.936, 44.4045, 44.44), 1885, 'S33'),
    ('Eastern docks and dry docks', band(8.915, 8.936, 44.36, 44.4045), 1900, 'S33'),
    ('Western outer harbour', band(8.902, 8.915), 1900, 'S33'),
    ('Sampierdarena port basins', band(8.882, 8.902), 1930, 'S33'),
    ('Cornigliano, airport and steelworks landfill', band(8.80, 8.882), 1954, 'S27'),
    ('Fair waterfront at the Foce', band(8.936, 8.960), 1960, 'S3')]
def parts(g):
    for p in getattr(g, 'geoms', [g]):
        if p.geom_type != 'Polygon': continue
        p = p.simplify(2)
        if p.area < 50: continue
        if p.interiors:   # le lastre hanno solo il contorno: si taglia sul primo buco
            cx = p.interiors[0].centroid.x
            for h in (box(-1e6, -1e6, cx, 1e6), box(cx, -1e6, 1e6, 1e6)): yield from parts(p.intersection(h))
        else: yield p
out = []
for nm, b, y, src in BANDS:
    for p in parts(made.intersection(b).buffer(8, join_style=2).intersection(sea).intersection(b)):
        out.append({'name': nm, 'ring': [ll(*q) for q in list(p.exterior.coords)[:-1]], 'from': y, 'to': 9999, 'c': 'site', 'src': [src], 'conf': 'low',
                    'note': 'Today\'s land seaward of a hand-drawn old shoreline (tools/coast.py). Date approximate.'})
S['history']['water'] = out
S['city']['style'] = dict(S['city'].get('style', {}), site_ground='#a79f8f')
json.dump(S, open(P, 'w'), indent=1, ensure_ascii=False)
print(len(out), 'lastre;', round(made.area / 1e4), 'ha di riempimenti')
