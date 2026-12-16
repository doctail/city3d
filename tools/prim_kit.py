"""Primitive per modelli di monumenti (Fr = riferimento locale, R = registratore di primitive della Builder).
Copiate da tools/lyon_profiles2.py (branch claude/lyon-orbit-shorts) cosi' Parigi non dipende da dati di Lione."""
import json, math, os
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union

def circ(x, y, r, n=16): return Polygon([(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)])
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




