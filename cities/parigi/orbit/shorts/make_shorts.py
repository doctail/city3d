"""Short Parigi (9:16, 24 fps): un monumento, un video (modello Lione/NYC). Citta' ferma all'anno del monumento; il monumento cresce con le sue fasi (lm_year);
zoom esponenziale d'apertura, giro lento 4 gradi/s, spinta finale sulla cima.
Uso (radice repo): PYTHONPATH=. python3 cities/parigi/orbit/shorts/make_shorts.py [chiave ...|all] -> schedule_<chiave>.json (+ crop consigliato)"""
import json, os, math, sys
from shapely.geometry import Polygon
from shapely.ops import unary_union
from kit.regia_kit import continuous_cam
from kit.drone_kit import load_dem
DEM = load_dem('data_parigi')
# chiave: (landmark, anno citta', lm_y0, lm_y1, durata s)   [lm_y1 gia' con +15% di margine di crescita]
ND_ROT = float(os.environ.get('ND_ROT', 153.0))
SHORTS = {
    'eiffel':    ('Eiffel Tower', 1888.0, 1887.07, 1889.6, 40.0, 0.55, 12.0),
    'ndfire':    ('Notre-Dame', 2019.0, 2019.0, 2025.2, 40.0),
    'nd':        ('Notre-Dame', 1190.0, 1190.0, 1360.0, 40.0, 0.6, 14.0),   # gotica 1190-1345, salto a 2019 in 2 s, fuoco e rinascita (override in make)
    'ndgothic':  ('Notre-Dame', 1250.0, 1190.0, 1360.0, 40.0),
    'arc':       ('Arc de Triomphe', 1820.0, 1806.0, 1840.0, 36.0),
    'invalides': ('Les Invalides', 1690.0, 1671.0, 1709.0, 36.0),
    'sacrecoeur': ('Sacré-Cœur', 1895.0, 1875.0, 1918.0, 40.0),
    'pantheon':  ('Panthéon', 1775.0, 1758.0, 1794.0, 36.0),
    'montparnasse': ('Tour Montparnasse', 1971.0, 1969.0, 1974.0, 34.0, 0.65, 10.0),
}


def center_lm(name):
    d = json.load(open('data_parigi/landmarks.json'))['parts']; ps = [p for p in d if p['name'] == name]
    pts = []
    for p in ps:
        if 'r' in p: pts += [tuple(q) for q in p['r']]
        elif 'p0' in p: pts += [tuple(p['p0'][:2]), tuple(p['p1'][:2])]
        elif 'cx' in p: pts.append((p['cx'], p['cy']))
    xs = [q[0] for q in pts]; ys = [q[1] for q in pts]; X = (min(xs) + max(xs)) / 2; Y = (min(ys) + max(ys)) / 2
    H = max([p.get('z1', 0) for p in ps] + [p['p1'][2] for p in ps if 'p1' in p] + [p['p0'][2] for p in ps if 'p0' in p])
    return (X, Y), H, max(max(xs) - min(xs), max(ys) - min(ys))


