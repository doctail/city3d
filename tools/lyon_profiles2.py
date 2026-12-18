"""Secondo passaggio di modellazione dei monumenti di Lione (16/12/2026): Fourviere, Saint-Jean, Saint-Nizier, Tour metallique.
Come tools/lyon_profiles.py ma con composizione di volumi (navate, transetti, torri, tetti a falda, guglie, traliccio a travi):
le primitive della Builder vengono registrate come {m, a, k} in 'prims' e riprodotte da kit.landmarks_kit.profile_stack.
Uso (radice repo): python3 tools/lyon_profiles2.py  ->  cities/lyon/models/{fourviere,saintjean,stnizier,tourmetal}_v2.json
Fonti, quote e conf di ogni valore: cities/lyon/orbit/MONUMENTI_V2.md. Sagome: export OSM locali (cities/lyon/orbit/osm/)."""
import json, math, os, sys
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
sys.path.insert(0, os.path.dirname(__file__))
import lyon_profiles as lp
from lyon_profiles import osmfp, circ, L

M = 'cities/lyon/models/'
WIN, STO = 1.0, 0.05


class Fr:
    """riferimento locale: origine (x,y), asse u a 'ang' gradi da est, v a sinistra"""
    def __init__(s, x, y, ang):
        s.x, s.y, s.a = x, y, ang; r = math.radians(ang); s.u = (math.cos(r), math.sin(r)); s.v = (-math.sin(r), math.cos(r))
    def at(s, a, b): return (s.x + a * s.u[0] + b * s.v[0], s.y + a * s.u[1] + b * s.v[1])
    def rect(s, s0, s1, t0, t1): return Polygon([s.at(s0, t0), s.at(s1, t0), s.at(s1, t1), s.at(s0, t1)])
    def poly(s, pts): return Polygon([s.at(a, b) for a, b in pts])
    def ngon(s, a, b, r, n, rot=0.0):
        cx, cy = s.at(a, b); return Polygon([(cx + r * math.cos(math.radians(rot) + 2 * math.pi * i / n), cy + r * math.sin(math.radians(rot) + 2 * math.pi * i / n)) for i in range(n)])
    def to_local(s, x, y):
        dx, dy = x - s.x, y - s.y; return dx * s.u[0] + dy * s.u[1], dx * s.v[0] + dy * s.v[1]


def _ser(v):
    if isinstance(v, Polygon):
        g = v.simplify(0.05) if len(v.exterior.coords) > 12 else v
        return {'p': [[round(x, 2), round(y, 2)] for x, y in g.exterior.coords][:-1]}
    if isinstance(v, (list, tuple)): return [_ser(x) for x in v]
    if isinstance(v, float): return round(v, 3)
    return v


