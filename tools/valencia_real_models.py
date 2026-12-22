"""Modelli Sketchfab (CC BY, vedi cities/valencia/orbit/SKETCHFAB.md) -> mesh leggere in coordinate di Valencia, lette da
build_render.py (cities/valencia/models/real/real_models.json). Serve bpy + shapely (es. uv --with bpy --with shapely).
Uso (radice repo): python tools/valencia_real_models.py CARTELLA_GLB DATA_DIR [nome ...]
  CARTELLA_GLB = uscita di cities/valencia/orbit/sketchfab_dl.py; DATA_DIR = data_valencia_src scompattata.
Ritaglio (poligoni nella vista dall'alto 800 px del modello), suolo tolto, colore per faccia, decimazione, posa sull'impronta
del catasto (IoU). Uscita .npz: v (m, z=0 al suolo), f (triangoli), c (rgb sRGB per faccia)."""
import json, math, os, sys
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw
from shapely.geometry import Polygon, Point

GLB, DATA = sys.argv[1], sys.argv[2]
ONLY = sys.argv[3:]
OUT = 'cities/valencia/models/real/'
B = json.load(open(DATA + '/buildings.json'))
# poly = contorno da tenere (px della vista dall'alto), ground = punti del suolo (px), cut = m sopra il suolo da togliere
M = {
 'palau': dict(glb='palau_arts_wipek', faces=40000, cut=1.2,
    poly=[(168,628),(185,540),(228,448),(262,384),(330,336),(420,316),(520,316),(585,296),(655,238),(662,262),(628,305),(578,425),(535,505),(482,565),(400,605),(300,625),(210,640)],
    ground=[(90,470),(130,440),(120,500),(440,610),(560,520),(700,330)],
    scale=16.0, rot=-81.0, seed=((410,460), (1710,-1908)), at=(1710,-1910), replace=['Palau de les Arts'], y=2005.8),
 'agora': dict(glb='agora_assut_wipek', faces=26000, cut=1.0,
    poly=[(432,218),(470,230),(524,280),(566,340),(584,420),(582,472),(556,505),(525,516),(478,494),(418,454),(381,412),(370,360),(381,296),(403,248)],
    ground=[(360,210),(420,200),(520,540),(480,600),(600,520),(620,590),(380,500)],
    scale=22.5, rot=-57.5, seed=((478,368), (2240,-2363)), at=(2240,-2363), replace=['Agora'], y=2009.5),
}


def load(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, name + '.glb'))
    bpy.context.view_layer.update()
    V, F, C, n = [], [], [], 0
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH']:
        me = o.data; me.calc_loop_triangles()
        co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        Mw = np.array(o.matrix_world); co = co @ Mw[:3, :3].T + Mw[:3, 3]
        tri = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', tri); tri = tri.reshape(-1, 3)
        lp = np.empty(len(tri) * 3, np.int32); me.loop_triangles.foreach_get('loops', lp); lp = lp.reshape(-1, 3)
        col = np.full((len(tri), 3), 200.0, np.float32)
        img = next((nd.image for m in me.materials if m and m.use_nodes for nd in m.node_tree.nodes if nd.type == 'TEX_IMAGE' and nd.image), None)
        if img and me.uv_layers:
            w, h = img.size; px = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(h, w, 4)
            uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)[lp]
            acc = 0
            for wt in ((.6, .2, .2), (.2, .6, .2), (.2, .2, .6), (1/3, 1/3, 1/3)):
                p = (uv * np.array(wt)[None, :, None]).sum(1) % 1.0
                acc = acc + px[np.minimum((p[:, 1] * h).astype(int), h - 1), np.minimum((p[:, 0] * w).astype(int), w - 1), :3]
            col = acc / 4 * 255
        V.append(co); F.append(tri + n); C.append(col); n += len(co)
    return np.vstack(V), np.vstack(F), np.vstack(C)


def inpoly(pts, poly):
    x, y = pts[:, 0], pts[:, 1]; inside = np.zeros(len(pts), bool); p = np.array(poly, float)
    for (x0, y0), (x1, y1) in zip(p, np.roll(p, -1, 0)):
        hit = ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0 + 1e-12) + x0)
        inside ^= hit
    return inside


