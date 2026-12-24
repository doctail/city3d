"""Firenze, territorio (opt-in 'firenze_*'): fortezze dal poligono OSM, Piazzale Michelangelo, ponti sull'Arno, pescaie.
Piante da OpenStreetMap (Nominatim/Overpass, 24/12/2026); le quote verticali sono stime [non verificate]."""
import math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from kit.landmarks_kit import Builder, preset, Frame

BRICK, BRICK2, STONE, PALE, GRASS = '#a97258', '#96634d', '#c9b794', '#e4dccb', '#7d8a55'
ROAD, DARK, BRONZE = '#a9a093', '#3b3630', '#4f6e5e'


def _polys(g):
    return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > 1.0]


def _prism(B, g, z0, z1, c, f, grp, top=None):
    for p in _polys(g): B.prism(p, z0, z1, c, f=f, g=grp, top=top, simp=0.2)


def _band(outer, inner):
    """Anello outer - inner come quadrilateri per lato (Builder.prism non ha buchi), senza sovrapposizioni."""
    ring = outer.difference(inner); out = []; seen = Polygon()
    pts = list(outer.exterior.coords)
    ccw = outer.exterior.is_ccw
    d = outer.exterior.distance(inner.exterior) + 1.0 if not inner.is_empty and inner.geom_type == 'Polygon' else 20.0
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        if L < 0.5: continue
        ux, uy = (bx - ax) / L, (by - ay) / L; nx, ny = (-uy, ux) if ccw else (uy, -ux)
        q = Polygon([(ax - ux, ay - uy), (bx + ux, by + uy), (bx + ux + nx * d * 1.3, by + uy + ny * d * 1.3), (ax - ux + nx * d * 1.3, ay - uy + ny * d * 1.3)])
        piece = q.intersection(ring).difference(seen)
        seen = seen.union(q)
        out += _polys(piece)
    return out


@preset('firenze_fortezza')
def fortezza(ctx):
    """Forte bastionato sul poligono vero (footprint): scarpa, cordone di pietra, parapetto, terrapieno erboso; mastio opzionale.
    params: h (muro), mastio [[x, y] * 4] in metri locali, casino true = palazzina al centro (Belvedere)."""
    B = Builder(ctx)
    P = ctx.fp.simplify(1.5)
    h = float(ctx.g('h', 12.0))
    i1 = P.buffer(-6.0, join_style=2); i2 = P.buffer(-17.0, join_style=2); o1 = P.buffer(2.6, join_style=2)
    clear = []
    for k, q in enumerate(_band(o1, P)):    # scarpa (zoccolo inclinato simulato)
        B.prism(q, -2, h * 0.42, BRICK2, f=0.05, g='walls', simp=0)
    for k, q in enumerate(_band(P, i1)):
        f = 0.1 + 0.5 * (k % 10) / 10.0
        B.prism(q, -2, h, BRICK, f=f, g='walls', simp=0); clear.append(q.buffer(3.0, join_style=2))
    for q in _band(P.buffer(0.7, join_style=2), P.buffer(-0.8, join_style=2)):
        B.prism(q, h - 2.2, h - 1.1, PALE, f=0.7, g='walls', simp=0)          # cordone
        B.prism(q, h, h + 1.6, STONE, f=0.8, g='walls', simp=0)               # parapetto
    if not i2.is_empty:
        for big in _polys(i1):
            for q in _band(big, big.buffer(-9.0, join_style=2)):
                B.prism(q, 0, h * 0.62, GRASS, f=0.75, g='walls', simp=0)     # terrapieno
    # spigoli dei bastioni in pietra chiara
    for x, y in list(P.exterior.coords)[:-1]:
        B.cyl(x, y, 1.7, -2, h + 2.2, PALE, f=0.85, g='walls', seg=6)
    m = ctx.g('mastio')
    if m:
        M = Polygon(m).buffer(0)
        B.prism(M.buffer(1.5, join_style=2), -2, 6, STONE, f=0.3, g='mastio', simp=0)
        B.prism(M, 6, h + 9, '#8f7456', f=0.5, g='mastio', simp=0)
        for z in (9.0, 13.0, 17.0):
            B.prism(M.buffer(0.5, join_style=2), z, z + 0.7, '#a58d6c', f=0.65, g='mastio', simp=0)
        B.prism(M.buffer(1.6, join_style=2), h + 9, h + 10.6, STONE, f=0.8, g='mastio', top=BRICK2, simp=0)
        pts = list(M.exterior.coords)
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):   # bugne a punta (palle e diamanti)
            L = math.hypot(bx - ax, by - ay); n = int(L / 4.5)
            for k in range(n):
                t = (k + 0.5) / n; x, y = ax + (bx - ax) * t, ay + (by - ay) * t
                for z in (7.0, 11.0, 15.0): B.cone(x, y, 1.2, 0.3, z, z + 1.4, STONE, f=0.7, g='mastio', seg=4)
        c = M.centroid
        B.cyl(c.x, c.y, 12.0, h + 10.6, h + 14, '#8f7456', f=0.9, g='mastio', seg=8)
        B.cone(c.x, c.y, 13.0, 0.5, h + 14, h + 21, '#a87460', f=0.95, g='mastio', seg=8)
        clear.append(M.buffer(3.0, join_style=2))
    if ctx.g('casino'):
        c = P.centroid; F = Frame(c.x, c.y, float(ctx.g('casino_ang', 0.0)))
        body = F.rect(-20, 20, -11, 11)
        B.prism(body, 0, 15, '#efe6cf', f=0.5, g='casino', simp=0)
        B.hip(body.buffer(1.0, join_style=2), 15, 4.5, '#a87460', f=0.7, g='casino')
        B.prism(F.rect(-6, 6, -6, 6), 15, 23, '#efe6cf', f=0.8, g='casino', simp=0)
        B.hip(F.rect(-6.6, 6.6, -6.6, 6.6), 23, 3.0, '#a87460', f=0.9, g='casino')
        clear.append(body.buffer(3.0))
    B.clear_geoms = clear
    return B