class R:
    """Registratore delle primitive (stessi nomi della Builder)"""
    def __init__(s): s.prims = []; s.slices = []
    def _p(s, m, *a, **k):
        if m in ('prism', 'wedge', 'hip') and (a[0] is None or a[0].is_empty): return
        if m == 'prism':
            g = a[0]
            if g.geom_type == 'MultiPolygon': g = max(g.geoms, key=lambda q: q.area)
            if g.area < 0.3: return
            a = (g,) + a[1:]
        s.prims.append({'m': m, 'a': _ser(list(a)), 'k': {kk: _ser(vv) for kk, vv in k.items()}})
    def prism(s, geom, z0, z1, c, a=STO, f=0.0, g='body', top=None): s._p('prism', geom, z0, z1, c, a, f, g, top=top)
    def wedge(s, geom, z0, za, zb, ax, c, top, a=STO, f=0.0, g='roof'): s._p('wedge', geom, z0, za, zb, list(ax), c, top, a, f, g)
    def hip(s, geom, z0, rh, c, f=0.0, g='roof', a=STO): s._p('hip', geom, z0, rh, c, f, g, a)
    def cone(s, x, y, r0, r1, z0, z1, c, a=STO, f=0.0, g='roof', seg=12): s._p('cone', x, y, r0, r1, z0, z1, c, a, f, g, seg)
    def cyl(s, x, y, rad, z0, z1, c, a=STO, f=0.0, g='body', seg=12): s._p('cyl', x, y, rad, z0, z1, c, a, f, g, seg)
    def dome(s, x, y, rad, z0, hz, c, a=STO, f=0.0, g='dome'): s._p('dome', x, y, rad, z0, hz, c, a, f, g)
    def beam(s, p0, p1, w, h, c, a=STO, f=0.0, g='body'): s._p('beam', list(p0), list(p1), w, h, c, a, f, g)
    def slab(s, geom, c='stone2', g='found', f=0.0):   # base reale (fa da 'centro' per make_shorts e da fondazione)
        for gg in (geom.geoms if hasattr(geom, 'geoms') else [geom]):
            if gg.area > 2: s.slices.append({'z0': 0.0, 'z1': 0.6, 'r': [[round(x, 2), round(y, 2)] for x, y in gg.simplify(0.3).exterior.coords][:-1], 'c': c, 'g': g, 'f': f, 'a': STO})
    def gable(s, F, s0, s1, t0, t1, z0, rh, c, roof, f, g, along='u'):
        if along == 'u':
            tm = (t0 + t1) / 2
            s.wedge(F.rect(s0, s1, t0, tm), z0, z0, z0 + rh, F.v, c, roof, STO, f, g); s.wedge(F.rect(s0, s1, tm, t1), z0, z0, z0 + rh, (-F.v[0], -F.v[1]), c, roof, STO, f, g)
        else:
            sm = (s0 + s1) / 2
            s.wedge(F.rect(s0, sm, t0, t1), z0, z0, z0 + rh, F.u, c, roof, STO, f, g); s.wedge(F.rect(sm, s1, t0, t1), z0, z0, z0 + rh, (-F.u[0], -F.u[1]), c, roof, STO, f, g)
    def lean(s, F, s0, s1, t0, t1, z0, rh, c, roof, f, g, up):   # tetto a una falda che sale nel verso 'up' (+1/-1 su v)
        s.wedge(F.rect(s0, s1, t0, t1), z0, z0, z0 + rh, (F.v[0] * up, F.v[1] * up), c, roof, STO, f, g)
    def slits(s, F, a, b, w, z0, z1, f, g, n=1, faces=(0, 1, 2, 3), ow=0.9, c='dark'):
        """feritoie scure sulle 4 facce di una torre quadrata di lato w centrata in (a,b)"""
        for k in faces:
            ds, dt = [(1, 0), (0, 1), (-1, 0), (0, -1)][k]
            for j in range(n):
                o = (j - (n - 1) / 2) * w / max(n, 1) * 0.8
                cs, ct = a + ds * (w / 2) - dt * o, b + dt * (w / 2) + ds * o
                s.prism(F.rect(cs - abs(ds) * 0.2 - abs(dt) * ow / 2, cs + abs(ds) * 0.2 + abs(dt) * ow / 2, ct - abs(dt) * 0.2 - abs(ds) * ow / 2, ct + abs(dt) * 0.2 + abs(ds) * ow / 2), z0, z1, c, STO, f, g)
    def save(s, path, **meta):
        H = 0.0
        for p in s.prims:
            m, a = p['m'], p['a']
            if m == 'prism': H = max(H, a[2])
            elif m == 'wedge': H = max(H, a[1], a[2], a[3])
            elif m == 'hip': H = max(H, a[1] + a[2])
            elif m == 'cone': H = max(H, a[5])
            elif m == 'cyl': H = max(H, a[4])
            elif m == 'dome': H = max(H, a[3] + a[4])
            elif m == 'beam': H = max(H, a[0][2], a[1][2])
        d = {'height_m': round(H, 1), 'step': 3.0, 'slices': s.slices, 'prims': s.prims, **meta}
        json.dump(d, open(path, 'w')); print(f'{os.path.basename(path)}: h={H:.1f} m, {len(s.slices)} fette, {len(s.prims)} primitive')




