# genera montparnasse.glb: pianta reale (dalle parti parametriche), piani da 3,6 m = fascia di vetro scuro + fascia opaca bronzo, base e antenna
import bpy, bmesh, json, math, sys
L = json.load(open('data_parigi/landmarks.json'))
poly = [p for p in L['parts'] if p.get('name') == 'Tour Montparnasse' and p['t'] == 'prism' and p['z0'] == 10.0][0]['r']
cx = (min(x for x, y in poly) + max(x for x, y in poly)) / 2; cy = (min(y for x, y in poly) + max(y for x, y in poly)) / 2
pts = [(x - cx, y - cy) for x, y in poly]
bpy.ops.wm.read_factory_settings(use_empty=True)
def M(n, c, r, m=0.0):
    k = bpy.data.materials.new(n); k.use_nodes = True; b = k.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = m; return k
mats = [M('glass', (0.012, 0.016, 0.022, 1), 0.12, 0.3), M('spandrel', (0.20, 0.16, 0.12, 1), 0.6), M('top', (0.10, 0.10, 0.11, 1), 0.8)]
bm = bmesh.new()
def prism(z0, z1, m, scale=1.0, top=False):
    ring0 = [bm.verts.new((x * scale, y * scale, z0)) for x, y in pts]; ring1 = [bm.verts.new((x * scale, y * scale, z1)) for x, y in pts]
    n = len(pts)
    for i in range(n):
        f = bm.faces.new([ring0[i], ring0[(i + 1) % n], ring1[(i + 1) % n], ring1[i]]); f.material_index = m
    if top:
        f = bm.faces.new(list(reversed(ring1))); f.material_index = 2
H = 210.0; fl = 3.6; z = 10.0
prism(0.0, 10.0, 1, 1.0)   # basamento
while z < H - 0.01:
    prism(z, min(z + 1.1, H), 1); prism(z + 1.1, min(z + fl, H), 0); z += fl
prism(H - 0.0, H, 0, 1.0, top=True)
# antenna
for i in range(8):
    a0 = 2 * math.pi * i / 8; a1 = 2 * math.pi * (i + 1) / 8; r = 0.9
    v = [bm.verts.new((r * math.cos(a0), r * math.sin(a0), H)), bm.verts.new((r * math.cos(a1), r * math.sin(a1), H)), bm.verts.new((r * math.cos(a1), r * math.sin(a1), 217.0)), bm.verts.new((r * math.cos(a0), r * math.sin(a0), 217.0))]
    bm.faces.new(v).material_index = 2
me = bpy.data.meshes.new('montp'); bm.to_mesh(me); [me.materials.append(m) for m in mats]
o = bpy.data.objects.new('montp', me); bpy.context.scene.collection.objects.link(o)
bpy.ops.export_scene.gltf(filepath='cities/parigi/models/montparnasse.glb', export_format='GLB')
print('centro', round(cx, 1), round(cy, 1), 'facce', len(me.polygons))
