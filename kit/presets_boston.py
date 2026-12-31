"""Monumenti di Boston su misura (opt-in: kind 'boston_*'). Piante dalle impronte MassGIS (data_boston_src), metri.
'at' = centro della torre (chiesa, Custom House) o centro del parco (Fenway). Quote stimate dalle fonti e dalle foto [non verificate].
Fonti: Old North Church (1723; guglia 1740, caduta 1804, rifatta 1806, caduta 1954, rifatta 1955; 191 ft poi 175 ft);
Custom House (1837-1847, torre 1913-1915, 151 m); Fenway Park (1912, ricostruito 1934, muro verde 1947, posti sul muro 2003)."""
import math
from shapely.geometry import Polygon
from shapely.ops import unary_union
from kit.landmarks_kit import Builder, preset, npoly

BRICK, BRICK2, TRIM, WHITE, SLATE, DARK = '#a5634c', '#96573f', '#d9d1bd', '#e6e2d6', '#5d626a', '#2f2b27'
GRANITE, GRANITE2, COPPER, GOLD = '#c9c2b2', '#b7b0a1', '#8d9a8c', '#c9a44c'


def _arched(B, F, s, t, face, z0, z1, w, f, g, c=DARK, frame=TRIM):
    """Finestra a tutto sesto su una parete con normale 'face' (gradi nel riferimento): cornice chiara + vetro scuro."""
    a = math.radians(face); ds, dt = math.cos(a), math.sin(a)
    for wk, col_, out, dz in ((w + 0.5, frame, 0.18, 0.25), (w, c, 0.3, 0.0)):
        r = wk / 2; zs = max(z0, z1 + dz - r)
        cuts = [(z0 - dz, zs, r)] + [(zs + (z1 + dz - zs) * i / 4, zs + (z1 + dz - zs) * (i + 1) / 4, r * math.sqrt(1 - ((i + 0.5) / 4) ** 2)) for i in range(4)]
        for za, zb, hw in cuts:
            B.prism(F.poly([(s - dt * hw - ds * 0.2, t + ds * hw - dt * 0.2), (s + dt * hw - ds * 0.2, t - ds * hw - dt * 0.2),
                            (s + dt * hw + ds * out, t - ds * hw + dt * out), (s - dt * hw + ds * out, t + ds * hw + dt * out)]),
                    za, zb, col_, f=f, g=g, simp=0)


def _box(B, F, s0, s1, t0, t1, z0, z1, c, f, g, top=None):
    B.prism(F.rect(s0, s1, t0, t1), z0, z1, c, f=f, g=g, top=top, simp=0)


def _oct(B, F, s, t, r, z0, z1, c, f, g):
    B.prism(F.ngon(s, t, r, 8, 22.5), z0, z1, c, f=f, g=g, simp=0)


def _cone(B, F, s, t, r0, r1, z0, z1, c, f, g, seg=8):
    x, y = F.at(s, t)
    p = B.cone(x, y, r0, r1, z0, z1, c, f=f, g=g, seg=seg)
    if p: p['phase'] = round(math.radians(F.ang + 22.5), 4)


