#!/usr/bin/env python3
"""Fotogrammi delle copertine di Valencia: una scena per inquadratura (anno e camera fissi), 32 campioni.
Uso (radice repo): python cities/valencia/delivery/copertine/render_copertine.py DATA OUTDIR [nome ...] [--preview]"""
import json, math, os, subprocess, sys
from shapely.geometry import Polygon
data, out = sys.argv[1], sys.argv[2]; PREV = '--preview' in sys.argv; names = [a for a in sys.argv[3:] if a != '--preview']
sys.path.insert(0, '.')
from kit.drone_kit import load_dem
DEM = load_dem(data)
HALF, VERT = (1400, 1440), (1080, 1920)
# nome: (anno, punto guardato, quota, distanza, elevazione, azimut bussola, formato)
VIEWS = {
    'long_1238': (1238.9, (20.0, 170.0), 0, 1200, 44, 180, HALF),
    'long_now': (2010.0, (2090.0, -2240.0), 0, 900, 36, 130, HALF),
    'river_1950': (1950.0, (130.0, 470.0), 0, 850, 40, 126, HALF),
    'river_now': (2026.0, (130.0, 470.0), 0, 850, 40, 126, HALF),
    'long_one': (2010.0, (2085.0, -2225.0), 0, 760, 30, 122, (1920, 1080)),
    'short1': (1741.0, (36.0, 6.0), 24, 195, 34, 214, VERT),
    'short2': (2010.0, (2070.0, -2215.0), 0, 1030, 36, 128, VERT),
}
toppe = []
for e in json.load(open(data + '/landphases.json')):   # come negli Short: niente finti laghetti dove nascera' la Citta' delle Arti
    x = sum(p[0] for p in e['r']) / len(e['r']); y = sum(p[1] for p in e['r']) / len(e['r'])
    if 1400 < x < 3100 and -3000 < y < -1500 and e['from'] >= 1997: toppe.append({'r': e['r'], 'from': 0, 'to': e['from'], 'c': 'park'})
os.makedirs(out, exist_ok=True)
for n in names or VIEWS:
    year, p, z, d, el, az, (w, h) = VIEWS[n]
    g = float(DEM(*p)) + z; e, a = math.radians(el), math.radians(az)
    pos = [p[0] + d * math.cos(e) * math.sin(a), p[1] + d * math.cos(e) * math.cos(a), g + d * math.sin(e)]
    sched = os.path.join(out, n + '.json')
    json.dump({'duration': 1.0, 'lens': 35, 'road_jitter': True, 'landphases_extra': toppe, 'years': [[0, year], [1, year]],
               'cam': [[0, pos, [p[0], p[1], g], 35], [1, pos, [p[0], p[1], g], 35]]}, open(sched, 'w'))
    if PREV: w, h = w // 3, h // 3
    log = open(os.path.join(out, n + '.log'), 'w')
    subprocess.run([sys.executable, 'build_render.py', '--', data, os.path.join(out, n), '--frames', '1', '2', '--only', '1', '--res', str(w), str(h),
                    '--samples', '4' if PREV else '32', '--device', os.environ.get('DEV', 'CPU'), '--schedule', sched, '--city', 'city_valencia.json'],
                   stdout=log, stderr=log, check=True)
    print(n, 'ok', flush=True)