def decimate(V, F, C, target, merge):
    """unisce i doppioni, decima (colore per vertice interpolato), torna triangoli con colore per faccia."""
    used = np.unique(F); idx = np.zeros(len(V), np.int64); idx[used] = np.arange(len(used))
    V, F2 = V[used], idx[F]
    vc = np.zeros((len(V), 3)); cnt = np.zeros(len(V))
    for k in range(3): np.add.at(vc, F2[:, k], C); np.add.at(cnt, F2[:, k], 1)
    vc /= cnt[:, None]
    me = bpy.data.meshes.new('d'); me.from_pydata(V.tolist(), [], F2.tolist()); me.update()
    a = me.attributes.new('k', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', (vc / 255).astype(np.float32).ravel())
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=merge); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('d', me); bpy.context.scene.collection.objects.link(o)
    mod = o.modifiers.new('dec', 'DECIMATE'); mod.ratio = min(1.0, target / max(1, len(me.polygons)))
    me2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()), preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get())
    me2.calc_loop_triangles()
    v = np.empty(len(me2.vertices) * 3, np.float32); me2.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
    f = np.empty(len(me2.loop_triangles) * 3, np.int32); me2.loop_triangles.foreach_get('vertices', f); f = f.reshape(-1, 3)
    k = np.empty(len(me2.vertices) * 3, np.float32); me2.attributes['k'].data.foreach_get('vector', k); k = k.reshape(-1, 3)
    return v, f, k[f].mean(1) * 255


def fit(pts, s0, r0, t0, target):
    """(scala, rotazione gradi, tx, ty) che massimizza IoU tra l'impronta del modello (punti xy) e il poligono del catasto."""
    x0, y0, x1, y1 = target.bounds; x0 -= 60; y0 -= 60; W, H = int(x1 - x0 + 60), int(y1 - y0 + 60)
    im = Image.new('1', (W, H)); ImageDraw.Draw(im).polygon([(x - x0, y - y0) for x, y in target.exterior.coords], fill=1); T = np.array(im)
    def iou(p):
        s, r, tx, ty = p; a = math.radians(r)
        q = pts @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]) * s + (tx - x0, ty - y0)
        m = Image.new('1', (W, H)); d = q.astype(int); ok = (d[:, 0] >= 0) & (d[:, 1] >= 0) & (d[:, 0] < W) & (d[:, 1] < H)
        g = np.zeros((H, W), bool); g[d[ok, 1], d[ok, 0]] = True
        return (g & T).sum() / max(1, (g | T).sum())
    p = [s0, r0, *t0]; best = iou(p)
    for step in ((1.0, 4, 8), (0.5, 2, 4), (0.25, 1, 2), (0.1, 0.5, 1)):
        moved = True
        while moved:
            moved = False
            for i, d in ((0, step[0]), (1, step[1]), (2, step[2]), (3, step[2])):
                for sg in (-1, 1):
                    q = list(p); q[i] += sg * d
                    if abs(q[0] / s0 - 1) > 0.12 or abs(q[1] - r0) > 10 or math.dist(q[2:], t0) > 25: continue
                    v = iou(q)
                    if v > best + 1e-4: p, best, moved = q, v, True
    return p, best


def footprint_pts(v, f, hmin, n=400000):
    """punti campione (xy) delle facce sopra hmin."""
    tri = v[f]; tri = tri[tri[:, :, 2].mean(1) > hmin]
    ar = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    rng = np.random.default_rng(1); i = rng.choice(len(tri), n, p=ar / ar.sum()); a, b = rng.random(n), rng.random(n)
    m = a + b > 1; a[m], b[m] = 1 - a[m], 1 - b[m]
    return (tri[i, 0] + a[:, None] * (tri[i, 1] - tri[i, 0]) + b[:, None] * (tri[i, 2] - tri[i, 0]))[:, :2]