@preset('boston_old_north')
def boston_old_north(ctx):
    B, F = Builder(ctx), ctx.F
    # navata in mattoni (gruppo 'church'): due ordini di finestre ad arco, tetto a falde, abside
    s0, s1, hw, h = 4.0, 25.0, 7.8, 13.0
    _box(B, F, s0, s1, -hw - .25, hw + .25, 0, 1.0, GRANITE2, 0.0, 'church')
    for i in range(10): _box(B, F, s0, s1, -hw, hw, 1.0 + i * 1.2, 2.2 + i * 1.2, BRICK if i % 2 else BRICK2, 0.02 + i * 0.05, 'church')
    for k in range(5):
        s = s0 + 2.4 + k * 4.0
        for side, face in ((hw, 90), (-hw, -90)):
            _arched(B, F, s, side, face, 2.2, 5.4, 1.5, 0.3, 'church')
            _arched(B, F, s, side, face, 7.0, 11.6, 1.5, 0.45, 'church')
    _box(B, F, s0 - .2, s1 + .3, -hw - .4, hw + .4, h, h + .6, TRIM, 0.55, 'church')
    B.gable(F, s0, s1, -hw - .3, hw + .3, h + .6, 5.2, BRICK, SLATE, f=0.65, g='church')
    _box(B, F, s1, s1 + 2.4, -3.4, 3.4, 0, 10.0, BRICK2, 0.7, 'church', top=SLATE)
    for t in (-1.7, 1.7): _arched(B, F, s1 + 2.4, t, 0, 4.0, 8.4, 1.3, 0.75, 'church')
    # torre in mattoni (gruppo 'tower')
    for i in range(18): _box(B, F, -4.0, 4.0, -4.0, 4.0, i * 1.5, (i + 1) * 1.5, BRICK if i % 3 else BRICK2, i / 20, 'tower')
    for z in (9.0, 18.0, 27.0): _box(B, F, -4.35, 4.35, -4.35, 4.35, z - .25, z + .35, TRIM, z / 30, 'tower')
    _arched(B, F, -4.0, 0, 180, 0.3, 4.6, 2.2, 0.2, 'tower', c='#4a3527')   # portale su Salem Street
    for face, s, t in ((180, -4.0, 0), (90, 0, 4.0), (-90, 0, -4.0)):
        _arched(B, F, s, t, face, 11.0, 15.4, 1.6, 0.6, 'tower'); _arched(B, F, s, t, face, 20.0, 24.6, 1.6, 0.85, 'tower')
    # tre guglie di legno bianco: 1740 (piu' alta), 1806, 1955
    for g, k in (('spire1', 1.0), ('spire2', 0.86), ('spire3', 0.855)):
        z = 27.35
        def up(dz): return 27.35 + dz * k
        _box(B, F, -3.4, 3.4, -3.4, 3.4, z, up(1.2), WHITE, 0.0, g)
        _box(B, F, -2.9, 2.9, -2.9, 2.9, up(1.2), up(6.6), WHITE, 0.15, g)
        for face, s, t in ((180, -2.9, 0), (0, 2.9, 0), (90, 0, 2.9), (-90, 0, -2.9)): _arched(B, F, s, t, face, up(2.0), up(5.6), 1.9, 0.18, g, frame=WHITE)
        for sx in (-3.1, 3.1):
            for sy in (-3.1, 3.1): _cone(B, F, sx, sy, .35, .05, up(6.6), up(9.0), WHITE, 0.22, g, seg=6)
        _box(B, F, -3.3, 3.3, -3.3, 3.3, up(6.6), up(7.2), TRIM, 0.25, g)
        _oct(B, F, 0, 0, 2.45, up(7.2), up(12.2), WHITE, 0.4, g)
        for a in range(0, 360, 90): _arched(B, F, 2.26 * math.cos(math.radians(a)), 2.26 * math.sin(math.radians(a)), a, up(8.0), up(11.0), 1.0, 0.42, g, frame=WHITE)
        _oct(B, F, 0, 0, 2.75, up(12.2), up(12.8), TRIM, 0.5, g)
        _oct(B, F, 0, 0, 1.75, up(12.8), up(16.8), WHITE, 0.6, g)
        for a in range(0, 360, 90): _arched(B, F, 1.62 * math.cos(math.radians(a)), 1.62 * math.sin(math.radians(a)), a, up(13.4), up(15.8), 0.7, 0.62, g, frame=WHITE)
        _oct(B, F, 0, 0, 2.0, up(16.8), up(17.4), TRIM, 0.68, g)
        _cone(B, F, 0, 0, 1.5, 0.3, up(17.4), up(28.5), WHITE, 0.82, g)
        _cone(B, F, 0, 0, 0.3, 0.08, up(28.5), up(30.6), GOLD, 0.92, g)
        _box(B, F, -.9, .9, -.08, .08, up(29.9), up(30.25), GOLD, 0.95, g)   # banderuola di Shem Drowne
    return B


