"""Rotterdam Long 'camera alta rotante' (Timelapse Cities): genera lo schedule con regia.camera=orbit_high.
Uso (radice repo, dopo i dati data_rotterdam + hist.json): PYTHONPATH=. python3 cities/rotterdam/orbit/make_orbit.py [data_dir] [out_dir]
Origine (0,0) = Stadhuis. Rotterdam e' piatta: niente terrain_z. Il c_path attraversa la Maas (Zuid non va escluso)."""
import json, sys, math, os
from kit import regia_kit as RK
LAT0, LON0 = 51.9221, 4.4795
KX, KY = math.cos(math.radians(LAT0)) * 111320, 110540
def loc(la, lo): return [round((lo - LON0) * KX), round((la - LAT0) * KY)]
# nucleo dei dati (primi edifici BAG/hist a 51.9215,4.4878) -> Waterstad -> Kop van Zuid / Feijenoord -> Katendrecht / Maashaven / Charlois -> Wilhelminapier e centro attuale
# apertura (22/12): il centro segue dove nascono gli edifici (misurato su hist.json: la citta' cresce verso ovest lungo la Rotte, x 640 -> -180 m fra 1340 e 1480)
CP = [[1300, 560, -70], [1340, 541, -67], [1360, 492, -41], [1380, 429, -34], [1400, 402, -27], [1420, 342, -4], [1440, 290, 3], [1460, 254, 24], [1480, 241, 36], [1560, 241, 36], [1650, *loc(51.9190, 4.4840)], [1872, *loc(51.9120, 4.4880)],
      [1920, *loc(51.9040, 4.4850)], [1950, *loc(51.9020, 4.4800)], [1995, *loc(51.9060, 4.4830)], [2026, *loc(51.9080, 4.4850)]]
# quota (m) che cresce con la citta': = 3.4 x raggio (95 percentile) dei vivi attorno al loro centro: tutto il borgo in quadro e grande; 1400 m (default) dal 1650
AP = [[1300, 450], [1340, 460], [1360, 520], [1380, 600], [1400, 670], [1420, 760], [1440, 860], [1460, 940], [1500, 1000], [1560, 1100], [1650, 1400], [2026, 1400]]
D_TOT = int(os.environ.get('RT_DUR', 600))
OVR = {'camera': 'orbit_high', 'duration': D_TOT, 'night_t': D_TOT - 60, 'orbit': {'deg_s': 0.9, 'alt': 1400, 'el': 38, 'zoom_in': 3.0, 'zoom_out': 3.0, 'hold_min': 2.0, 'c_path': CP, 'alt_path': AP, 'alt_pull': True, 'spin': {'until_t': 64, 'deg_s': 3.2, 'ramp': 12}, 'early': {'until_t': 560, 'deg_s': 0.9, 'pan': 0.85, 'pull': 0.15}}}
st = json.load(open('cities/rotterdam/story.json'))
st['regia'].update(OVR)
for k in ('drone', 'max_duration', 'lens'): st['regia'].pop(k, None)
st['regia']['rmax'] = 30.0
dd = sys.argv[1] if len(sys.argv) > 1 else 'data_rotterdam'
od = sys.argv[2] if len(sys.argv) > 2 else 'cities/rotterdam/orbit/long'
os.makedirs(od, exist_ok=True)
RK.run(st, data_dir=dd, out_dir=od, write=True, quiet=True)
# margine di crescita +25% su lm_year (le parti hanno una durata propria di crescita)
for fn in ('schedule_rotterdam.json', 'schedule_rotterdam_night.json'):
    p = os.path.join(od, fn)
    if os.path.exists(p):
        s = json.load(open(p))
        s['lm_year'] = [[a, b, n, y0, round(y1 + 0.25 * (y1 - y0), 3)] for a, b, n, y0, y1 in s['lm_year']]
        json.dump(s, open(p, 'w'))
        os.replace(p, os.path.join(od, fn.replace('schedule_rotterdam', 'schedule_long')))
print('lm_year margine +25% applicato')