@preset('firenze_piazzale')
def piazzale(ctx):
    """Terrazza del Poggi: piano lastricato, muraglioni verso valle, balaustra, David in bronzo sul basamento, loggia a monte.
    Quota 0 = piano della terrazza (il DEM e' spianato sotto da prep_firenze_terr)."""
    B = Builder(ctx)
    P = ctx.fp.simplify(1.0)
    lift = float(ctx.g('lift', 10.0))     # il piano sta sopra il DEM spianato: i muraglioni si vedono tutt'intorno
    _prism(B, P, -1.0, 0.7, '#77736b', 0.1, 'terrace')                        # asfalto
    for q in _band(P.buffer(-0.5, join_style=2), P.buffer(-9.0, join_style=2)):
        B.prism(q, 0.7, 0.85, '#b3a58c', f=0.15, g='terrace', simp=0)          # marciapiede
    xd, yd = ctx.g('david')
    _prism(B, Point(xd, yd).buffer(17, 4).intersection(P), 0.7, 0.9, '#b3a58c', 0.16, 'terrace')
    _prism(B, Point(xd, yd).buffer(12, 4).intersection(P), 0.9, 1.3, '#55693a', 0.17, 'terrace')   # aiuola
    for q in _band(P.buffer(2.5, join_style=2), P.buffer(-0.5, join_style=2)):
        B.prism(q, -34, 1.0, '#c2ab84', f=0.2, g='terrace', simp=0)            # muraglione
        B.prism(q, 1.0, 1.5, PALE, f=0.4, g='terrace', simp=0)
    ext = LineString(list(P.buffer(1.0, join_style=2).exterior.coords))
    n = int(ext.length / 3.2)
    for k in range(n):
        p = ext.interpolate((k + 0.5) / n, normalized=True)
        B.cyl(p.x, p.y, 0.6, 1.5, 3.6, PALE, f=0.5, g='terrace', seg=5)
    for q in _band(P.buffer(1.8, join_style=2), P.buffer(0.2, join_style=2)):
        B.prism(q, 3.6, 4.4, '#ded4bf', f=0.55, g='terrace', simp=0)                # corrimano
    for q in _band(P.buffer(3.2, join_style=2), P.buffer(2.4, join_style=2)):
        for z in (-9.0, -20.0): B.prism(q, z, z + 1.0, PALE, f=0.3, g='terrace', simp=0)
    # monumento: basamento a gradoni, quattro allegorie, David (scala 1,6 per leggerlo dall'alto)
    x, y = ctx.g('david')
    F = Frame(x, y, float(ctx.g('ang', 0.0)))
    for r, z0, z1 in ((8.0, 0.7, 2.0), (6.0, 2.0, 3.6)):
        B.prism(F.rect(-r, r, -r, r), z0, z1, '#b9b2a4', f=0.6, g='david', simp=0)
    B.prism(F.rect(-2.6, 2.6, -2.6, 2.6), 3.6, 11.0, PALE, f=0.7, g='david', simp=0)
    B.prism(F.rect(-3.1, 3.1, -3.1, 3.1), 11.0, 12.0, PALE, f=0.75, g='david', simp=0)
    for dx, dy in ((4.4, 0), (-4.4, 0), (0, 4.4), (0, -4.4)):
        px, py = F.at(dx, dy); B.dome(px, py, 1.7, 3.6, 2.6, BRONZE, f=0.8, g='david')
    for s in (-0.8, 0.8):
        B.beam(F.p3(0, s * 0.7, 12.0), F.p3(0, s * 0.45, 16.6), 0.9, 0.9, BRONZE, f=0.85, g='david')
    B.cyl(x, y, 1.15, 16.4, 19.8, BRONZE, f=0.9, g='david', seg=8)
    B.beam(F.p3(0, -1.2, 19.4), F.p3(0, -1.7, 16.2), 0.65, 0.65, BRONZE, f=0.92, g='david')
    B.beam(F.p3(0, 1.2, 19.2), F.p3(0.9, 1.5, 20.6), 0.65, 0.65, BRONZE, f=0.92, g='david')
    B.dome(x, y, 0.95, 20.1, 1.7, BRONZE, f=0.95, g='david')
    B.cyl(x, y, 0.95, 19.7, 20.2, BRONZE, f=0.93, g='david', seg=8)
    clear = [P.buffer(6.0)]
    lg = ctx.g('loggia')   # [x, y, ang]: loggia neoclassica a monte
    if lg:
        L = Frame(lg[0], lg[1], lg[2]); z = float(ctx.g('loggia_z', 8.0))
        for i_ in range(5):     # scalinata a gradoni verso la terrazza (niente zoccolo pieno)
            B.prism(L.rect(-22 + i_, 22 - i_, -9 + i_ * 0.5, 14 - i_ * 1.8), z - 10 + i_ * 2, z - 8 + i_ * 2, '#bfb39a' if i_ % 2 else '#a99d86', f=0.3, g='loggia', simp=0)
        B.prism(L.rect(-18, 18, -7, 1), z, z + 10, '#efe3c4', f=0.6, g='loggia', simp=0)
        for k in range(10):
            px, py = L.at(-17 + k * 34 / 9.0, 4.5)
            B.cyl(px, py, 0.8, z, z + 8.5, PALE, f=0.75, g='loggia', seg=8)
        B.prism(L.rect(-19, 19, -8, 6), z + 8.5, z + 11, PALE, f=0.85, g='loggia', simp=0)
        B.hip(L.rect(-19.5, 19.5, -8.5, 6.5), z + 11, 3.5, '#a87460', f=0.95, g='loggia')
        clear.append(L.rect(-24, 24, -10, 10))
    for q in B.parts:     # tutto sale di `lift`; il muraglione resta piantato nel terreno
        for k_ in ('z0', 'z1'):
            if k_ in q and not (k_ == 'z0' and q[k_] < -5): q[k_] = round(q[k_] + lift, 2)
        for k_ in ('p0', 'p1'):
            if k_ in q: q[k_] = [q[k_][0], q[k_][1], round(q[k_][2] + lift, 2)]
    B.clear_geoms = clear
    return B