@preset('boston_custom_house')
def boston_custom_house(ctx):
    B, F = Builder(ctx), ctx.F
    # tempio greco 1837-1847: basamento a croce, colonne doriche, trabeazione, frontoni, cupola bassa
    AX, AY, BX, BY = 17.0, 13.5, 11.5, 22.0   # braccio lungo v (nord-sud) e braccio lungo u
    def cross(z0, z1, grow, c, f, g):
        B.prism(unary_union([F.rect(-AX - grow, AX + grow, -AY - grow, AY + grow), F.rect(-BX - grow, BX + grow, -BY - grow, BY + grow)]), z0, z1, c, f=f, g=g, simp=0)
    cross(0.0, 1.2, 1.6, GRANITE2, 0.0, 'base')
    for i in range(5): cross(1.2 + i * .9, 2.1 + i * .9, 0.6, GRANITE, 0.04 + i * .03, 'base')
    cross(5.7, 16.7, -1.2, GRANITE2, 0.3, 'base')
    cols = [(x, s * (BY - .2)) for s in (-1, 1) for x in (-10.0, -6.0, -2.0, 2.0, 6.0, 10.0)]
    cols += [(s * (AX - .2), y) for s in (-1, 1) for y in (-12.0, -7.2, -2.4, 2.4, 7.2, 12.0)]
    cols += [(sx * 14.0, sy * (AY - .2)) for sx in (-1, 1) for sy in (-1, 1)]
    for n, (x, y) in enumerate(cols):
        cx, cy = F.at(x, y)
        B.cyl(cx, cy, .85, 5.7, 15.6, GRANITE, f=0.35 + 0.25 * n / len(cols), g='base', seg=10)
        _box(B, F, x - 1.05, x + 1.05, y - 1.05, y + 1.05, 15.6, 16.2, GRANITE, 0.62, 'base')
    cross(16.2, 18.8, 0.5, GRANITE, 0.68, 'base'); cross(18.8, 19.5, 1.0, GRANITE2, 0.72, 'base')
    for s in (-1, 1):
        B.gable(F, -BX - .6, BX + .6, s * BY - (3.0 if s > 0 else -0.4), s * BY + (0.4 if s > 0 else 3.0), 19.5, 3.6, GRANITE, GRANITE2, f=0.8, g='base', along='v')
    cross(19.5, 21.0, -3.0, GRANITE2, 0.78, 'base')
    x0, y0 = F.at(0, 0)
    B.cyl(x0, y0, 9.5, 21.0, 24.5, GRANITE, f=0.86, g='dome37', seg=24)
    B.dome(x0, y0, 9.5, 24.5, 6.0, COPPER, f=0.94, g='dome37')
    # torre del 1913-1915: fusto a fasce, finestre a colonne, orologio, coronamento a colonne, piramide
    w = 8.6
    _box(B, F, -w - .5, w + .5, -w - .5, w + .5, 21.0, 27.0, GRANITE, 0.0, 'tower')
    n = 24; zb, zt = 27.0, 106.0
    for i in range(n):
        za, zz = zb + (zt - zb) * i / n, zb + (zt - zb) * (i + 1) / n
        f = 0.05 + 0.6 * i / n
        _box(B, F, -w, w, -w, w, za, zz, GRANITE, f, 'tower')
        for k in (-5.4, -1.8, 1.8, 5.4):
            for s in (-1, 1):
                _box(B, F, k - .8, k + .8, s * w - .12, s * w + .12, za + .7, zz - .5, DARK, f, 'tower')
                _box(B, F, s * w - .12, s * w + .12, k - .8, k + .8, za + .7, zz - .5, DARK, f, 'tower')
    _box(B, F, -w - 1.0, w + 1.0, -w - 1.0, w + 1.0, 106.0, 108.0, GRANITE2, 0.68, 'tower')
    _box(B, F, -w + .4, w - .4, -w + .4, w - .4, 108.0, 118.0, GRANITE, 0.72, 'tower')
    for a in (0, 90, 180, 270):   # orologi
        ds, dt = math.cos(math.radians(a)), math.sin(math.radians(a))
        for r, c, out in ((3.6, DARK, .25), (3.1, WHITE, .4)):
            for i in range(8):
                za, zz = 113.0 - r + 2 * r * i / 8, 113.0 - r + 2 * r * (i + 1) / 8
                hw = math.sqrt(max(.05, r * r - ((za + zz) / 2 - 113.0) ** 2))
                e = w - .4
                B.prism(F.poly([(ds * e - dt * hw, dt * e + ds * hw), (ds * e + dt * hw, dt * e - ds * hw),
                                (ds * (e + out) + dt * hw, dt * (e + out) - ds * hw), (ds * (e + out) - dt * hw, dt * (e + out) + ds * hw)]),
                        za, zz, c, f=0.76, g='tower', simp=0)
    _box(B, F, -w - .7, w + .7, -w - .7, w + .7, 118.0, 119.6, GRANITE2, 0.78, 'tower')
    _box(B, F, -6.2, 6.2, -6.2, 6.2, 119.6, 130.0, GRANITE2, 0.82, 'tower')
    for k in (-6.3, -3.2, 0.0, 3.2, 6.3):
        for s in (-1, 1):
            for px, py in ((k, s * 7.2), (s * 7.2, k)):
                cx, cy = F.at(px, py); B.cyl(cx, cy, .55, 119.6, 130.0, GRANITE, f=0.84, g='tower', seg=8)
    _box(B, F, -8.0, 8.0, -8.0, 8.0, 130.0, 132.2, GRANITE, 0.88, 'tower')
    _box(B, F, -6.6, 6.6, -6.6, 6.6, 132.2, 135.0, GRANITE, 0.9, 'tower')
    B.hip(F.rect(-6.6, 6.6, -6.6, 6.6), 135.0, 12.0, '#8f8a7e', 0.95, 'tower')
    B.cyl(x0, y0, .9, 146.0, 151.0, GOLD, f=1.0, g='tower', seg=8)
    return B