# ---------------------------------------------------------------- 1. Basilica di Fourviere
def fourviere():
    r = R(); O = lp.O1
    full = osmfp(O, 247450124)                      # sagoma dei muri (OSM building:part h=25)
    outer = osmfp(O, 29179429)
    nave = osmfp(O, 249504868)                      # corpo centrale h=30 + tetto a falde 5 m
    C = (-1005.7, -587.0); F = Fr(C[0], C[1], -6.5)  # u: ovest -> est (facciata a ovest, abside a est)
    WALL, ROOFC, TOWC, CAP = 'cream', '#9fb3c4', 'limestone', '#263A61'
    r.slab(outer.union(full).buffer(0.5))
    # abside (fase 1 del cantiere, 1872-74: prima il santuario)
    ax_, ay_ = F.at(27.4, 1.5)
    r.prism(full, 0, 25, WALL, STO, 0.05, 'body')
    r.cone(ax_, ay_, 9.8, 0.3, 25, 33.5, '#9fb3c4', STO, 0.12, 'roof', 14)
    # navata alta: muri 25 -> 30 e tetto a due falde (OSM: h 30, roof 5, colore AACCDD)
    nv = F.rect(-34.0, 19.0, -9.8, 10.8)
    r.prism(nv, 25, 30, WALL, STO, 0.30, 'body')
    r.gable(F, -34.0, 19.0, -9.8 - 0.6, 10.8 + 0.6, 30, 5.2, WALL, ROOFC, 0.46, 'roof', 'u')
    # transetto basso verso ovest e est: timpani laterali (rettangoli OSM h25 'across')
    r.gable(F, 10.0, 22.5, -18.0, 18.0, 25, 4.0, WALL, ROOFC, 0.40, 'roof', 'v')
    # frontone di facciata a ovest (OSM: part h32, min 20, tetto 5 'across')
    fg = F.rect(-37.8, -33.0, -9.4, 9.6)
    r.prism(fg, 25, 32, WALL, STO, 0.55, 'facade')
    r.gable(F, -37.8, -33.0, -9.8, 10.0, 32, 5.0, WALL, ROOFC, 0.58, 'facade', 'v')
    r.prism(F.rect(-38.15, -37.7, -3.2, 3.2), 0.0, 14.0, 'dark', STO, 0.56, 'facade')            # portale
    r.prism(F.rect(-38.0, -37.75, -2.2, 2.2), 21, 27, 'dark', STO, 0.57, 'facade')               # rosone
    # quattro torri ottagonali (OSM: 38/40 m + tetto; 48 m documentati [Certain]), cornicione e cappello a piramide scura
    for i, (wid, ht) in enumerate([(167592993, 38), (167592991, 38), (167593000, 40), (167592998, 40)]):
        pg = osmfp(O, wid); c = pg.centroid; rad = math.sqrt(pg.area / (2 * math.sqrt(2)) * 1.0) * 1.12   # raggio ottagono ~ da area
        rad = max(4.0, min(5.0, math.sqrt(pg.area / 2.828) * 1.08)); f0 = 0.66 + 0.06 * i
        r.prism(pg, 0, 36.5, TOWC, STO, f0, 'towers')
        r.prism(pg.buffer(0.7), 36.5, 38.2, TOWC, STO, f0 + 0.01, 'towers')
        r.prism(pg.buffer(0.2), 38.2, ht + 2.5, TOWC, STO, f0 + 0.02, 'towers')
        for k in range(8):   # feritoie sul fusto (arcate della galleria superiore)
            a = math.pi / 4 * (k + 0.5); r.prism(circ(c.x + rad * 0.93 * math.cos(a), c.y + rad * 0.93 * math.sin(a), 0.55, 4), 40.5, ht + 1.5, 'dark', STO, f0 + 0.03, 'towers') if ht == 40 else r.prism(circ(c.x + rad * 0.93 * math.cos(a), c.y + rad * 0.93 * math.sin(a), 0.55, 4), 38.5, ht + 1.0, 'dark', STO, f0 + 0.03, 'towers')
        r.cone(c.x, c.y, rad * 1.05, 0.25, ht + 2.5, 48.0, CAP, STO, f0 + 0.04, 'towers', 8)
        r.cone(c.x, c.y, 0.35, 0.05, 48.0, 50.0, 'gold', STO, f0 + 0.045, 'towers', 4)
    # Cappella Saint-Thomas / vecchio campanile con la statua dorata della Vergine (5,6 m; OSM part h30 + cupola 6)
    cp = osmfp(O, 60752859)
    r.prism(cp.intersection(F.rect(-30, 30, -60, -16.0)), 0, 12, 'cream', STO, 0.04, 'chapel')
    r.cone(*[v for v in (cp.centroid.x, cp.centroid.y)], 1.0, 0.1, 12, 13, 'cream', STO, 0.04, 'chapel', 4)
    tw = osmfp(O, 249504867); tc = tw.centroid
    r.prism(tw, 0, 30, 'cream', STO, 0.03, 'chapel')
    r.dome(tc.x, tc.y, 4.2, 30, 6.0, CAP, STO, 0.05, 'chapel')
    r.cyl(tc.x, tc.y, 0.6, 36, 38.5, 'gold', STO, 0.05, 'chapel', 6)
    r.cone(tc.x, tc.y, 1.1, 0.3, 38.5, 41.6, 'gold', STO, 0.05, 'chapel', 6)                 # statua dorata 5,6 m
    r.save(M + 'fourviere_v2.json', src='OSM building:part (way 247450124 muri 25 m, 249504868 navata 30+5, 4 torri 38/40, apside 249504866) + torri 48 m e statua 5,6 m da fr.wikipedia', conf='medium',
           note='sagome e quote OSM; torri 48 m documentate; quote navata (30+5 m), cornicione e cappelli delle torri parametrici; altezza OSM 2,5 m di way 125690785 ignorata (errore)')