@preset('firenze_ponte')
def ponte(ctx):
    """Ponte sull'Arno fra le due testate (line). Quota 0 = pelo del DEM sull'acqua (l'acqua sta a -1,5).
    params: w, zd (impalcato), spans [frazioni della luce], form stone|flat|slab|suspension|stayed, rise, hump, col."""
    B = Builder(ctx)
    (ax, ay), (bx, by) = ctx.line[0], ctx.line[-1]
    L = math.hypot(bx - ax, by - ay)
    F = Frame((ax + bx) / 2, (ay + by) / 2, math.degrees(math.atan2(by - ay, bx - ax)))
    hw = float(ctx.g('w', 12.0)) / 2; zd = float(ctx.g('zd', 9.0)); form = ctx.g('form', 'stone')
    c = ctx.g('col', '#c4ae86'); hump = float(ctx.g('hump', 0.0)); spans = ctx.g('spans', [1, 1, 1])
    pw = float(ctx.g('pier_w', 4.5))
    def deck_z(s): return zd + hump * max(0.0, 1.0 - (2 * s / L) ** 2)
    def box(s0, s1, t0, t1, z0, z1, col_, f, grp, top=None):
        B.prism(F.rect(s0, s1, t0, t1), z0, z1, col_, f=f, g=grp, top=top, simp=0)
    ns = max(8, int(L / 6))
    for k in range(ns):   # impalcato, parapetti e carreggiata a conci (seguono la gobba)
        a, b = -L / 2 - 3 + (L + 6) * k / ns, -L / 2 - 3 + (L + 6) * (k + 1) / ns
        z = deck_z((a + b) / 2)
        box(a, b, -hw, hw, z - 1.1, z, c, 0.55, 'deck', top='#b8ad97')     # marciapiedi
        box(a, b, -hw + 2.6, hw - 2.6, z, z + 0.15, '#56524c', 0.6, 'deck')   # carreggiata
        for sg in (-1, 1):
            box(a, b, *sorted((sg * hw, sg * (hw + 0.8))), z - 1.6, z + 1.3, '#8f8573', 0.8, 'deck', top='#e8e0cc')   # parapetto
    for k in range(int(L / 7) + 1):      # pilastrini del parapetto
        s_ = -L / 2 + L * k / max(1, int(L / 7))
        for sg in (-1, 1): box(s_ - 0.6, s_ + 0.6, *sorted((sg * (hw - 0.2), sg * (hw + 1.0))), deck_z(s_), deck_z(s_) + 2.3, '#e8e0cc', 0.85, 'deck')
    if form in ('stone', 'flat', 'slab'):
        tot = float(sum(spans)); n = len(spans); clear_w = L - pw * (n - 1); s = -L / 2; rise_k = float(ctx.g('rise', 0.75))
        for i, sp in enumerate(spans):
            w = clear_w * sp / tot; a, b = s, s + w
            top = deck_z((a + b) / 2) - 1.6
            if form == 'slab': spring, crown = top - 2.6, top - 0.9
            else: spring, crown = 0.2, min(top - 0.4, 0.2 + (top - 0.2) * (rise_k if form == 'stone' else 0.9))
            if form == 'flat': spring = max(0.2, crown - min(w * 0.2, float(ctx.g('flat_rise', 6.5))))
            m = 14
            for k in range(m):
                p, q = a + w * k / m, a + w * (k + 1) / m
                u = 2 * ((p + q) / 2 - a) / w - 1
                e = 2.2 if form == 'flat' else 2.0   # arco ribassato
                zz = spring + (crown - spring) * max(0.0, 1 - abs(u) ** e) ** 0.5
                box(p, q, -hw, hw, zz, deck_z((p + q) / 2) - 1.0, c, 0.3, 'arches', top='#6e604a')
                if form != 'slab':   # ghiera chiara dell'arco, sporge dalle due facce
                    for sg in (-1, 1): box(p, q, *sorted((sg * hw, sg * (hw + 0.6))), zz, zz + 1.3, '#eadfc6', 0.45, 'arches')
            s = b
            if i < n - 1:
                zp = deck_z(s + pw / 2) - 1.0
                box(s, s + pw, -hw, hw, -5, zp, c, 0.05, 'piers')
                for sg in (-1, 1):   # rostri a monte e a valle
                    out = hw + pw * (1.9 if form != 'slab' else 1.3); top_ = 0.3 + (zp - 0.3) * 0.6
                    B.prism(F.poly([(s - 0.8, sg * hw), (s + pw / 2, sg * out), (s + pw + 0.8, sg * hw)]), -5, top_, c, f=0.1, g='piers', simp=0)
                    B.prism(F.poly([(s - 1.0, sg * hw), (s + pw / 2, sg * (out + 0.5)), (s + pw + 1.0, sg * hw)]), top_, top_ + 0.9, '#eadfc6', f=0.12, g='piers', simp=0)
                    B.prism(F.poly([(s, sg * hw), (s + pw / 2, sg * (hw + pw * 0.9)), (s + pw, sg * hw)]), top_ + 0.9, zp, c, f=0.15, g='piers', simp=0)
                s += pw
        for sg in (-1, 1):     # spalle
            box(sg * L / 2 - 6, sg * L / 2 + 6, -hw - 3.0, hw + 3.0, -5, zd - 2.0, c, 0.05, 'piers', top='#eadfc6')
    if form == 'suspension':
        for sg in (-1, 1):
            s = sg * L * 0.30
            box(s - 2.5, s + 2.5, -hw - 1.5, hw + 1.5, -5, zd - 1.0, c, 0.05, 'piers')
            for t in (-hw, hw):
                box(s - 1.4, s + 1.4, t - 0.9, t + 0.9, zd, zd + 14, PALE, 0.3, 'piers')
            box(s - 1.6, s + 1.6, -hw - 1.2, hw + 1.2, zd + 14, zd + 15.6, PALE, 0.4, 'piers')
            box(sg * L / 2 - 4, sg * L / 2 + 4, -hw - 1.2, hw + 1.2, -5, zd - 1.0, c, 0.05, 'piers')
        for t in (-hw, hw):
            pts = []
            for k in range(25):
                s = -L / 2 + L * k / 24
                z = zd + 1.6 + 13.4 * ((s / (L * 0.30)) ** 2 if abs(s) <= L * 0.30 else 1 - (abs(s) - L * 0.30) / (L * 0.20))
                pts.append((s, z))
            for (s0, z0), (s1, z1) in zip(pts, pts[1:]):
                B.beam(F.p3(s0, t, z0), F.p3(s1, t, z1), 0.8, 0.8, DARK, f=0.7, g='deck')
                B.beam(F.p3(s0, t, zd), F.p3(s0, t, z0), 0.35, 0.35, DARK, f=0.8, g='deck')
    if form == 'stayed':
        zm = zd + float(ctx.g('mast', 48.0))
        for sg in (-1, 1):
            s = sg * L * 0.22
            box(s - 4, s + 4, -hw - 2, hw + 2, -5, zd - 1.0, '#9a9ca0', 0.05, 'piers')
            for t in (-hw - 1.0, hw + 1.0):
                B.beam(F.p3(s, t, -1), F.p3(s + sg * 9, t * 0.15, zm), 5.0, 5.0, '#8d939b', f=0.3, g='piers')
            top = (s + sg * 9, 0.0, zm)
            for k in range(1, 6):
                for d in (-1, 1):
                    se = s + d * k * L * 0.043
                    if abs(se) <= L / 2 + 2:
                        for t in (-hw, hw): B.beam(F.p3(*top), F.p3(se, t, zd), 1.0, 1.0, '#f2f0ea', f=0.7, g='deck')
        for k in range(1, 8):
            s = -L / 2 + L * k / 8
            box(s - 1.5, s + 1.5, -hw * 0.6, hw * 0.6, -5, zd - 1.0, '#9a9ca0', 0.1, 'piers')
    for x_, y_ in ctx.g('statues') or []:
        px, py = F.at(x_ * L / 2, y_ * hw)
        B.prism(F.rect(x_ * L / 2 - 1.3, x_ * L / 2 + 1.3, *sorted((y_ * hw - 1.3, y_ * hw + 1.3))), zd, zd + 3.0, PALE, f=0.85, g='deck', simp=0)
        B.cone(px, py, 0.9, 0.35, zd + 3.0, zd + 7.0, '#f4f1ea', f=0.95, g='deck', seg=6)
    B.clear_geoms = []
    return B


