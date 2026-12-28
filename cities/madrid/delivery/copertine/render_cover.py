#!/usr/bin/env python3
"""Copertina Madrid: UN fotogramma (Palazzo Reale, anno 2026). Uso (radice repo): python cities/madrid/delivery/copertine/render_cover.py OUTDIR [--preview] [viste...]"""
import json, math, os, subprocess, sys
out = sys.argv[1]; prev = '--preview' in sys.argv; only = [a for a in sys.argv[2:] if not a.startswith('-')]; os.makedirs(out, exist_ok=True)
# punto guardato (x, y), quota, distanza, elevazione, azimut bussola (da dove guarda la camera)
VIEWS = {'a': ((-904, 40), 110, 520, 24, 150), 'f': ((-904, 20), 92, 610, 24, 150)}
for n, (p, z, d, el, az) in VIEWS.items():
    if only and n not in only: continue
    e, a = math.radians(el), math.radians(az)
    pos = [p[0] + d * math.cos(e) * math.sin(a), p[1] + d * math.cos(e) * math.cos(a), z + d * math.sin(e)]
    sch = os.path.join(out, n + '.json')
    json.dump({'duration': 1.0, 'lens': 35, 'years': [[0, 2026.0], [1, 2026.0]], 'cam': [[0, pos, [p[0], p[1], z], 35], [1, pos, [p[0], p[1], z], 35]]}, open(sch, 'w'))
    res = ('640', '360') if prev else ('1920', '1080')
    with open(os.path.join(out, n + '.log'), 'w') as log:
        subprocess.run([sys.executable, 'build_render.py', '--', 'data_madrid', os.path.join(out, n), '--frames', '1', '2', '--only', '1', '--res', *res,
                        '--samples', '4' if prev else '24', '--device', 'CPU', '--schedule', sch, '--city', 'city_madrid.json'], stdout=log, stderr=log, check=True)
    print(n, 'ok', flush=True)
