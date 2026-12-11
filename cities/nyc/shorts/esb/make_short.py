"""Short 1 NYC: Empire State Building, 9:16, 44 s, 24 fps = 1056 fotogrammi (prova 11/12/2026).
Citta' ferma al 1930; il monumento cresce con le sue fasi (lm_year 1930.2 -> 1931.4). Camera: zoom esponenziale d'apertura, giro lento, spinta finale sulla corona.
Uso (radice repo): PYTHONPATH=. python3 cities/nyc/shorts/esb/make_short.py  ->  cities/nyc/shorts/esb/schedule_esb_short.json"""
import json, math
from kit.regia_kit import continuous_cam
from kit.geo import Proj
st = json.load(open('cities/nyc/story.json')); P = Proj.of(st)
lm = next(l for l in st['landmarks'] if l['name'] == 'Empire State Building')
X, Y = P.L(lm['at'][0], lm['at'][1]); X, Y = -59.0, -1061.2   # centro reale della sagoma (profilo OTI), vedi esb_profile.json
DUR = 44.0
wps = []
for k in range(0, 9):   # apertura: zoom esponenziale d 2100 -> 1100 in 8 s
    u = k / 8; ue = u * u * (3 - 2 * u)
    wps.append((8.0 * u, (X, Y, 150 + 50 * ue), 2100 * (1100 / 2100) ** u, 26 + (13 - 26) * ue, 200 + 4.0 * 8.0 * u, 35))
for t in range(10, 37, 3):   # giro lento 4 gradi/s, d e inclinazione in calo piano
    u = (t - 8) / 28
    wps.append((float(t), (X, Y, 200), 1100 - 100 * u, 13 - 3 * u, 200 + 4.0 * t, 35))
for k in range(1, 9):   # spinta finale sulla corona
    u = k / 8; ue = u * u * (3 - 2 * u); t = 36 + 8.0 * u
    wps.append((t, (X, Y, 200 + 140 * ue), 1000 * (640 / 1000) ** u, 10 - 2 * ue, 200 + 4.0 * t, 35))
cam = continuous_cam(wps, DUR)
sched = {'_doc': 'Short ESB', 'duration': DUR, 'lens': 35, 'years': [[0.0, 1930.0], [DUR, 1930.0]], 'cam': cam,
         'lm_year': [[2.0, 42.0, 'Empire State Building', 1930.2, 1931.4]]}
json.dump(sched, open('cities/nyc/shorts/esb/schedule_esb_short.json', 'w'))
print(len(cam), 'chiavi camera; fotogrammi', int(DUR * 24))