# Fenway: pixel del disegno delle impronte -> metri rispetto a 'at' (s = est, t = nord)
def _px(pts): return [((x - 550) / 4.0, (450 - y) / 4.0) for x, y in pts]


FIELD = _px([(362, 225), (362, 372), (322, 428), (310, 423), (303, 515), (313, 518), (304, 600), (313, 630), (341, 655), (368, 665),
             (454, 658), (523, 658), (553, 640), (661, 599), (735, 596), (809, 569), (828, 545), (829, 516), (890, 495), (853, 499),
             (785, 328), (793, 313), (638, 225)])
STANDS = {'first': _px([(345, 832), (357, 740), (404, 744), (485, 734), (599, 717), (862, 623), (938, 675), (580, 805), (507, 815)]),
          'third': _px([(116, 397), (239, 241), (267, 264), (305, 218), (355, 265), (258, 389), (240, 425), (232, 618), (140, 632), (146, 535), (158, 397)]),
          'corner': _px([(137, 632), (232, 618), (255, 676), (298, 719), (357, 740), (345, 832), (213, 842), (148, 645)]),
          'right': _px([(862, 623), (890, 495), (977, 464), (1002, 536), (938, 675)])}
BLEACH = _px([(638, 225), (919, 225), (996, 442), (853, 499), (785, 328), (793, 313)])
INNER = _px([(362, 372), (322, 428), (310, 423), (303, 515), (313, 518), (304, 600), (313, 630), (341, 655), (368, 665), (454, 658),
             (523, 658), (553, 640), (661, 599), (735, 596), (809, 569), (828, 545), (829, 516), (890, 495), (862, 623), (599, 717),
             (485, 734), (404, 744), (357, 740), (298, 719), (255, 676), (232, 618), (240, 425), (258, 389)])


def _poly(F, pts): return Polygon([F.at(s, t) for s, t in pts]).buffer(0)


def _parts_of(g):
    return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > 4]


def _rake(B, F, poly, field, g, f0, zbase, step, depth, seat, riser, nmax=9):
    """Gradoni: anelli a distanza crescente dal campo, sempre piu' alti."""
    for k in range(nmax):
        ring_ = field.buffer((k + 1) * depth, join_style=2).difference(field.buffer(k * depth, join_style=2))
        if k == nmax - 1: ring_ = poly.difference(field.buffer(k * depth, join_style=2))
        for p in _parts_of(poly.intersection(ring_)):
            B.prism(p, 0.0, zbase + k * step, riser, f=f0 + 0.03 * k, g=g, top=seat[k % len(seat)], simp=0.1)