@preset('firenze_pescaia')
def pescaia(ctx):
    """Briglia di pietra di traverso all'Arno con la lama d'acqua bianca a valle (params.down: +1/-1)."""
    B = Builder(ctx)
    pts = ctx.line
    down = float(ctx.g('down', 1.0))
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        F = Frame((ax + bx) / 2, (ay + by) / 2, math.degrees(math.atan2(by - ay, bx - ax)))
        B.prism(F.rect(-L / 2, L / 2, -3.5, 3.5), -4, 0.5, '#a89878', f=0.3, g='weir', simp=0)
        B.prism(F.rect(-L / 2, L / 2, *sorted((down * 3.5, down * 9.0))), -4, -0.6, '#e9ecea', f=0.6, g='weir', simp=0)
        B.prism(F.rect(-L / 2, L / 2, *sorted((down * 9.0, down * 14.0))), -4, -1.2, '#b9c3b4', f=0.7, g='weir', simp=0)
    B.clear_geoms = []
    return B


@preset('firenze_porta')
def porta(ctx):
    """Porta San Niccolo' (torre di Arnolfo, non scapitozzata): fornice sui due lati, tre ordini di finestre ad arco,
    ballatoio su mensole e merli. u = verso del passaggio. Misure stimate [non verificate]."""
    from kit.presets_firenze import _arch
    B = Builder(ctx); F = ctx.F
    w, d, h = float(ctx.g('w', 13.0)), float(ctx.g('d', 11.0)), float(ctx.g('h', 42.0))
    c = ctx.g('c', '#b9996e')
    body = F.rect(-d / 2, d / 2, -w / 2, w / 2)
    B.prism(body.buffer(0.8, join_style=2), -6, 3.0, '#9c8566', f=0.0, g='found', simp=0)
    B.prism(body, 3.0, h, c, f=0.2, g='body', simp=0)
    for face in (0, 180):
        s = d / 2 * (1 if face == 0 else -1)
        _arch(B, F, s, 0, face, 0.0, 14.0, 6.5, 0.4, 'body', c=DARK, out=0.6)      # fornice
        for z in (17.0, 25.0, 33.0):
            for t in (-3.4, 3.4) if z < 33 else (-3.6, 0.0, 3.6):
                _arch(B, F, s, t, face, z, z + 5.5, 2.4, 0.5, 'body', c=DARK, out=0.5)
    for face, t in ((90, w / 2), (-90, -w / 2)):
        for z in (19.0, 29.0): _arch(B, F, 0, t, face, z, z + 4.5, 2.0, 0.55, 'body', c=DARK, out=0.5)
    for z in (15.5, 23.5, 31.5): B.prism(body.buffer(0.4, join_style=2), z, z + 0.7, '#d8c29a', f=0.6, g='body', simp=0)
    top = body.buffer(1.3, join_style=2)
    B.prism(top, h, h + 2.6, '#a98c64', f=0.8, g='roof', simp=0)
    for k in range(5):     # merli sui quattro lati
        u = -d / 2 - 1.3 + 0.9 + (d + 2.6 - 1.8) * k / 4; v = -w / 2 - 1.3 + 0.9 + (w + 2.6 - 1.8) * k / 4
        for s in (-d / 2 - 0.5, d / 2 + 0.5): B.prism(F.rect(s - 0.7, s + 0.7, v - 0.8, v + 0.8), h + 2.6, h + 5.0, c, f=0.9, g='roof', simp=0)
        for t in (-w / 2 - 0.5, w / 2 + 0.5): B.prism(F.rect(u - 0.8, u + 0.8, t - 0.7, t + 0.7), h + 2.6, h + 5.0, c, f=0.9, g='roof', simp=0)
    B.hip(body.buffer(-1.0, join_style=2), h + 2.6, 4.0, '#a87460', f=0.95, g='roof')
    B.clear_geoms = [top.buffer(3.0)]
    return B
