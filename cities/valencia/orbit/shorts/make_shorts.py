"""Short Valencia (9:16, 24 fps, 34 s): un monumento, un video. Citta' ferma a un anno; il monumento cresce con lm_year a segmenti
CONTIGUI (tra un segmento e l'altro non c'e' mai un buco: altrimenti build_render userebbe l'anno della citta' e il monumento apparirebbe finito).
Uso (radice repo): PYTHONPATH=. python3 cities/valencia/orbit/shorts/make_shorts.py <data_dir>  -> schedule_valencia_short1.json, _short2.json (radice)"""
import json, math, sys
from kit.regia_kit import continuous_cam
from kit.drone_kit import load_dem

DEM = load_dem(sys.argv[1] if len(sys.argv) > 1 else 'data_valencia')
DUR = 34.0


def cam(target, keys):
    """keys: (t, distanza, elevazione, azimut bussola, quota del punto guardato sopra il suolo[, punto guardato]); giro continuo."""
    out = []
    for k in keys:
        t, d, el, az, z = k[:5]; p = k[5] if len(k) > 5 else target
        out.append((t, (p[0], p[1], float(DEM(*p)) + z), d, el, az, 35))
    return continuous_cam(out, DUR)


def lm(name, steps):
    """steps: [(t_fine, anno_inizio, anno_fine)] contigui da 0 a DUR."""
    out, t0 = [], 0.0
    for t1, a, b in steps:
        out.append([t0, t1, name, a, b]); t0 = t1
    return out


def short1():
    # Cattedrale (1262-1300), Micalet (1381-1429), Puerta de los Hierros (1703-41); citta' ferma al 1741
    N, F = (46.0, 11.0), (34.0, 4.0)          # centro della Cattedrale (ingombro del modello); poi Micalet e facciata
    C = cam(N, [(0, 620, 40, 120, 14), (4, 390, 40, 138, 18), (8, 300, 39, 154, 22), (12, 275, 38, 170, 24), (20, 260, 38, 200, 24, F),
                (23, 215, 40, 208, 20, F), (29, 195, 40, 222, 20, F), (34, 175, 34, 232, 28, F)])
    y = lm('Cathedral', [(1.5, 1261.0, 1261.0), (11.0, 1261.9, 1300.0), (23.0, 1300.0, 1300.0), (29.0, 1702.9, 1743.0), (DUR, 1743.0, 1743.0)])
    y += lm('Micalet', [(12.0, 1380.0, 1380.0), (20.5, 1380.9, 1431.0), (DUR, 1431.0, 1431.0)])
    return {'_doc': 'Short 1 Valencia: Cattedrale', 'duration': DUR, 'lens': 35, 'years': [[0.0, 1741.0], [DUR, 1741.0]], 'cam': C, 'lm_year': y}


def short2():
    # Hemisferic (1997-98) nel vecchio alveo, citta' ferma al 1998
    C = cam((1883.5, -2058.3), [(0, 1250, 38, 167, 0), (3, 800, 37, 174, 4), (7, 390, 34, 184, 6), (15, 290, 31, 204, 8), (24, 260, 31, 218, 8),
                                (29, 250, 29, 228, 10), (34, 235, 27, 238, 12)])
    y = lm('Arts pools', [(2.5, 1996.9, 1996.9), (8.0, 1997.0, 2000.0), (DUR, 2000.0, 2000.0)])
    y += lm('Hemisferic', [(6.0, 1997.2, 1997.2), (23.0, 1997.3, 1999.0), (DUR, 1999.0, 1999.0)])
    y += lm('Museu', [(DUR, 1997.9, 1997.9)])              # museo (1998-2000) e Palau (1997.5-2005.8) ancora fuori quadro: cresce solo l'Hemisferic
    y += lm('Palau de les Arts', [(DUR, 1997.4, 1997.4)])
    return {'_doc': 'Short 2 Valencia: Hemisferic', 'duration': DUR, 'lens': 35, 'years': [[0.0, 1998.3], [DUR, 1998.3]], 'cam': C, 'lm_year': y}


for i, s in enumerate((short1(), short2()), 1):
    json.dump(s, open(f'schedule_valencia_short{i}.json', 'w'))
    print(f'schedule_valencia_short{i}.json: {int(DUR * 24)} fotogrammi, {len(s["cam"])} chiavi camera')
