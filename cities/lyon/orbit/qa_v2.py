"""Schedule di PROVA (non regia) per i fotogrammi di controllo dei monumenti v2: un fotogramma per inquadratura,
anno cittadino = anno del monumento in quella fase. Uso: PYTHONPATH=. python3 cities/lyon/orbit/qa_v2.py
-> cities/lyon/orbit/qa/schedule_qa_<gruppo>.json + comandi di render (CPU, --crop)."""
import json, math
from kit.drone_kit import load_dem
DEM = load_dem('data_lyon')
# nome landmark: (X, Y, H, y0, y1, [(etichetta, tipo, fase 0..1, azimut, dist, elev)])
MON = {
 'fourviere': ('Basilica of Fourvière', -1005.7, -587.0, 50, 1872, 1884, 1878.0),
 'saintjean': ('Saint-Jean Cathedral', -622.0, -760.0, 49, 1180, 1476, 1328.0),
 'tourmetal': ('Fourvière Metal Tower', -1021.4, -408.5, 86, 1892, 1894.3, 1893.0),
 'stnizier':  ('Saint-Nizier Church', -140.0, -320.0, 60, 1303, 1857, 1850.0),
}
VIEWS = {   # chiave: [(sigla, fase, azimut(gradi da nord, orario), distanza, elevazione, frazione di H del bersaglio)]
 'fourviere': [('alto', 1.0, 200, 1100, 38, 0.3), ('c1', 1.0, 215, 175, 20, 0.45), ('c2', 1.0, 40, 175, 18, 0.45), ('mid', 0.5, 215, 175, 20, 0.45), ('ini', 0.12, 215, 175, 20, 0.45)],
 'saintjean': [('alto', 1.0, 200, 1100, 38, 0.3), ('c1', 1.0, 160, 190, 22, 0.45), ('c2', 1.0, 285, 190, 20, 0.45), ('mid', 0.5, 160, 190, 22, 0.45), ('ini', 0.1, 160, 190, 22, 0.45)],
 'tourmetal': [('alto', 1.0, 200, 1100, 38, 0.3), ('c1', 1.0, 200, 200, 14, 0.5), ('c2', 1.0, 100, 150, 10, 0.5), ('mid', 0.5, 200, 200, 14, 0.5), ('ini', 0.15, 200, 200, 14, 0.5)],
 'stnizier':  [('alto', 1.0, 200, 1100, 38, 0.3), ('c1', 1.0, 250, 190, 22, 0.45), ('c2', 1.0, 150, 190, 20, 0.45), ('mid', 0.5, 250, 190, 22, 0.45), ('ini', 0.1, 250, 190, 22, 0.45)],
}
GROUPS = {'west': ['fourviere', 'saintjean', 'tourmetal'], 'nizier': ['stnizier']}
CROP = {'west': (-1900, -1400, 0, 300), 'nizier': (-1000, -1000, 700, 700)}


def okel(T, d, el, az, clr=35.0):
    for e in range(int(el), 80, 2):
        ca = math.radians(e); px = T[0] + d * math.cos(ca) * math.sin(math.radians(az)); py = T[1] + d * math.cos(ca) * math.cos(math.radians(az))
        if T[2] + d * math.sin(ca) >= float(DEM(px, py)) + clr: return float(e)
    return 79.0


def make(group):
    cams, years, lmy, names = [], [], [], []
    f = 0
    for key in GROUPS[group]:
        nm, X, Y, H, y0, y1, ycity = MON[key]; g0 = float(DEM(X, Y))
        for sig, ph, az, d, el, tf in VIEWS[key]:
            t = f * 2.0 + 1.0; f += 1
            ly = y0 + (y1 - y0) * ph if key != 'stnizier' else (1303 + 177 * ph if ph < 1 else 1857)
            T = (X, Y, g0 + tf * H); e = okel(T, d, el, az); ca = math.radians(e)
            P = (T[0] + d * math.cos(ca) * math.sin(math.radians(az)), T[1] + d * math.cos(ca) * math.cos(math.radians(az)), T[2] + d * math.sin(ca))
            cams.append([round(t, 4), [round(v, 1) for v in P], [round(v, 1) for v in T], 35.0]); years += [[t - 0.5, round(ly, 2)], [t + 0.5, round(ly, 2)]]
            lmy.append([t - 0.5, t + 0.5, nm, round(ly, 3), round(ly, 3)]); names.append(f'{key}_{sig}')
    dur = f * 2.0 + 1.0
    s = {'_doc': f'QA monumenti v2: gruppo {group}', 'duration': dur, 'lens': 35, 'years': years, 'cam': cams, 'lm_year': lmy, 'names': names}
    json.dump(s, open(f'cities/lyon/orbit/qa/schedule_qa_{group}.json', 'w'))
    c = CROP[group]
    print(f'{group}: {f} fotogrammi: python3 build_render.py -- data_lyon out/qa_{group} --frames 25 {48 * (f - 1) + 25} --step 48 --res 960 540 --samples 6 --device CPU --schedule cities/lyon/orbit/qa/schedule_qa_{group}.json --city city_lyon.json --crop {c[0]} {c[1]} {c[2]} {c[3]}')
    print(names)


if __name__ == '__main__':
    for g in GROUPS: make(g)