# ---------------------------------------------------------------- 2. Cattedrale Saint-Jean
def saintjean():
    r = R(); O = lp.O1
    pg = osmfp(O, 136200148)
    F = Fr(-659.7, -744.6, -21.0)       # u: facciata (ovest) -> abside (est); asse da torri OSM e chevet
    ST, ROOFC = 'limestone', '#6b7280'
    r.slab(pg.buffer(0.5), g='choir')
    # --- coro e abside (1180-1200: costruiti per primi) ---
    r.prism(F.rect(58.0, 73.5, -6.65, 6.65), 0, 24.3, ST, STO, 0.05, 'choir')
    r.gable(F, 58.0, 73.5, -6.65 - 0.4, 6.65 + 0.4, 24.3, 6.5, ST, ROOFC, 0.10, 'choir', 'u')
    ap = F.ngon(73.5, 0, 6.65 / math.cos(math.pi / 14), 14, 0.0).intersection(F.rect(73.4, 90, -10, 10))
    r.prism(ap, 0, 24.3, ST, STO, 0.12, 'choir')
    ax_, ay_ = F.at(73.5, 0); r.cone(ax_, ay_, 7.6, 0.3, 24.3, 31.5, ROOFC, STO, 0.14, 'choir', 7)
    r.prism(F.rect(40.0, 58.0, -13.5, 13.5).intersection(pg.buffer(3)), 0, 16, ST, STO, 0.16, 'choir')   # cappelle radiali / deambulatorio basso
    # --- navata (1250-1415): navate laterali, navata alta, tetto, contrafforti ---
    side = pg.intersection(F.rect(0, 58.0, -17.0, 17.0))
    for i in range(4):   # a fette da est a ovest (la navata cresce verso la facciata)
        s1 = 58.0 - 14.5 * i; s0 = s1 - 14.5
        r.prism(side.intersection(F.rect(s0, s1, -20, 20)), 0, 17.0, ST, STO, 0.03 + 0.22 * i, 'nave')
        r.prism(F.rect(s0, s1, -6.65, 6.65), 17.0, 32.5, ST, STO, 0.05 + 0.22 * i, 'nave')
        r.gable(F, s0, s1, -6.65 - 0.5, 6.65 + 0.5, 32.5, 8.0, ST, ROOFC, 0.10 + 0.22 * i, 'nave', 'u')
        for sg in (-1, 1):   # navata laterale: tetto a una falda; contrafforti con pinnacolo
            r.lean(F, s0, s1, sg * 6.65, sg * 13.4, 17.0, 3.5, ST, ROOFC, 0.08 + 0.22 * i, 'nave', -sg)
            for sm in (s0 + 3.5, s0 + 11.0):
                r.prism(F.rect(sm - 0.9, sm + 0.9, sg * 13.0 + (0 if sg > 0 else -2.8), sg * 13.0 + (2.8 if sg > 0 else 0)), 0, 21.5, ST, STO, 0.12 + 0.22 * i, 'nave')
                bx, by = F.at(sm, sg * 14.4); r.cone(bx, by, 1.1, 0.1, 21.5, 25.5, ST, STO, 0.13 + 0.22 * i, 'nave', 4)
    # transetto appena sporgente con rosoni (1235-1250, gruppo nave)
    r.prism(F.rect(44.0, 54.0, -15.2, 15.2), 0, 24.0, ST, STO, 0.30, 'nave')
    r.gable(F, 44.0, 54.0, -15.2, 15.2, 24.0, 6.0, ST, ROOFC, 0.34, 'nave', 'v')
    # --- torri di facciata (nord 1308-22, sud ~1400), 44 m senza guglie [Certain], terrazza e pinnacoli ---
    for k, sg in enumerate((1, -1)):
        g = 'tower_n' if sg == 1 else 'tower_s'; a, b = 4.6, sg * 8.9; sq = F.rect(a - 4.1, a + 4.1, b - 4.1, b + 4.1)
        r.prism(sq, 0, 28, ST, STO, 0.05, g); r.prism(sq, 28, 44, ST, STO, 0.50, g)
        r.slits(F, a, b, 8.2, 14, 22, 0.52, g, n=1); r.slits(F, a, b, 8.2, 31, 40, 0.55, g, n=2)
        r.prism(sq.buffer(0.55, join_style=2), 44, 45.2, ST, STO, 0.70, g)
        for sx in (-1, 1):
            for sy in (-1, 1):
                px, py = F.at(a + sx * 3.5, b + sy * 3.5); r.cone(px, py, 0.9, 0.1, 45.2, 49.0, ST, STO, 0.78, g, 4)
        r.hip(sq.buffer(-0.3, join_style=2), 45.2, 2.2, ROOFC, 0.85, g)
    # --- facciata (1420-1476): frontone tra le torri, portali, rosone ---
    r.prism(F.rect(0.0, 3.4, -4.9, 4.9), 0, 33, ST, STO, 0.10, 'facade')
    r.wedge(F.rect(0.0, 3.4, -4.9, 0), 33, 33, 39.5, F.v, ST, ST, STO, 0.30, 'facade'); r.wedge(F.rect(0.0, 3.4, 0, 4.9), 33, 33, 39.5, (-F.v[0], -F.v[1]), ST, ST, STO, 0.30, 'facade')
    r.prism(F.rect(-0.3, 0.2, -1.2, 1.2), 0.01, 11, 'dark', STO, 0.50, 'facade')
    for sg in (-1, 1): r.prism(F.rect(-0.3, 0.2, sg * 4.0 - 0.8, sg * 4.0 + 0.8), 0.01, 9, 'dark', STO, 0.50, 'facade')
    r.prism(F.rect(-0.3, 0.2, -1.8, 1.8), 18, 24, 'dark', STO, 0.55, 'facade')
    r.save(M + 'saintjean_v2.json', src='sagoma OSM way 136200148; fr.wikipedia: 80 m (coro 20 m), nave 13,3 m, 3 navate 26 m, volte nave 32,5 m / coro 24,3 m, torri 44 m senza guglie', conf='medium',
           note='asse e posizione da torri/chevet OSM; quote documentate (volte, torri); tetti (cresta ~40 m), navate laterali 17 m, transetto: stimati; fasi coro/navata/torri/facciata da fr.wikipedia')


