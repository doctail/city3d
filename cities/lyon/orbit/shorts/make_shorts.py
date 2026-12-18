"""Short Lione (9:16, 24 fps): un monumento, un video (modello: cities/nyc/shorts/esb/make_short.py).
Citta' ferma all'anno del monumento; il monumento cresce con le sue fasi (lm_year); zoom esponenziale d'apertura, giro lento 4 gradi/s, spinta finale sulla cima.
Uso (radice repo): PYTHONPATH=. python3 cities/lyon/orbit/shorts/make_shorts.py [chiave ...|all] -> cities/lyon/orbit/shorts/schedule_<chiave>.json (+ tabella in stdout)"""
import json, math, sys
from shapely.geometry import Polygon
from shapely.ops import unary_union
from kit.regia_kit import continuous_cam
from kit.drone_kit import load_dem
DEM = load_dem('data_lyon')
M = 'cities/lyon/models/'
# chiave: (nome landmark in story, profilo, anno citta', lm_y0, lm_y1, durata s, quota centro / H, scala distanza)
SHORTS = {
    'partdieu':   ('Tour Part-Dieu', 'partdieu_profile.json', 1975.5, 1974.0, 1977.25, 40.0),
    'fourviere':  ('Basilica of Fourvière', 'fourviere_profile.json', 1878.0, 1872.0, 1884.0, 40.0),
    'incity':     ('Incity Tower', 'incity_profile.json', 2014.0, 2013.0, 2015.4, 36.0),
    'saintjean':  ('Saint-Jean Cathedral', 'saintjean_profile.json', 1328.0, 1180.0, 1476.0, 40.0),
    'justice':    ('Palais de Justice', 'justice_profile.json', 1838.0, 1835.0, 1842.0, 34.0),
    'confluences': ('Musée des Confluences', 'confluences_profile.json', 2012.0, 2010.5, 2014.9, 36.0),
    'opera':      ('Opéra de Lyon', 'opera_profile.json', 1829.0, 1827.0, 1831.0, 34.0),
    'amphitheatre': ('Amphitheatre of the Three Gauls', None, 19.0, 16.95, 19.05, 36.0),   # preset ellisse romana (nessun profilo)
    'theatre':    ('Roman Theatre of Fourvière', None, -14.0, -16.05, -13.95, 34.0),
    'tourmetal':  ('Fourvière Metal Tower', 'tourmetal_profile.json', 1893.0, 1892.0, 1894.3, 34.0),
}


def center(fn):
    d = json.load(open(fn)); H = float(d['height_m'])
    base = unary_union([Polygon(q['r']).buffer(0) for q in d['slices'] if q['z0'] < 6.0])
    c = base.centroid; return (c.x, c.y), H, math.sqrt(base.area)


def center_lm(name):
    d = json.load(open('data_lyon/landmarks.json'))['parts']; ps = [p for p in d if p['name'] == name]
    base = unary_union([Polygon(p['r']).buffer(0) for p in ps if p.get('z0', 0) < 6.0]); c = base.centroid
    return (c.x, c.y), max(p.get('z1', 0) for p in ps), math.sqrt(base.area)


