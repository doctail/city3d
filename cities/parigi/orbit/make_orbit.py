"""Parigi Long 'camera alta rotante' (Timelapse Cities): genera lo schedule con regia.camera=orbit_high.
Uso (radice repo, dopo `python3 -m kit build parigi`/dati legacy + landmarks_kit): PYTHONPATH=. python3 cities/parigi/orbit/make_orbit.py [data_dir] [out_dir]
La storia (cities/parigi/story.json) NON viene modificata: gli override stanno qui. Origine (0,0) = Notre-Dame."""
import json, sys, math
from kit import regia_kit as RK
LAT0, LON0 = 48.85297, 2.34993
KX, KY = math.cos(math.radians(LAT0)) * 111320, 110540
def loc(la, lo): return [round((lo - LON0) * KX), round((la - LAT0) * KY)]
# centro del giro: Cite/Marais -> riva destra -> Haussmann -> ovest (Eiffel) -> citta' attuale
CP = [[1190, *loc(48.8545, 2.3490)], [1500, *loc(48.8550, 2.3480)], [1790, *loc(48.8570, 2.3420)], [1870, *loc(48.8590, 2.3350)],
      [1950, *loc(48.8590, 2.3300)], [2026, *loc(48.8590, 2.3300)]]
OVR = {'camera': 'orbit_high', 'duration': 720, 'night_t': 660, 'orbit': {'deg_s': 0.9, 'alt': 1400, 'el': 38, 'zoom_in': 3.0, 'zoom_out': 3.0, 'hold_min': 2.0, 'c_path': CP, 'terrain_z': True}}
st = json.load(open('cities/parigi/story.json'))
st['regia'].update(OVR)
for k in ('drone', 'max_duration', 'lens'): st['regia'].pop(k, None)
st['regia']['rmax'] = 30.0
R, C = st['regia'], st['montaggio']['cards']
def soste(y0, **kw):
    if 'lm_y0' in kw: kw.setdefault('dur', 11.0)   # 3 s dentro + 5 s di sosta + 3 s fuori: il monumento ha il tempo di crescere
    for s in R['soste']:
        if abs(s['y0'] - y0) < 0.01: s.update(kw)
# soste con monumento: le fasi vere (lm_y0/lm_y1); le altre soste restano sulla citta' alta
soste(1190, lm_y0=1190, lm_y1=1345, shot='close')
soste(1368, lm_y0=1370, lm_y1=1383)
soste(1578, lm_y0=1578.4, lm_y1=1607)
soste(1670, lm_y0=1671, lm_y1=1706)
soste(1784, lm_y0=1789.5, lm_y1=1791.4)
soste(1886.5, lm_y0=1887.07, lm_y1=1889.35)
soste(1966, lm_y0=1969, lm_y1=1973)
soste(2018.9, lm_y0=2019.3, lm_y1=2024.9)
soste(1852, target='area:[48.8600,2.3400,700]')   # Haussmann: citta' alta, niente zoom su un solo edificio
def card(title, **kw):
    if 'lm_y0' in kw: kw.setdefault('hold_s', 11.0)
    for c in C:
        if c['title'] == title: c.update(kw); return
    raise SystemExit('scheda mancante: ' + title)
card('Sainte-Chapelle', target='Sainte-Chapelle', shot='close', lm_y0=1241, lm_y1=1248)
card('The Louvre fortress', target='Louvre', lm_y0=1190, lm_y1=1202)
card('A new Hôtel de Ville', target='Hôtel de Ville', lm_y0=1533, lm_y1=1551)
card('Sainte-Geneviève', target='Panthéon', shot='close', lm_y0=1758, lm_y1=1790)
card('Arc de Triomphe', target='Arc de Triomphe', lm_y0=1806, lm_y1=1836)
card('Palais Garnier', target='Palais Garnier', lm_y0=1861, lm_y1=1875)
card('Pont Alexandre III', target='Pont Alexandre III', lm_y0=1896.8, lm_y1=1900)
card('Sacré-Cœur completed', target='Sacré-Cœur', lm_y0=1875, lm_y1=1914)
card('Centre Pompidou', target='Centre Pompidou', lm_y0=1971, lm_y1=1977)
RK.run(st, data_dir=sys.argv[1] if len(sys.argv) > 1 else 'data_parigi', out_dir=sys.argv[2] if len(sys.argv) > 2 else 'cities/parigi/orbit/out', write=True, quiet=True)

# margine di crescita: le parti hanno una durata propria di crescita, a fine finestra l'ultima fascia era ancora a meta' (visto nei test 16/12)
import json as _j, os as _o
_od = sys.argv[2] if len(sys.argv) > 2 else 'cities/parigi/orbit/out'
for _fn in ('schedule_parigi.json', 'schedule_parigi_night.json'):
    _p = _o.path.join(_od, _fn)
    if _o.path.exists(_p):
        _s = _j.load(open(_p))
        _s['lm_year'] = [[a, b, n, y0, round(y1 + 0.25 * (y1 - y0), 3)] for a, b, n, y0, y1 in _s['lm_year']]
        _j.dump(_s, open(_p, 'w'))
print('lm_year margine +25% applicato')