def build(name, d):
    V, F, C = load(d['glb'])
    mn, mx = V.min(0), V.max(0); c = (mn + mx) / 2; e = max(mx[0] - mn[0], mx[1] - mn[1]) * 1.05
    W = lambda p: (c[0] + (p[0] - 400) * e / 800, c[1] - (p[1] - 400) * e / 800)
    cen = V[F].mean(1); u = e / 800
    # piano del suolo: nei campioni, la superficie orizzontale piu' alta entro 6 px
    nrm = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-12
    flat = np.abs(nrm[:, 2]) > 0.9
    S = []
    for p in d['ground']:
        q = W(p); m = flat & (np.hypot(cen[:, 0] - q[0], cen[:, 1] - q[1]) < 6 * u)
        if m.sum() > 3: S.append((q[0], q[1], np.median(cen[m, 2])))
    S = np.array(S); A = np.c_[S[:, :2], np.ones(len(S))]; w = np.ones(len(S))
    for _ in range(6):   # piano robusto
        co = np.linalg.lstsq(A * w[:, None], S[:, 2] * w, rcond=None)[0]; w = 1 / (1 + (np.abs(A @ co - S[:, 2]) / (0.3 / d['scale'])) ** 2)
    V = V.copy(); V[:, 2] -= co[0] * V[:, 0] + co[1] * V[:, 1] + co[2]   # suolo a z = 0
    cen = V[F].mean(1)
    keep = inpoly(cen[:, :2], [W(p) for p in d['poly']]) & (cen[:, 2] > d['cut'] / d['scale'])
    F, C = F[keep], C[keep]
    v, f, col = decimate(V, F, C, d['faces'], 0.02 / d['scale'])
    v = v.astype(float)
    sx, sy = W(d['seed'][0]); v[:, 0] -= sx; v[:, 1] -= sy
    # posa: scala, rotazione e traslazione sull'impronta del catasto
    near = [Polygon(b['r']) for b in B if abs(b['r'][0][0] - d['at'][0]) < 250 and abs(b['r'][0][1] - d['at'][1]) < 250]
    tgt = max((p for p in near if p.distance(Point(d['at'])) < 20), key=lambda p: p.area)
    pts = footprint_pts(v, f, 3.0 / d['scale'])
    (s, r, tx, ty), sc = fit(pts, d['scale'], d['rot'], d['seed'][1], tgt)
    a = math.radians(r); R = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
    v[:, :2] = v[:, :2] @ R * s + (tx, ty); v[:, 2] *= s
    # colori dell'originale ridotti a pochi toni puliti (le ombre cotte nella foto davano un grigio sporco)
    lum = col @ (0.3, 0.59, 0.11)
    dark, mid, light = {'palau': ((88, 104, 122), (205, 210, 212), (242, 242, 236)),
                        'agora': ((45, 92, 160), (120, 156, 176), (236, 238, 236))}[name]
    for _ in range(2):   # luminanza mediata sui vicini: niente macchie a denti di sega
        acc = np.zeros(len(v)); cnt = np.zeros(len(v))
        for k in range(3): np.add.at(acc, f[:, k], lum); np.add.at(cnt, f[:, k], 1)
        lum = (acc / np.maximum(cnt, 1))[f].mean(1)
    stops = {'palau': (30, 90, 150, 255), 'agora': (30, 80, 140, 200)}[name]
    cols = np.array((dark, dark, mid, light) if name == 'agora' else (dark, mid, light, light), float)
    col = np.stack([np.interp(lum, stops, cols[:, k]) for k in range(3)], 1)
    col = np.clip(col, 0, 255)
    np.savez_compressed(OUT + name + '.npz', v=v.astype(np.float32), f=f.astype(np.int32), c=col.astype(np.uint8))
    print(name, 'tri', len(f), 'scala', round(s, 2), 'rot', round(r, 1), 'pos', round(tx), round(ty), 'IoU', round(float(sc), 2), 'alt', round(float(v[:, 2].max())),
          'bbox', [round(float(x)) for x in (*v[:, :2].min(0), *v[:, :2].max(0))])


for name, d in M.items():
    if not ONLY or name in ONLY: build(name, d)
cfg = [dict(file=n + '.npz', replace=d['replace'], year=d['y']) for n, d in M.items()]
json.dump(cfg, open(OUT + 'real_models.json', 'w'), indent=1)