def make(key):
    name, prof, ycity, y0, y1, DUR = SHORTS[key]
    (X, Y), H, W = center(M + prof) if prof else center_lm(name)
    far = 4.2 * H + 3.0 * W + 160; mid = 2.3 * H + 2.2 * W + 90; end = 1.25 * H + 1.6 * W + 50   # distanze camera (m)
    g0 = float(DEM(X, Y)); zc = lambda u: g0 + 0.42 * H + 0.12 * H * u
    def okel(T, d, el, az, clr=45.0):   # camera mai dentro il rilievo (colline di Lione)
        for e in range(int(el), 76, 3):
            ca = math.radians(e); px = T[0] + d * math.cos(ca) * math.sin(math.radians(az)); py = T[1] + d * math.cos(ca) * math.cos(math.radians(az))
            if T[2] + d * math.sin(ca) >= float(DEM(px, py)) + clr: return float(e)
        return 75.0
    wps = []
    for k in range(0, 9):   # apertura: zoom esponenziale far -> mid in 8 s
        u = k / 8; ue = u * u * (3 - 2 * u)
        T = (X, Y, zc(0) * 0.8); dd = far * (mid / far) ** u; az = 200 + 4.0 * 8.0 * u; wps.append((8.0 * u, T, dd, okel(T, dd, 28 + (14 - 28) * ue, az), az, 35))
    t = 10.0
    while t < DUR - 8.0:   # giro lento 4 gradi/s, distanza in calo piano
        u = (t - 8) / (DUR - 16); T = (X, Y, zc(0.5)); dd = mid * (1 - 0.12 * u); az = 200 + 4.0 * t; wps.append((t, T, dd, okel(T, dd, 14 - 3 * u, az), az, 35)); t += 3.0
    for k in range(1, 9):   # spinta finale verso la cima
        u = k / 8; ue = u * u * (3 - 2 * u); tt = DUR - 8.0 + 8.0 * u
        T = (X, Y, zc(0.5) + (0.30 * H) * ue); dd = mid * 0.88 * (end / (mid * 0.88)) ** u; az = 200 + 4.0 * tt; wps.append((tt, T, dd, okel(T, dd, 11 - 2 * ue, az), az, 35))
    cam = continuous_cam(wps, DUR)
    sched = {'_doc': f'Short {key}: {name}', 'duration': DUR, 'lens': 35, 'years': [[0.0, ycity], [DUR, ycity]], 'cam': cam, 'lm_year': [[2.0, DUR - 2.0, name, y0, y1]],
             'center': [round(X, 1), round(Y, 1)], 'height_m': H}
    json.dump(sched, open(f'cities/lyon/orbit/shorts/schedule_{key}.json', 'w'))
    print(f'{key}: {name} H={H:.0f} m, centro ({X:.0f},{Y:.0f}), {int(DUR * 24)} fotogrammi, crop consigliato {X - 900:.0f} {Y - 900:.0f} {X + 900:.0f} {Y + 900:.0f}')


def make_city(key='lyon2000', DUR=32.0):
    """Short a citta' intera: 2.000 anni in ~30 s, giro 3 gradi/s a quota alta, centro = c_path come nel Long"""
    import numpy as np
    from importlib.machinery import SourceFileLoader
    CP = [[-43, -1000, -600], [1180, -500, -660], [1500, -250, -300], [1800, -50, -200], [1900, 350, -500], [1977, 750, -700], [2026, 800, -800]]
    Yk = [(0.0, -43.0), (2.0, -43.0), (7.0, 300.0), (12.0, 1180.0), (17.0, 1750.0), (22.0, 1900.0), (27.0, 1990.0), (30.0, 2026.0), (DUR, 2026.0)]
    yat = lambda t: float(np.interp(t, [a for a, b in Yk], [b for a, b in Yk]))
    wps = []
    for t in np.arange(0.0, DUR + 0.01, 2.0):
        y = yat(t); x0 = float(np.interp(y, [c[0] for c in CP], [c[1] for c in CP])); y0 = float(np.interp(y, [c[0] for c in CP], [c[2] for c in CP]))
        wps.append((float(t), (x0, y0, 0.0), 3300.0 - 500.0 * (t / DUR), 40.0, 200 + 3.0 * t, 35))
    cam = continuous_cam(wps, DUR)
    sched = {'_doc': 'Short citta intera: 2.000 anni in 30 s', 'duration': DUR, 'lens': 35, 'years': [[round(a, 2), round(b, 2)] for a, b in Yk], 'cam': cam, 'lm_year': []}
    json.dump(sched, open(f'cities/lyon/orbit/shorts/schedule_{key}.json', 'w')); print(f'{key}: citta intera, {int(DUR * 24)} fotogrammi')


def make_bridges(key='bridges1944', DUR=36.0):
    """Evento: i ponti fatti saltare (2-3 sett. 1944). Anno 1944.55 -> 1944.80 durante il giro; nessun monumento"""
    wps = [(float(tt), (-100.0, -1100.0, 0.0), 2600.0 - 500.0 * math.sin(math.pi * tt / DUR), 36.0, 200 + 4.0 * tt, 35) for tt in range(0, int(DUR) + 1, 3)]
    sched = {'_doc': 'Short ponti 1944', 'duration': DUR, 'lens': 35, 'years': [[0.0, 1944.55], [DUR, 1944.80]], 'cam': continuous_cam(wps, DUR), 'lm_year': []}
    json.dump(sched, open(f'cities/lyon/orbit/shorts/schedule_{key}.json', 'w')); print(f'{key}: evento, {int(DUR * 24)} fotogrammi')


if __name__ == '__main__':
    if 'all' in sys.argv or len(sys.argv) == 1: make_bridges()
    if 'all' in sys.argv or len(sys.argv) == 1: make_city()
    if 'lyon2000' in sys.argv: make_city(); sys.argv.remove('lyon2000')
    ks = [k for k in sys.argv[1:] if k != 'all'] or list(SHORTS)
    for k in ks: make(k)