# ---------------------------------------------------------------- 3. Eglise Saint-Nizier
def stnizier():
    r = R(); O = lp.O2
    pg = osmfp(O, 60801683)
    F = Fr(-175.5, -320.6, 2.0)     # facciata a ovest (certo), coro a est
    ST, ROOFC = 'limestone', '#6b7280'
    r.slab(pg.buffer(0.5), g='choir')
    # coro e abside poligonale (1303-1360)
    r.prism(F.rect(52.0, 66.0, -7.0, 7.0), 0, 24, ST, STO, 0.05, 'choir')
    r.gable(F, 52.0, 66.0, -7.4, 7.4, 24, 6.0, ST, ROOFC, 0.10, 'choir', 'u')
    ap = F.ngon(66.0, 0, 7.2 / math.cos(math.pi / 10), 10, 0.0).intersection(F.rect(65.9, 90, -12, 12))
    r.prism(ap, 0, 24, ST, STO, 0.12, 'choir'); ax_, ay_ = F.at(66.0, 0); r.cone(ax_, ay_, 8.0, 0.3, 24, 30.5, ROOFC, STO, 0.14, 'choir', 5)
    r.prism(pg.intersection(F.rect(46.0, 72.0, -22, 22)), 0, 14, ST, STO, 0.04, 'choir')                    # cappelle del coro (sagoma OSM)
    # navata (1360-1450): voltaa ~29 m [Likely], navate laterali ~15 m
    side = pg.intersection(F.rect(8.0, 52.0, -16.5, 16.5))
    for i in range(3):
        s1 = 52.0 - 14.7 * i; s0 = s1 - 14.7
        r.prism(side.intersection(F.rect(s0, s1, -20, 20)), 0, 15, ST, STO, 0.04 + 0.30 * i, 'nave')
        r.prism(F.rect(s0, s1, -6.2, 6.2), 15, 29, ST, STO, 0.08 + 0.30 * i, 'nave')
        r.gable(F, s0, s1, -6.2 - 0.5, 6.2 + 0.5, 29, 8.5, ST, ROOFC, 0.14 + 0.30 * i, 'nave', 'u')
        for sg in (-1, 1):
            r.lean(F, s0, s1, sg * 6.2, sg * 15.8, 15, 4.0, ST, ROOFC, 0.10 + 0.30 * i, 'nave', -sg)
            for sm in (s0 + 3.5, s0 + 11.0):   # archi rampanti verso la navata alta (ben visibili da fuori)
                bx0, by0 = F.at(sm, sg * 16.6); bx1, by1 = F.at(sm, sg * 7.0)
                r.prism(F.rect(sm - 0.8, sm + 0.8, sg * 15.6 - (0 if sg > 0 else 2.4), sg * 15.6 + (2.4 if sg > 0 else 0)), 0, 19, ST, STO, 0.16 + 0.30 * i, 'nave')
                r.beam((bx0, by0, 17.5), (bx1, by1, 24.0), 1.1, 1.2, ST, STO, 0.17 + 0.30 * i, 'nave')
    # --- torri di facciata: nord (fine XV sec., guglia di mattoni rosa), sud (1843-57, guglia di pietra traforata) ---
    for sg in (1, -1):
        g = 'tower_n' if sg == 1 else 'tower_s'; a, b = 5.0, sg * 10.4; sq = F.rect(a - 5.0, a + 5.0, b - 5.0, b + 5.0); cx, cy = F.at(a, b)
        top = 56.0 if sg == 1 else 60.0; sc = 'brick2' if sg == 1 else 'limestone'
        r.prism(sq, 0, 32, ST, STO, 0.05, g)
        r.slits(F, a, b, 10.0, 12, 24, 0.20, g, n=2, ow=1.0)
        r.prism(sq.buffer(0.6, join_style=2), 32, 33.5, ST, STO, 0.30, g)                                    # terrazza da cui parte la guglia
        r.prism(F.ngon(a, b, 4.2 / math.cos(math.pi / 8), 8, 22.5).buffer(0), 33.5, 44, ST, STO, 0.40, g)    # lanterna ottagonale
        r.slits(F, a, b, 7.2, 36, 42, 0.45, g, n=1, ow=1.4, faces=(0, 1, 2, 3))
        r.cone(cx, cy, 4.9 if sg == 1 else 5.1, 0.25, 44, top, sc, STO, 0.55, g, 8)
        for ox in (-1, 1):
            for oy in (-1, 1):
                px, py = F.at(a + ox * 4.2, b + oy * 4.2); r.cone(px, py, 0.9, 0.1, 33.5, 39.5, ST, STO, 0.50, g, 4)
    # frontone centrale, portale (Delorme), rosone
    r.prism(F.rect(0.0, 3.0, -5.2, 5.2), 0, 27, ST, STO, 0.35, 'nave')
    r.wedge(F.rect(0.0, 3.0, -5.2, 0), 27, 27, 33, F.v, ST, ST, STO, 0.38, 'nave'); r.wedge(F.rect(0.0, 3.0, 0, 5.2), 27, 27, 33, (-F.v[0], -F.v[1]), ST, ST, STO, 0.38, 'nave')
    r.prism(F.rect(-0.3, 0.2, -1.6, 1.6), 0.01, 10, 'dark', STO, 0.39, 'nave'); r.prism(F.rect(-0.3, 0.2, -1.5, 1.5), 17, 23, 'dark', STO, 0.39, 'nave')
    r.save(M + 'stnizier_v2.json', src='sagoma OSM way 60801683; fr.wikipedia (facciata a ovest, due guglie asimmetriche, torre nord fine XV sec., torre sud 1843-57); geneawiki 74x28 m, volta ~29 m', conf='low',
           note='altezze delle guglie (56/60 m) e delle navate laterali stimate; pss-archi indica ~45 m totali (non riconciliato)')


