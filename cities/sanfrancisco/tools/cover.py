"""Copertina 16:9 dal modello dettagliato del Golden Gate (tools/monument_short/short_sf.py), in locale, senza pod.
Uso: python cities/sanfrancisco/tools/cover.py <cartella> <larghezza> <altezza> "az,dist,z,tz,tx,ty" ..."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
out, W, H, views = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
path = os.path.join(ROOT, 'tools', 'monument_short', 'short_sf.py')
src = open(path).read().split('\nwork = os.path.join(ROOT')[0]
sys.argv = [path, 'golden', '--samples', '16' if W < 1000 else '48']
g = {'__file__': path, '__name__': 'cover'}; exec(compile(src, path, 'exec'), g)
import math
from mathutils import Vector
os.makedirs(out, exist_ok=True)
sc = g['sc']; sc.render.resolution_x, sc.render.resolution_y = W, H
o = int(g['NO'] * .86)                      # ponte finito (1937), luce ancora chiara
g['apply'](o)
for i, v in enumerate(views):
    az, d, z, tz, tx, ty = map(float, v.split(',')); a = math.radians(az)
    pos = Vector((tx + d * math.cos(a), ty + d * math.sin(a), z + g['G0']))
    g['co'].location = pos; g['co'].rotation_euler = (Vector((tx, ty, tz + g['G0'])) - pos).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{out}/v{i}.png'; g['bpy'].ops.render.render(write_still=True)