@preset('boston_fenway')
def boston_fenway(ctx):
    B, F = Builder(ctx), ctx.F
    field = _poly(F, FIELD)
    B.prism(field, 0.0, 0.25, '#7d9457', f=0.0, g='field', simp=0.1)
    # prato a fasce, terra battuta, diamante (casa base a sud-ovest; prima linea verso est, terza verso nord)
    hs, ht = -44.5, -37.5
    for k in range(-9, 16, 2):
        for p in _parts_of(field.intersection(F.rect(hs + k * 8.0, hs + (k + 1) * 8.0, -80, 70))):
            B.prism(p, 0.25, 0.28, '#89a061', f=0.02, g='field', simp=0.1)
    inf = F.ell(hs, ht, 40.0, 40.0, 40).intersection(F.rect(hs - 6, hs + 60, ht - 6, ht + 60)).intersection(field)
    for p in _parts_of(inf): B.prism(p, 0.28, 0.34, '#ab8660', f=0.04, g='field', simp=0.1)
    B.prism(F.rect(hs + 2.5, hs + 24.9, ht + 2.5, ht + 24.9), 0.34, 0.38, '#7d9457', f=0.05, g='field', simp=0)
    B.prism(F.ell(hs + 13.4, ht + 13.4, 2.8, 2.8, 16), 0.38, 0.6, '#ab8660', f=0.06, g='field', simp=0)
    for s, t in ((hs, ht), (hs + 27.4, ht), (hs + 27.4, ht + 27.4), (hs, ht + 27.4)):
        B.prism(F.rect(s - .7, s + .7, t - .7, t + .7), 0.34, 0.55, '#e8e4da', f=0.07, g='field', simp=0)
    for a, b in (((hs, ht), (hs + 92, ht)), ((hs, ht), (hs, ht + 93))):
        B.beam((*F.at(*a), 0.45), (*F.at(*b), 0.45), 0.5, 0.15, '#e8e4da', f=0.07, g='field', noshadow=True)
    # 1912: tribuna coperta di legno e gradinate scoperte basse
    for key in ('first', 'third', 'corner'):
        P = _poly(F, STANDS[key])
        _rake(B, F, P, field, 'wood', 0.1, 1.2, 0.8, 2.6, ['#8c7152', '#7d6449'], '#6f5942', nmax=6)
    for i, key in enumerate(('first', 'third', 'corner')):
        P = _poly(F, STANDS[key])
        roof = P.difference(field.buffer(9.0, join_style=2)).intersection(field.buffer(20.0, join_style=2))
        for p in _parts_of(roof):
            B.prism(p, 9.4, 10.2, '#4f5a50', f=0.75 + i * .05, g='wood', simp=0.3)
            for j in range(int(p.exterior.length // 9)):
                q = p.exterior.interpolate(j * 9.0)
                B.cyl(q.x, q.y, .22, 0.0, 9.4, '#6f5942', f=0.7, g='wood', seg=5)
    P = _poly(F, BLEACH)
    _rake(B, F, P, field, 'wood', 0.3, 0.6, 0.45, 4.0, ['#8c7152', '#7d6449'], '#6f5942', nmax=6)
    # 1934: tribune in cemento e acciaio, sedili verdi, copertura, gradinate, campo destro
    for n, key in enumerate(('first', 'third', 'corner', 'right')):
        P = _poly(F, STANDS[key])
        _rake(B, F, P, field, 'concrete', 0.05 + n * .12, 1.4, 1.15, 2.6, ['#3f5a4d', '#46624f'], '#9d998e', nmax=8)
        roof = P.difference(field.buffer(13.0, join_style=2))
        if key != 'right':
            for p in _parts_of(roof):
                B.prism(p, 13.6, 14.6, '#3b4a42', f=0.75 + n * .05, g='concrete', simp=0.3)
                for j in range(int(p.exterior.length // 8)):
                    q = p.exterior.interpolate(j * 8.0)
                    B.cyl(q.x, q.y, .28, 0.0, 13.6, '#3b4a42', f=0.7, g='concrete', seg=6)
    P = _poly(F, BLEACH)
    _rake(B, F, P, field, 'concrete', 0.4, 1.4, 0.85, 3.6, ['#4a665a', '#53705f'], '#9d998e', nmax=10)
    # muro esterno di mattoni verso la strada (1912, resta)
    hull = unary_union([_poly(F, v) for v in STANDS.values()] + [P])
    for p in _parts_of(hull.difference(hull.buffer(-1.6, join_style=2)).difference(field.buffer(14.0, join_style=2))):
        B.prism(p, 0.0, 9.0, '#9c5f48', f=0.55, g='facade', simp=0.3)
    # sala stampa / tribune dietro casa base
    for p in _parts_of(_poly(F, STANDS['corner']).difference(field.buffer(24.0, join_style=2))):
        B.prism(p, 14.6, 22.0, '#55665c', f=0.6, g='press', simp=0.5)
        B.prism(p, 17.0, 19.4, '#2f3a3d', f=0.7, g='press', simp=0.5)
    # muro di sinistra: 1912 legno basso, 1934 37 piedi con la pubblicita', 1947 verde; posti sopra nel 2003
    x0, x1, t = -47.0, 22.0, 56.6
    for g, h, c in (('wall12', 6.5, '#7a664c'), ('wall34', 11.3, '#b9ab8d'), ('wall47', 11.3, '#3d6a4c')):
        for i in range(12):
            a, b = x0 + (x1 - x0) * i / 12, x0 + (x1 - x0) * (i + 1) / 12
            _box(B, F, a, b, t - .6, t + .9, 0.0, h, c, i / 14, g)
        if g == 'wall34':
            for i in range(7):
                a = x0 + 2 + i * 9.8
                _box(B, F, a, a + 7.5, t - .8, t - .6, 2.5, 8.5, ['#9a4a38', '#3e5576', '#d8d2c0', '#c29b45'][i % 4], 0.9, g)
        if g == 'wall47':
            _box(B, F, x0 + 24, x0 + 40, t - .8, t - .6, 0.6, 5.0, '#2c4a37', 0.9, g)   # tabellone manuale
            for i in range(8):
                for j in range(3): _box(B, F, x0 + 25 + i * 1.85, x0 + 26.1 + i * 1.85, t - .95, t - .8, 1.0 + j * 1.3, 1.9 + j * 1.3, '#d8d2c0', 0.93, g)
    for k in range(3):
        _box(B, F, x0, x1, t + .9 + k * 1.3, t + 2.2 + k * 1.3, 11.3, 11.9 + k * .9, '#3d6a4c', k / 3, 'monster', top='#9a4a38')
    _box(B, F, x0, x1, t - .7, t - .4, 11.3, 12.2, '#3d6a4c', 0.9, 'monster')
    # torri faro (1947)
    for n, (s, tt) in enumerate(((-66.0, -60.0), (-74.0, 18.0), (30.0, -58.0), (84.0, -38.0), (100.0, 40.0))):
        for dx in (-1.6, 1.6):
            B.beam((*F.at(s + dx, tt), 0.0), (*F.at(s + dx * .5, tt), 38.0), .5, .5, '#4b5150', f=n / 6, g='lights')
        for z in (10.0, 20.0, 30.0): B.beam((*F.at(s - 1.2, tt), z), (*F.at(s + 1.2, tt), z), .3, .3, '#4b5150', f=n / 6, g='lights')
        _box(B, F, s - 4.0, s + 4.0, tt - .5, tt + .5, 38.0, 42.0, '#4b5150', 0.85, 'lights')
        for i in range(5):
            for j in range(2): _box(B, F, s - 3.5 + i * 1.5, s - 2.6 + i * 1.5, tt - .7, tt + .7, 38.6 + j * 1.6, 39.6 + j * 1.6, '#e9e4cf', 0.95, 'lights')
    return B


# State House: pixel del disegno delle impronte (3 px/m, cupola in 412,590) -> metri rispetto a 'at' = centro cupola
def _sh(pts): return [((x - 412) / 3.0, (590 - y) / 3.0) for x, y in pts]


SH_BULFINCH = _sh([(328, 571), (492, 539), (503, 598), (463, 608), (466, 622), (376, 640), (372, 626), (338, 634)])
SH_REAR = _sh([(258, 236), (292, 229), (290, 213), (377, 196), (381, 211), (417, 204), (443, 355), (452, 353), (470, 440), (461, 442), (476, 505), (492, 539), (328, 571), (311, 472), (292, 476), (268, 438), (266, 420), (282, 390)])
SH_WEST = _sh([(188, 542), (240, 531), (246, 547), (316, 533), (338, 634), (328, 586), (255, 601), (272, 685), (218, 695)])
SH_EAST = _sh([(487, 557), (556, 543), (547, 470), (600, 459), (631, 612), (578, 623), (561, 543), (497, 603)])


@preset('boston_state_house')
def boston_state_house(ctx):
    B, F = Builder(ctx), ctx.F
    R = type(F)(F.cx, F.cy, 11.5)   # assi della facciata Bulfinch: u verso est lungo la strada, v verso nord

    def mass(pts, h, c, g, roof, f0):
        p = _poly(F, pts)
        for part in _parts_of(p):
            for i in range(5):
                B.prism(part, h * i / 5, h * (i + 1) / 5, c, f=f0 + i * .05, g=g, simp=0.2)
            B.prism(part.buffer(0.5, join_style=2), h, h + .7, TRIM, f=f0 + .3, g=g, simp=0.3)
            inner = part.buffer(-1.2, join_style=2)
            for r_ in _parts_of(inner): B.prism(r_, h + .7, h + 1.8, roof, f=f0 + .35, g=g, simp=0.5)
            q = part.exterior
            for j in range(int(q.length // 4.5)):
                a, b = q.interpolate(j * 4.5 + 2.2), q.interpolate(j * 4.5 + 3.4)
                for z in (2.0, 7.5, 12.5):
                    if z + 3 < h: B.beam((a.x, a.y, z + 1.4), (b.x, b.y, z + 1.4), .35, 2.6, '#4c4a48', f=f0 + .2, g=g, noshadow=True)
    mass(SH_BULFINCH, 17.0, BRICK, 'bulfinch', SLATE, 0.0)
    mass(SH_REAR, 19.0, '#c9b07f', 'rear1895', SLATE, 0.0)
    mass(SH_WEST, 19.0, '#d8d4c8', 'wings1917', SLATE, 0.0)
    mass(SH_EAST, 19.0, '#d8d4c8', 'wings1917', SLATE, 0.2)
    # portico sul lato sud (arcata, colonne, attico, frontone)
    x0 = -1.5   # la cupola e' quasi al centro della facciata
    front = -14.0
    for k in range(8):
        s = x0 - 12.25 + k * 3.5
        _box(B, R, s - .55, s + .55, front - 1.2, front + 1.0, 0.0, 6.4, BRICK2, 0.3, 'bulfinch')
    _box(B, R, x0 - 13.3, x0 + 13.3, front - 1.6, front + 1.2, 6.4, 7.6, TRIM, 0.4, 'bulfinch')
    for k in range(12):
        s = x0 - 12.2 + k * 2.22
        cx, cy = R.at(s, front - .9)
        B.cyl(cx, cy, .45, 7.6, 15.2, WHITE, f=0.45 + k * .01, g='bulfinch', seg=10)
    _box(B, R, x0 - 13.3, x0 + 13.3, front - 1.6, front + 1.2, 15.2, 16.6, WHITE, 0.6, 'bulfinch')
    _box(B, R, x0 - 9.5, x0 + 9.5, front - .6, -6.0, 16.6, 22.0, WHITE, 0.65, 'bulfinch')
    for k in range(5): _box(B, R, x0 - 7.0 + k * 3.2, x0 - 5.6 + k * 3.2, front - .75, front - .6, 18.0, 20.6, DARK, 0.68, 'bulfinch')
    B.gable(R, x0 - 10.0, x0 + 10.0, front - 1.0, -5.0, 22.0, 4.0, WHITE, SLATE, f=0.75, g='bulfinch', along='v')
    x, y = F.at(0, 0)
    B.cyl(x, y, 8.6, 17.0, 27.0, WHITE, f=0.8, g='bulfinch', seg=24)
    for k in range(16):
        a = 2 * math.pi * k / 16
        _box(B, F, 8.55 * math.cos(a) - .4, 8.55 * math.cos(a) + .4, 8.55 * math.sin(a) - .4, 8.55 * math.sin(a) + .4, 22.5, 25.5, DARK, 0.82, 'bulfinch')
    B.cyl(x, y, 9.1, 27.0, 28.0, TRIM, f=0.84, g='bulfinch', seg=24)
    # cupola: legno 1798, rame 1802, dorata 1874; poi lanterna e pigna
    for g, c in (('dome_wood', '#77685a'), ('dome_copper', '#8f8f86'), ('dome_gold', '#c9a95a')):
        B.dome(x, y, 8.6, 28.0, 9.0, c, f=0.5, g=g)
    B.cyl(x, y, 2.4, 36.6, 40.6, WHITE, f=0.9, g='lantern', seg=10)
    for k in range(8):
        a = 2 * math.pi * k / 8
        _box(B, F, 2.4 * math.cos(a) - .22, 2.4 * math.cos(a) + .22, 2.4 * math.sin(a) - .22, 2.4 * math.sin(a) + .22, 37.4, 39.8, DARK, 0.92, 'lantern')
    B.dome(x, y, 2.6, 40.6, 2.0, '#c9a95a', f=0.95, g='lantern')
    B.cone(x, y, 0.8, 0.15, 42.6, 44.8, '#c9a95a', f=1.0, g='lantern', seg=8)
    return B