# ---------------------------------------------------------------- 4. Tour metallique (traliccio)
def tourmetal():
    r = R(); O = lp.O2
    pg = osmfp(O, 45144233); c = pg.centroid; F = Fr(c.x, c.y, 9.7)
    HB, HT, ZT = 7.8, 0.85, 80.0       # semi-lato alla base e in cima; quota del traliccio principale (osservatorio 80 m)
    hw = lambda z: HT + (HB - HT) * (1 - z / ZT) ** 1.75
    nlev = 14; zs = [ZT * (i / nlev) ** 1.12 for i in range(nlev + 1)]    # pannelli piu' bassi in basso
    IR, LG = 'iron', 'dark'
    r.slab(pg.buffer(0.5), c='stone2', g='piers')
    for sx in (-1, 1):
        for sy in (-1, 1):   # plinti in muratura sotto le gambe (7.200 t di muratura, fr.wikipedia)
            px, py = F.at(sx * HB, sy * HB); r.prism(circ(px, py, 2.2, 8), 0, 2.4, 'granite', STO, 0.01, 'piers')
    for i in range(nlev):
        z0, z1 = zs[i], zs[i + 1]; f = 0.05 + 0.85 * (z0 / ZT); h0, h1 = hw(z0), hw(z1)
        corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        for k, (sx, sy) in enumerate(corners):   # gambe (4 montanti curvi)
            a = F.at(sx * h0, sy * h0); b = F.at(sx * h1, sy * h1)
            r.beam((a[0], a[1], z0), (b[0], b[1], z1), 1.25 - 0.6 * i / nlev, 1.25 - 0.6 * i / nlev, IR, STO, f, 'legs')
        for k in range(4):   # facce: traverso al piano z1 + due diagonali
            (sx0, sy0), (sx1, sy1) = corners[k], corners[(k + 1) % 4]
            pa, pb = F.at(sx0 * h1, sy0 * h1), F.at(sx1 * h1, sy1 * h1)
            r.beam((pa[0], pa[1], z1), (pb[0], pb[1], z1), 0.45, 0.45, LG, STO, f + 0.003, 'lattice')
            la, lb = F.at(sx0 * h0, sy0 * h0), F.at(sx1 * h0, sy1 * h0)
            r.beam((la[0], la[1], z0), (pb[0], pb[1], z1), 0.38, 0.38, LG, STO, f + 0.004, 'lattice')
            r.beam((lb[0], lb[1], z0), (pa[0], pa[1], z1), 0.38, 0.38, LG, STO, f + 0.004, 'lattice')
    # piattaforme: 1 = terrazza del ristorante Gay / belvedere (quota stimata), 2 = intermedia, 3 = osservatorio a 80 m [Likely]
    for zp, ext, th, ff in ((26.0, 2.6, 0.9, 0.35), (54.0, 1.9, 0.7, 0.62), (80.0, 2.4, 0.9, 0.9)):
        h = hw(zp) + ext
        r.prism(F.rect(-h, h, -h, h), zp - th, zp, 'iron', STO, ff, 'deck', top='stone2')
        r.prism(F.rect(-h, h, -h, h).difference(F.rect(-h + 0.35, h - 0.35, -h + 0.35, h - 0.35)), zp, zp + 1.1, 'dark', STO, ff + 0.005, 'deck')   # parapetto
    h = hw(80.0)
    r.prism(F.rect(-h - 0.4, h + 0.4, -h - 0.4, h + 0.4), 80.0, 83.6, 'cream', STO, 0.93, 'cabin')                   # cabina dell'osservatorio
    r.hip(F.rect(-h - 0.9, h + 0.9, -h - 0.9, h + 0.9), 83.6, 2.3, 'slate', 0.95, 'cabin')
    r.cyl(c.x, c.y, 0.18, 85.8, 85.9, 'iron', STO, 0.96, 'cabin', 6); r.cone(c.x, c.y, 0.3, 0.05, 85.9 - 0.0001, 85.9, 'iron', STO, 0.97, 'cabin', 4)
    r.save(M + 'tourmetal_v2.json', src='fr.wikipedia: 85,9 m (101 m con antenna TV poi aggiunta), 210 t, struttura reticolare 1892-94, osservatorio a ~80 m, simile al 3o piano della Torre Eiffel; pianta OSM way 45144233 (~19 m)', conf='low',
           note='traliccio parametrico: 4 gambe curve con traversi e diagonali, 3 piattaforme (26/54/80 m; solo 80 m documentata), plinti di muratura; antenna TV del 1950s non modellata')


if __name__ == '__main__':
    which = sys.argv[1:] or ['fourviere', 'saintjean', 'stnizier', 'tourmetal']
    for w in which: globals()[w]()
