"""Scansioni Sketchfab (CC BY, vedi cities/firenze/FONTI.md) -> mesh leggere in coordinate di Firenze, lette da build_render.py
(cities/firenze/models/real/real_models.json). Le .npz sono su git: il clone pulito non riscarica niente.
Uso (solo per rigenerarle; serve bpy): python tools/firenze_real_models.py CARTELLA_GLB
  CARTELLA_GLB = david.glb (uid 8f4827cf36964a17b90bad11f48298ac) e boar.glb (uid b4259c20e986432db9cd5b0848acfa1a),
  da https://api.sketchfab.com/v3/models/<uid>/download (file non fidati: cartella vuota)."""
import json, math, os, sys
import numpy as np
import bpy, bmesh

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cities', 'firenze', 'models', 'real')


# altezza (m, esagerata per leggerle dall'alto), x, y (m locali), quota della base sul terreno, rotazione (gradi)
A = {'david_marmo': (21.0, 124.6, -212.2, 5.9, -75.0), 'david_bronzo': (16.0, 868.0, -945.0, 21.9, 60.0), 'porcellino': (13.5, 18.4, -184.6, 2.9, -10.0)}


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=path); bpy.context.view_layer.update()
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
            p = uv.mean(1) % 1.0
            col = px[np.minimum((p[:, 1] * h).astype(int), h - 1), np.minimum((p[:, 0] * w).astype(int), w - 1), :3] * 255
        V.append(co); F.append(tri + n); C.append(col); n += len(co)
    return np.vstack(V).astype(float), np.vstack(F), np.vstack(C)


def decimate(V, F, C, target, merge):
    """unisce i doppioni, decima (colore per vertice interpolato), torna triangoli con colore per faccia."""
    used = np.unique(F); idx = np.zeros(len(V), np.int64); idx[used] = np.arange(len(used))
    V, F = V[used], idx[F]
    vc = np.zeros((len(V), 3)); cnt = np.zeros(len(V))
    for k in range(3): np.add.at(vc, F[:, k], C); np.add.at(cnt, F[:, k], 1)
    vc /= cnt[:, None]
    me = bpy.data.meshes.new('d'); me.from_pydata(V.tolist(), [], F.tolist()); me.update()
    a = me.attributes.new('k', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', (vc / 255).astype(np.float32).ravel())
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=merge); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('d', me); bpy.context.scene.collection.objects.link(o)
    mod = o.modifiers.new('dec', 'DECIMATE'); mod.ratio = min(1.0, target / max(1, len(me.polygons)))
    dg = bpy.context.evaluated_depsgraph_get()
    m2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); m2.calc_loop_triangles()
    v = np.empty(len(m2.vertices) * 3, np.float32); m2.vertices.foreach_get('co', v); v = v.reshape(-1, 3).astype(float)
    f = np.empty(len(m2.loop_triangles) * 3, np.int32); m2.loop_triangles.foreach_get('vertices', f); f = f.reshape(-1, 3)
    k = np.empty(len(m2.vertices) * 3, np.float32); m2.attributes['k'].data.foreach_get('vector', k); k = k.reshape(-1, 3)
    return v, f, np.clip(k[f].mean(1) * 255, 0, 255)


def place(v, height, x, y, z, rot):
    """alta `height` m, centrata sulla base in (x, y), base a quota z, ruotata di rot gradi (antiorario)."""
    v = v.copy(); mn, mx = v.min(0), v.max(0); v[:, :2] -= (mn[:2] + mx[:2]) / 2; v[:, 2] -= mn[2]; v *= height / (mx[2] - mn[2])
    a = math.radians(rot); c, s = math.cos(a), math.sin(a)
    v[:, :2] = v[:, :2] @ np.array([[c, s], [-s, c]]); v += (x, y, z)
    return v


def save(name, v, f, col):
    np.savez_compressed(os.path.join(OUT, name + '.npz'), v=np.round(v, 2).astype(np.float32), f=f.astype(np.int32), c=col.astype(np.uint8))


def main(glb):
    os.makedirs(OUT, exist_ok=True)
    # David: scansione senza texture, marmo (piazza) o bronzo verde (Piazzale)
    V, F, C = load(os.path.join(glb, 'david.glb')); v, f, _ = decimate(V, F, C, 14000, 0.004)
    save('david_marmo', place(v, *A['david_marmo']), f, np.tile((196, 190, 176), (len(f), 1)))
    save('david_bronzo', place(v, *A['david_bronzo']), f, np.tile((74, 112, 88), (len(f), 1)))
    # Porcellino: scansione della statua vera (con la fontanella); via il piano e il plinto di legno sotto z = 0,33
    V, F, C = load(os.path.join(glb, 'boar.glb')); v, f, col = decimate(V, F, C, 14000, 0.004)
    k = v[f].mean(1)[:, 2] > 0.33; f, col = f[k], col[k]; u = np.unique(f); i = np.zeros(len(v), int); i[u] = np.arange(len(u)); v, f = v[u], i[f]
    col = 255 * (col / 255) ** 0.75   # il bronzo scuro sparirebbe dall'alto
    save('porcellino', place(v, *A['porcellino']), f, col)
    json.dump([{'file': 'david_marmo.npz', 'replace': ['David'], 'year': 1503.95, 'hide': False},
               {'file': 'david_bronzo.npz', 'replace': ['Piazzale Michelangelo'], 'year': 1873.4, 'hide': False},
               {'file': 'porcellino.npz', 'replace': ['Porcellino'], 'year': 1633.8, 'hide': False}],
              open(os.path.join(OUT, 'real_models.json'), 'w'), indent=1)
    print('ok')


if __name__ == '__main__':
    main(sys.argv[1])
