"""2 Short verticali (1080x1920, 24 fps, 24 s) dalla citta' di San Francisco + camere delle copertine.
Uso (radice repo): PYTHONPATH=. python cities/sanfrancisco/shorts/make_shorts.py
Scrive schedule_sanfrancisco_short{1,2}.json e schedule_sanfrancisco_cover{,_v}.json (radice; non serve DATA)."""
import json
from kit.regia_kit import continuous_cam

DUR = 24.0


def cam(*parts, dur=DUR):
    """parts: tratti separati da uno stacco; ogni tratto = [(t, (x, y, z), distanza, elevazione, azimut bussola), ...]."""
    out = []
    for i, keys in enumerate(parts):
        c = continuous_cam([(t, p, d, el, az, 35) for t, p, d, el, az in keys], dur, dt=1 / 24)
        out += c if i == len(parts) - 1 else c[:-1]
    return out


def sch(doc, years, c, dur=DUR):
    return {'_doc': doc, 'duration': dur, 'lens': 35, 'road_jitter': True, 'years': years, 'cam': c}


FIRE = (500.0, 850.0, 20.0)      # centro dell'area bruciata (la camera guarda da sud verso nord: l'area sta in verticale)


def short1():
    # 1906: apertura sul fuoco al culmine, poi la citta' intera, tre giorni di fronte che avanza, rovine, ricostruzione
    c = cam([(0.0, (1100.0, 1500.0, 40.0), 4200, 40, 168), (1.5 - 1 / 24, (1100.0, 1500.0, 40.0), 3900, 40, 170)],
            [(1.5, FIRE, 7200, 47, 172), (3.5, FIRE, 6800, 46, 175), (15.0, FIRE, 6300, 45, 196), (18.5, FIRE, 6100, 44, 200), (DUR, FIRE, 6600, 45, 214)])
    years = [[0.0, 1906.2990], [1.5 - 0.02, 1906.2993], [1.5, 1905.5], [3.5, 1906.2940], [3.6, 1906.2952], [15.0, 1906.3048],
             [15.2, 1906.33], [18.5, 1906.60], [19.0, 1908.0], [22.5, 1915.6], [DUR, 1915.9]]
    return sch('Short 1 San Francisco: incendio del 1906 e ricostruzione', years, c)


FIDI = (1750.0, 1750.0, 90.0)     # Financial District / SoMa


def short2():
    # il centro dal 1925 a oggi: Transamerica, i grattacieli di vetro, Salesforce Tower
    c = cam([(0.0, FIDI, 3200, 24, 128), (1.5 - 1 / 24, FIDI, 3050, 24, 130)],
            [(1.5, FIDI, 3700, 30, 112), (8.0, FIDI, 3100, 26, 122), (16.0, FIDI, 2900, 23, 140), (DUR, FIDI, 3400, 26, 160)])
    years = [[0.0, 2026.0], [1.5 - 0.02, 2026.0], [1.5, 1925.0], [6.0, 1960.0], [10.0, 1972.9], [13.0, 1985.0], [19.0, 2018.2], [21.0, 2026.0], [DUR, 2026.0]]
    return sch('Short 2 San Francisco: il centro diventa verticale', years, c)


def cover(vert):
    # copertina: un solo fotogramma, Golden Gate grande, la citta' dietro, anno 2026
    if vert: keys = [(0.0, (-4700.0, 4150.0, 120.0), 3400, 17, 291), (1.0, (-4700.0, 4150.0, 120.0), 3400, 17, 291)]
    else: keys = [(0.0, (-4700.0, 4350.0, 90.0), 3100, 10, 312), (1.0, (-4700.0, 4350.0, 90.0), 3100, 10, 312)]
    return sch('Copertina San Francisco' + (' verticale' if vert else ''), [[0.0, 2026.0], [1.0, 2026.0]], cam(keys, dur=1.0), dur=1.0)


if __name__ == '__main__':
    # solo per gli Short: acqua piu' opaca (nelle viste verticali il sole faceva un'ellisse bianca sulla baia)
    C = json.load(open('city_sanfrancisco.json'))

    def matte(d):
        if isinstance(d, dict):
            if 'water_spec' in d: d['water_spec'], d['water_rough'] = 0.04, 0.3
            for v in d.values(): matte(v)
    matte(C); json.dump(C, open('city_sanfrancisco_short.json', 'w'), separators=(',', ':'))
    for name, s in (('short1', short1()), ('short2', short2()), ('cover', cover(False)), ('cover_v', cover(True))):
        json.dump(s, open(f'schedule_sanfrancisco_{name}.json', 'w'), separators=(',', ':'))
        print(f'schedule_sanfrancisco_{name}.json: {int(s["duration"] * 24)} fotogrammi')
