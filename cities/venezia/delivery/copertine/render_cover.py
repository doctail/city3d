#!/usr/bin/env python3
"""Copertina Venezia: UN fotogramma (San Marco dal bacino). Uso (radice repo): python cities/venezia/delivery/copertine/render_cover.py OUTDIR [--preview]"""
import json, math, os, subprocess, sys
out = sys.argv[1]; prev = '--preview' in sys.argv; os.makedirs(out, exist_ok=True)
# punto guardato (x, y), quota, distanza, elevazione, azimut bussola (da dove guarda la camera)
VIEWS = {'b3': ((560.0, -395.0), 25, 440, 20, 165)}
for n, (p, z, d, el, az) in VIEWS.items():
    e, a = math.radians(el), math.radians(az)
    pos = [p[0] + d * math.cos(e) * math.sin(a), p[1] + d * math.cos(e) * math.cos(a), z + d * math.sin(e)]
    sch = os.path.join(out, n + '.json')
    json.dump({'duration': 1.0, 'lens': 40, 'years': [[0, 2026.0], [1, 2026.0]], 'cam': [[0, pos, [p[0], p[1], z], 40], [1, pos, [p[0], p[1], z], 40]]}, open(sch, 'w'))
    res = ('640', '360') if prev else ('1920', '1080')
    with open(os.path.join(out, n + '.log'), 'w') as log:
        subprocess.run([sys.executable, 'build_render.py', '--', 'data_venezia', os.path.join(out, n), '--frames', '1', '2', '--only', '1', '--res', *res,
                        '--samples', '4' if prev else '32', '--device', 'CPU', '--schedule', sch, '--city', 'city_venezia.json'], stdout=log, stderr=log, check=True)
    print(n, 'ok', flush=True)