def make(key):
    name, ycity, y0, y1, DUR = SHORTS[key][:5]; ds, ev = (SHORTS[key][5:7] + (1.0, 0.0))[:2] if len(SHORTS[key]) > 5 else (1.0, 0.0)
    (X, Y), H, W = center_lm(name)
    far = 4.2 * H + 3.0 * W + 160; mid = 2.3 * H + 2.2 * W + 90; end = 1.25 * H + 1.6 * W + 50   # distanze camera (m)
    far, mid, end = far * ds, mid * ds, end * ds
    g0 = float(DEM(X, Y)); zc = lambda u: g0 + 0.42 * H + 0.12 * H * u
    def okel(T, d, el, az, clr=45.0):   # camera mai dentro il rilievo (colline di Lione)
        for e in range(int(el), 76, 3):
            ca = math.radians(e); px = T[0] + d * math.cos(ca) * math.sin(math.radians(az)); py = T[1] + d * math.cos(ca) * math.cos(math.radians(az))
            if T[2] + d * math.sin(ca) >= float(DEM(px, py)) + clr: return float(e)
        return 75.0
    wps = []
    for k in range(0, 9):   # apertura: zoom esponenziale far -> mid in 8 s
        u = k / 8; ue = u * u * (3 - 2 * u)
        T = (X, Y, zc(0) * 0.8); dd = far * (mid / far) ** u; az = 200 + 4.0 * 8.0 * u; wps.append((8.0 * u, T, dd, okel(T, dd, 28 + ev + (14 - 28) * ue, az), az, 35))
    t = 10.0
    while t < DUR - 8.0:   # giro lento 4 gradi/s, distanza in calo piano
        u = (t - 8) / (DUR - 16); T = (X, Y, zc(0.5)); dd = mid * (1 - 0.12 * u); az = 200 + 4.0 * t; wps.append((t, T, dd, okel(T, dd, 14 + ev - 3 * u, az), az, 35)); t += 3.0
    for k in range(1, 9):   # spinta finale verso la cima
        u = k / 8; ue = u * u * (3 - 2 * u); tt = DUR - 8.0 + 8.0 * u
        T = (X, Y, zc(0.5) + (0.30 * H) * ue); dd = mid * 0.88 * (end / (mid * 0.88)) ** u; az = 200 + 4.0 * tt; wps.append((tt, T, dd, okel(T, dd, 11 + ev - 2 * ue, az), az, 35))
    cam = continuous_cam(wps, DUR)
    sched = {'_doc': f'Short {key}: {name}', 'duration': DUR, 'lens': 35, 'years': [[0.0, ycity], [DUR, ycity]], 'cam': cam, 'lm_year': [[2.0, DUR - 2.0, name, y0, y1]],
             'center': [round(X, 1), round(Y, 1)], 'height_m': H}
    if key == 'nd':   # costruzione fino al 1345, in 2 s al 2019 (la citta' corre), poi fuoco (15/4/2019) e rinascita
        sched['years'] = [[0.0, 1190.0], [22.0, 1345.0], [24.0, 2019.0], [DUR, 2019.0]]
        sched['lm_year'] = [[1.0, 22.0, name, 1190.0, 1360.0], [24.0, 38.0, name, 2019.2, 2025.2]]
    if key == 'eiffel':   # modello vero (Johnson Martin, CC BY): rosso-bruno 1889, base quadrata ruotata come le parti parametriche (40 gradi)
        sched['real_models'] = [{'replace': ['Eiffel Tower', 'eiffel'], 'nm': 'Eiffel Tower', 'file': 'cities/parigi/models/eiffel_johnson_martin.blend', 'x': -4061.6, 'y': 596.9, 'height': 312.0,
                                 'rot': 40.0, 'color': '#5a2e1c', 'y0': 1887.07, 'span': 2.53, 'bands': 60}]
    if key == 'nd':
        sched['real_models'] = [{'replace': ['Notre-Dame', 'nd_'], 'nm': 'Notre-Dame', 'color': '#cbbd9d', 'rough': 0.85, 'emit': 0.45, 'file': 'cities/parigi/models/notredame_copybrian.glb', 'x': -1.7, 'y': -10.6, 'height': 96.0, 'strip': 0.03, 'facade_az': 153.6,
                                 'rot': ND_ROT, 'y0': 1190.0, 'span': 170.0, 'bands': 48, 'spire': {'show': [[1860.0, 2019.29], [2024.9, 1e9]]}}]
    if key == 'montparnasse':   # torre procedurale: pianta vera, piani vetro + fascia opaca
        sched['real_models'] = [{'replace': ['Tour Montparnasse', 'montp'], 'nm': 'Tour Montparnasse', 'file': 'cities/parigi/models/montparnasse.glb', 'x': -2047.4, 'y': -1200.2,
                                 'height': 217.0, 'rot': 0.0, 'y0': 1969.0, 'span': 4.0, 'bands': 62}]
    sched['lm_hold_start'] = True
    json.dump(sched, open(f'cities/parigi/orbit/shorts/schedule_{key}.json', 'w'))
    print(f'{key}: {name} H={H:.0f} m, centro ({X:.0f},{Y:.0f}), {int(DUR * 24)} fotogrammi, crop consigliato {X - 900:.0f} {Y - 900:.0f} {X + 900:.0f} {Y + 900:.0f}')



if __name__ == '__main__':
    ks = [k for k in sys.argv[1:] if k != 'all'] or list(SHORTS)
    for k in ks: make(k)
