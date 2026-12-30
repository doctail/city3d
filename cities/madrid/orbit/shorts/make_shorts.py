"""Short Madrid (9:16, 24 fps, 3 x 28 s) in UNA sola regia (una sola scena sul pod): 0-28 Bernabeu, 28-56 incendio dell'Alcazar e Palazzo Reale,
56-84 la corte del 1561. overlay_short.py taglia i tre Short. Uso (radice repo): PYTHONPATH=. python3 cities/madrid/orbit/shorts/make_shorts.py <data_dir>
-> cities/madrid/orbit/shorts/schedule_shorts.json"""
import json, os, sys
from kit.regia_kit import continuous_cam
from kit.drone_kit import load_dem

DEM = load_dem(sys.argv[1] if len(sys.argv) > 1 else 'data_madrid')
D, F = 28.0, 1.0 / 24
CAM, YEARS, LMY = [], [], []


def seg(base, keys, last=False):
    """un tratto senza stacchi: chiavi (t nello Short, distanza, elevazione, azimut bussola, punto, quota sul terreno)."""
    w = [(base + t, (p[0], p[1], float(DEM(*p)) + z), d, el, az, 35) for t, d, el, az, p, z in keys]
    c = continuous_cam(w, 3 * D, dt=F)
    CAM.extend(c)


def years(base, keys): YEARS.extend([base + t, y] for t, y in keys)


def lm(base, name, steps):
    """steps: [(t_fine, anno_inizio, anno_fine)] contigui da 0 a D."""
    t0 = 0.0
    for t1, a, b in steps:
        LMY.append([round(base + t0, 3), round(base + t1 - (0.001 if t1 < D else 0), 3), name, a, b]); t0 = t1


CUT = 2.0
# ---------------- 1) Bernabeu: finito nei campi (1947), cantiere, poi la citta' lo inghiotte
B = (1326.0, 3993.0)
seg(0, [(0.0, 640, 30, 205, B, 12), (CUT - F, 600, 30, 214, B, 12)])
seg(0, [(CUT, 700, 34, 188, B, 8), (8.5, 620, 32, 232, B, 12), (11.0, 800, 36, 244, B, 8), (18.0, 1900, 42, 272, B, 0),
        (23.0, 2100, 42, 292, B, 0), (D - F, 760, 33, 330, B, 14)])
years(0, [(0, 1947.95), (CUT - F, 1947.95), (CUT, 1945.3), (8.5, 1947.95), (9.3, 1947.95), (23.0, 2000.0), (D - F, 2000.0)])
lm(0, 'Santiago Bernabéu Stadium', [(CUT, 1948.5, 1948.5), (8.5, 1945.45, 1948.5), (D, 1948.5, 1948.5)])
lm(0, 'Alcázar of Madrid', [(D, 1945.0, 1945.0)])   # demolito
lm(0, 'Royal Palace', [(D, 1945.0, 1950.0)])

# ---------------- 2) Alcazar in fiamme, rovine, Palazzo Reale
A = (-904.0, 115.0)
seg(D, [(0.0, 330, 27, 262, A, 16), (CUT - F, 310, 27, 268, A, 16)])
seg(D, [(CUT, 380, 30, 232, A, 12), (6.0, 340, 30, 250, A, 12), (10.0, 370, 33, 270, A, 8), (13.0, 520, 36, 277, A, 8),
        (19.0, 500, 33, 292, A, 10), (23.0, 470, 30, 306, A, 14), (D - F, 700, 36, 334, A, 10)])
years(D, [(0, 1735.0), (10.0, 1735.0), (10.0 + F, 1737.0), (12.0, 1738.0), (23.0, 1755.0), (D - F, 1755.9)])
lm(D, 'Alcázar of Madrid', [(CUT, 1735.0, 1735.0), (4.0, 1734.0, 1734.0), (6.5, 1734.99, 1735.0), (10.0, 1735.0, 1737.0), (12.0, 1737.0, 1737.7), (D, 1740.0, 1740.0)])
lm(D, 'Royal Palace', [(12.0, 1737.9, 1737.9), (22.0, 1738.0, 1760.0), (D, 1760.0, 1760.0)])
lm(D, 'Santiago Bernabéu Stadium', [(D, 1735.0, 1735.0)])   # ogni monumento va elencato in ogni tratto, se no build_render tiene l'ultimo anno

# ---------------- 3) 1561: la corte arriva, la citta' si moltiplica (mura nuove 1625)
OLD, BIG = (-420.0, -150.0), (-200.0, -20.0)
seg(2 * D, [(0.0, 2300, 40, 258, BIG, 0), (CUT - F, 2150, 40, 263, BIG, 0)])
seg(2 * D, [(CUT, 950, 34, 235, OLD, 0), (7.0, 1200, 35, 255, OLD, 0), (15.0, 1700, 38, 280, OLD, 0), (22.0, 2250, 41, 298, BIG, 0),
            (D - F, 2000, 38, 326, BIG, 0)], last=True)
years(2 * D, [(0, 1630.0), (CUT - F, 1630.0), (CUT, 1561.0), (7.0, 1561.0), (15.0, 1590.0), (22.0, 1625.0), (D, 1630.0)])

for n_, y_ in (('Santiago Bernabéu Stadium', 1561.0), ('Royal Palace', 1561.0), ('Alcázar of Madrid', 1600.0)): lm(2 * D, n_, [(D, y_, y_)])

json.dump({'_doc': 'Short Madrid 1-3', 'duration': 3 * D, 'lens': 35, 'road_jitter': True, 'years': YEARS, 'cam': CAM, 'lm_year': LMY},
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'schedule_shorts.json'), 'w'), ensure_ascii=False)
print('ok', int(3 * D * 24), 'fotogrammi', len(CAM), 'chiavi')
