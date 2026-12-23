"""Short Valencia (9:16, 24 fps, 26 s): un monumento, un video. Apertura col risultato finito (1,5 s), stacco sul sito vuoto, crescita.
Il monumento cresce con lm_year a segmenti CONTIGUI (tra un segmento e l'altro non c'e' mai un buco: altrimenti build_render userebbe l'anno
della citta' e il monumento apparirebbe finito). L'anno della citta' non salta mai (nello stacco cambiano solo i monumenti).
Uso (radice repo): PYTHONPATH=. python3 cities/valencia/orbit/shorts/make_shorts.py <data_dir>  -> schedule_valencia_short1.json, _short2.json (radice)"""
import json, sys
from kit.regia_kit import continuous_cam
from kit.drone_kit import load_dem

DEM = load_dem(sys.argv[1] if len(sys.argv) > 1 else 'data_valencia')
DUR = 26.0
CUT = 1.5                      # fine dell'apertura col risultato finito
LCUT = CUT - 0.02              # i monumenti cambiano gia' sul primo fotogramma del nuovo tratto (t = 1,5 s)


def cam(*parts):
    """parts: tratti separati da uno stacco; ogni tratto e' una lista di (t, distanza, elevazione, azimut bussola, punto, quota)."""
    out = []
    for i, keys in enumerate(parts):
        w = [(t, (p[0], p[1], float(DEM(*p)) + z), d, el, az, 35) for t, d, el, az, p, z in keys]
        c = continuous_cam(w, DUR, dt=1 / 24)
        out += c if i == len(parts) - 1 else c[:-1]          # l'ultima chiave del tratto cade sul primo fotogramma del successivo
    return out


def lm(name, steps):
    """steps: [(t_fine, anno_inizio, anno_fine)] contigui da 0 a DUR."""
    out, t0 = [], 0.0
    for t1, a, b in steps:
        out.append([t0, t1, name, a, b]); t0 = t1
    return out


def grow(name, before, t0, t1, a, b):
    """finito nell'apertura, poi non costruito, poi cresce fra t0 e t1 e resta finito."""
    return lm(name, [(LCUT, b, b), (t0, before, before), (t1, a, b), (DUR, b, b)])


def toppe():
    """Le piattaforme dei monumenti (landphases) bucano la terra anche prima del loro anno e li' si vede l'acqua: finti laghetti nel 1996.
    Toppa a parco fino all'anno di inizio di ognuna."""
    d = sys.argv[1] if len(sys.argv) > 1 else 'data_valencia'
    out = []
    for e in json.load(open(d + '/landphases.json')):
        x = sum(p[0] for p in e['r']) / len(e['r']); y = sum(p[1] for p in e['r']) / len(e['r'])
        if 1400 < x < 3100 and -3000 < y < -1500 and e['from'] >= 1997: out.append({'r': e['r'], 'from': 0, 'to': e['from'], 'c': 'park'})
    return out


def short1():
    # Cattedrale (1262-1300), Micalet (1381-1429), Puerta de los Hierros (1703-41); citta' ferma al 1741
    N, F = (46.0, 11.0), (34.0, 4.0)          # centro della Cattedrale; poi Micalet e facciata
    hook = [(0.0, 215, 36, 214, F, 20), (CUT - 1 / 24, 195, 36, 224, F, 20)]
    main = [(CUT, 215, 38, 150, N, 14), (3.0, 330, 40, 146, N, 14), (6.5, 290, 39, 162, N, 20), (10.0, 270, 38, 182, N, 24),
            (15.0, 235, 39, 204, F, 24), (21.0, 195, 38, 220, F, 22), (DUR, 165, 33, 250, F, 28)]
    y = lm('Cathedral', [(LCUT, 1743.0, 1743.0), (3.0, 1261.0, 1261.0), (10.0, 1261.9, 1300.0), (15.0, 1300.0, 1300.0),
                         (21.0, 1702.9, 1743.0), (DUR, 1743.0, 1743.0)])
    y += grow('Micalet', 1380.0, 10.0, 15.0, 1380.9, 1431.0)
    return {'_doc': 'Short 1 Valencia: Cattedrale', 'duration': DUR, 'lens': 35, 'road_jitter': True,
            'years': [[0.0, 1741.0], [DUR, 1741.0]], 'cam': cam(hook, main), 'lm_year': y}


def short2():
    # Citta' delle Arti nel vecchio alveo: Hemisferic (1998), Museu (2000), Oceanografic (2002), Palau (2005), Agora (2009)  (S17)
    H, C = (1883.5, -2058.3), (2070.0, -2215.0)          # Hemisferic; centro dell'intero complesso
    O, P, A = (2440.0, -2440.0), (1660.0, -1870.0), (2240.0, -2363.0)          # Oceanografic, Palau, Agora
    hook = [(0.0, 1130, 36, 126, C, 0), (CUT - 1 / 24, 1030, 36, 130, C, 0)]
    main = [(CUT, 1030, 37, 131, C, 0), (3.5, 960, 37, 142, C, 0), (6.0, 400, 34, 176, H, 6), (8.5, 285, 31, 202, H, 8), (10.5, 270, 30, 222, H, 8),
            (12.5, 520, 32, 212, (2030.0, -2160.0), 6), (15.5, 560, 36, 170, O, 0), (17.0, 560, 36, 150, O, 0), (19.0, 640, 33, 200, P, 10),
            (20.5, 640, 33, 214, P, 10), (22.5, 520, 36, 168, A, 10), (DUR, 1150, 37, 130, C, 0)]
    y = lm('Arts pools', [(LCUT, 2000.0, 2000.0), (3.5, 1996.9, 1996.9), (6.0, 1997.0, 2000.0), (DUR, 2000.0, 2000.0)])
    y += grow('Hemisferic', 1997.2, 5.5, 10.5, 1997.3, 1998.8)
    y += grow('Museu', 1997.9, 10.5, 13.5, 1998.0, 2001.3)
    y += grow('Oceanografic', 2001.4, 13.5, 17.0, 2001.5, 2003.4)
    y += grow('Palau de les Arts', 1997.4, 17.0, 20.5, 1997.5, 2006.3)
    y += grow('Agora', 2008.4, 20.5, 23.0, 2008.5, 2010.0)
    return {'_doc': "Short 2 Valencia: Citta' delle Arti", 'duration': DUR, 'lens': 35, 'road_jitter': True,
            'landphases_extra': toppe(),
            'years': [[0.0, 1996.0], [3.5, 1996.0], [6.0, 1998.2], [10.5, 1998.3], [23.0, 2010.0], [DUR, 2010.0]],
            'cam': cam(hook, main), 'lm_year': y}


for i, s in enumerate((short1(), short2()), 1):
    json.dump(s, open(f'schedule_valencia_short{i}.json', 'w'))
    print(f'schedule_valencia_short{i}.json: {int(DUR * 24)} fotogrammi, {len(s["cam"])} chiavi camera')
