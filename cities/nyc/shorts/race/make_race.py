"""Short 2 NYC: la corsa ai grattacieli 1900-1931 (Flatiron, Woolworth, Chrysler, Empire State), 9:16, 34 s = 816 fotogrammi (14/12/2026).
Anni GLOBALI che corrono (i monumenti seguono le loro fasi di story.json); camera: giro lento attorno a ogni torre, voli alti tra l'una e l'altra.
Uso (radice repo): PYTHONPATH=. python3 cities/nyc/shorts/race/make_race.py -> cities/nyc/shorts/race/schedule_race.json"""
import json, math
from kit.regia_kit import continuous_cam
DUR = 34.0; DEG = 3.9; AZ0 = 205.0
FL = (-396.3, -1868.1); WO = (-1947.8, -5062.7); CH = (817.9, -696.4); ES = (-59.0, -1061.2); MID = ((CH[0] + ES[0]) / 2, (CH[1] + ES[1]) / 2)
az = lambda t: AZ0 + DEG * t
wps = []
def W(t, xy, z, d, el): wps.append((float(t), (xy[0], xy[1], z), float(d), float(el), az(t), 35))
# 0-8.5 Flatiron (alto e largo: la torre e' solo 95 m)
W(0.0, FL, 70, 1500, 30); W(2.5, FL, 60, 1000, 25); W(5.5, FL, 60, 720, 20); W(8.5, FL, 60, 700, 19)
# volo alto Flatiron -> Woolworth (8.5-12.5)
W(10.5, ((FL[0] + WO[0]) / 2, (FL[1] + WO[1]) / 2), 90, 3200, 34)
# 12.5-19 Woolworth
W(12.5, WO, 130, 1500, 24); W(15.5, WO, 140, 1250, 20); W(19.0, WO, 150, 1250, 19)
# volo alto Woolworth -> Midtown (19-23)
W(21.0, ((WO[0] + MID[0]) / 2, (WO[1] + MID[1]) / 2), 120, 3600, 34)
# 23-34 Chrysler + Empire State
W(23.0, MID, 170, 2500, 24); W(28.0, MID, 220, 2300, 16); W(34.0, MID, 300, 2350, 12)
cam = continuous_cam(wps, DUR)
Y = [[0.0, 1900.0], [2.5, 1901.5], [8.5, 1902.9], [12.5, 1910.3], [19.0, 1913.0], [23.0, 1929.0], [28.0, 1930.2], [34.0, 1931.4]]
sched = {'_doc': 'Short 2 NYC: corsa ai grattacieli', 'duration': DUR, 'lens': 35, 'years': Y, 'cam': cam}
json.dump(sched, open('cities/nyc/shorts/race/schedule_race.json', 'w'))
print(len(cam), 'chiavi; fotogrammi', int(DUR * 24))
