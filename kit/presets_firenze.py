"""Monumenti di Firenze su misura (opt-in: kind 'firenze_*'; nessun'altra citta' li usa).

Riferimento di ogni preset: 'at' = origine, params.ang = asse u (gradi da est). Misure in metri, piante dalle impronte OSM.
Fonti misure: Wikipedia (Florence Cathedral: l 153, w 90 al transetto, h 114,5; cupola 45,5 m interni;
Giotto's Campanile: 84,7 m, lato 14,45; Palazzo Vecchio: torre 94 m; Ponte Vecchio, Santa Croce, Santa Maria Novella,
San Lorenzo, Florence Baptistery). Le quote intermedie sono stimate dalle foto [non verificate]."""
import math
from shapely.geometry import Polygon
from kit.landmarks_kit import Builder, preset, npoly

WHITE, GREEN, PINK = '#e4e0d2', '#4f6656', '#c08a7a'
TILE, TILE2, BRICK, RIB = '#a87460', '#9b6c5a', '#b4715a', '#f2eee2'
BROWN, BROWN2 = '#a2845c', '#8a6e4c'       # pietraforte
ROUGH, SIDE = '#b59873', '#b98f68'
DARK, GOLD = '#3b3630', '#d8a640'


def _octa(F, s, t, r, a0=22.5):
    """Ottagono di raggio r (ai vertici) con facce perpendicolari agli assi u, v."""
    return F.ngon(s, t, r, 8, a0)


def _frustum(B, F, s, t, r0, r1, z0, z1, c, f, g, seg=8, a0=22.5):
    x, y = F.at(s, t)
    p = B.cone(x, y, r0, r1, z0, z1, c, f=f, g=g, seg=seg)
    if p: p['phase'] = round(math.radians(F.ang + a0), 4)


def _box(B, F, s0, s1, t0, t1, z0, z1, c, f, g, top=None):
    B.prism(F.rect(s0, s1, t0, t1), z0, z1, c, f=f, g=g, top=top, simp=0)


def _disc(B, F, s, t, face, z, r, c, f, g, out=0.35, n=5):
    """Disco verticale (oculo/rosone) su una parete: fette orizzontali. face = direzione della normale (gradi nel riferimento)."""
    a = math.radians(face); ds, dt = math.cos(a), math.sin(a)
    for i in range(n):
        za, zb = z - r + 2 * r * i / n, z - r + 2 * r * (i + 1) / n
        w = math.sqrt(max(0.05, r * r - ((za + zb) / 2 - z) ** 2))
        B.prism(F.poly([(s - dt * w - ds * 0.2, t + ds * w - dt * 0.2), (s + dt * w - ds * 0.2, t - ds * w - dt * 0.2),
                        (s + dt * w + ds * out, t - ds * w + dt * out), (s - dt * w + ds * out, t + ds * w + dt * out)]), za, zb, c, f=f, g=g, simp=0)


def _arch(B, F, s, t, face, z0, z1, w, f, g, c=DARK, out=0.3):
    """Finestra/portale a sesto acuto su una parete (rettangolo + 2 fette a restringere)."""
    a = math.radians(face); ds, dt = math.cos(a), math.sin(a)
    h = min(w * 0.9, (z1 - z0) * 0.4)
    for za, zb, k in ((z0, z1 - h, 1.0), (z1 - h, z1 - h * 0.45, 0.75), (z1 - h * 0.45, z1, 0.35)):
        hw = w * k / 2
        B.prism(F.poly([(s - dt * hw - ds * 0.2, t + ds * hw - dt * 0.2), (s + dt * hw - ds * 0.2, t - ds * hw - dt * 0.2),
                        (s + dt * hw + ds * out, t - ds * hw + dt * out), (s - dt * hw + ds * out, t + ds * hw + dt * out)]), za, zb, c, f=f, g=g, simp=0)


def _rarch(B, F, s, t, face, z0, z1, w, f, g, c=DARK, out=0.3):
    """Finestra/portale a tutto sesto (rettangolo + semicerchio a fette)."""
    a = math.radians(face); ds, dt = math.cos(a), math.sin(a); r = w / 2; zs = max(z0 + 0.1, z1 - r)
    cuts = [(z0, zs, r)] + [(zs + (z1 - zs) * i / 5, zs + (z1 - zs) * (i + 1) / 5, r * math.sqrt(1 - ((i + 0.5) / 5) ** 2)) for i in range(5)]
    for za, zb, hw in cuts:
        B.prism(F.poly([(s - dt * hw - ds * 0.2, t + ds * hw - dt * 0.2), (s + dt * hw - ds * 0.2, t - ds * hw - dt * 0.2),
                        (s + dt * hw + ds * out, t - ds * hw + dt * out), (s - dt * hw + ds * out, t + ds * hw + dt * out)]), za, zb, c, f=f, g=g, simp=0)


def _bifora(B, F, s, t, face, z0, z1, w, f, g):
    """Bifora: ghiera chiara a tutto sesto, due luci ad arco e colonnina."""
    a = math.radians(face); ds, dt = math.cos(a), math.sin(a)
    _rarch(B, F, s, t, face, z0, z1, w, f, g, c='#e6d6b4', out=0.55)
    for d in (-w * 0.215, w * 0.215):
        _rarch(B, F, s - dt * d, t + ds * d, face, z0 + 0.5, z0 + (z1 - z0) * 0.72, w * 0.33, f + 0.01, g, out=0.85)
    _rarch(B, F, s, t, face, z0 + (z1 - z0) * 0.74, z0 + (z1 - z0) * 0.88, w * 0.2, f + 0.01, g, out=0.85)   # occhio nella lunetta


def _bands(B, geom, zs, f, g, c=GREEN, out=0.3, h=0.9):
    for z in zs:
        B.prism(geom.buffer(out, join_style=2), z, z + h, c, f=f, g=g, simp=0)


# ------------------------------------------------------------------ Santa Maria del Fiore (senza cupola)
@preset('firenze_duomo')
def duomo(ctx):
    """u = est, origine al centro della crociera. Facciata a s=-110, tribune fino a s=+46, braccia N/S a t=+-48."""
    B, F = Builder(ctx), ctx.F
    s0, s1 = -110.0, -24.0
    # navate laterali (basse, tetto in coppi quasi piano) e navata centrale, in 4 campate da ovest
    for i in range(4):
        a, b = s0 + (s1 - s0) * i / 4, s0 + (s1 - s0) * (i + 1) / 4
        f = 0.05 + 0.08 * i
        for sg in (-1, 1):
            q = F.rect(a, b, sg * 10.5, sg * 21.5)
            B.prism(q, 0, 25, WHITE, f=f, g='nave', simp=0)
            _bands(B, F.rect(a, b, sg * 10.5, sg * 21.5), (2, 9, 17, 24), f, 'nave')
            tm = (a + b) / 2
            for ds in (-9.6, 0, 9.6):     # lesene verdi
                _box(B, F, tm + ds - 0.5, tm + ds + 0.5, sg * 21.5, sg * 22.2, 0, 25, GREEN, f, 'nave')
            for ds in (-4.8, 4.8): _arch(B, F, tm + ds, sg * 21.7, sg * 90, 6, 21, 3.0, f, 'nave')
            B.wedge(F.rect(a, b, sg * 9.5, sg * 21.5), 24.5, 31, 26, (F.v[0] * sg, F.v[1] * sg), TILE2, TILE, f=f + 0.02, g='roof')
        _box(B, F, a, b, -10.5, 10.5, 24, 39, WHITE, f, 'nave')
        _bands(B, F.rect(a, b, -10.5, 10.5), (32, 38), f, 'nave')
        for sg in (-1, 1): _disc(B, F, (a + b) / 2, sg * 10.7, sg * 90, 34.5, 2.6, DARK, f, 'nave')
        B.gable(F, a, b, -11.2, 11.2, 39, 7, WHITE, TILE, f=f + 0.03, g='roof')
    # facciata provvisoria in pietra grezza (fino al 1871), poi marmo neogotico (1871-1887)
    for g, c, x in (('facade_old', ROUGH, 0.0), ('facade', WHITE, 0.6)):
        _box(B, F, s0 - 2 - x, s0 + 0.5, -21.5, 21.5, 0, 29, c, 0.1, g)
        _box(B, F, s0 - 2 - x, s0 + 0.5, -10.5, 10.5, 29, 41, c, 0.3, g)
        for sg, ax in ((-1, 1), (1, -1)):
            B.wedge(F.rect(s0 - 2 - x, s0 + 0.5, *sorted((0, sg * 10.5))), 41, 41, 49, (F.v[0] * ax, F.v[1] * ax), c, c, f=0.5, g=g)
        fs = s0 - 2.2 - x
        for t, w, h in ((0, 6.0, 15), (-15.5, 4.2, 11), (15.5, 4.2, 11)): _arch(B, F, fs, t, 180, 0.1, h, w, 0.6, g)
        _disc(B, F, fs, 0, 180, 33, 4.2, DARK, 0.7, g)
    fs = s0 - 2.6
    for t in (-15.5, 15.5): _disc(B, F, fs - 0.3, t, 180, 21, 2.3, DARK, 0.75, 'facade')
    for t in (-21.0, -10.5, 10.5, 21.0):
        _box(B, F, fs - 1.0, fs + 0.6, t - 0.9, t + 0.9, 0, 44 if abs(t) < 15 else 33, WHITE, 0.6, 'facade')
        x, y = F.at(fs - 0.2, t); z = 44 if abs(t) < 15 else 33
        B.cone(x, y, 1.3, 0.1, z, z + 6, WHITE, f=0.85, g='facade', seg=4)
    for z, hw in ((17, 21.6), (27, 21.6), (40, 10.6)): _box(B, F, fs - 0.7, fs + 0.6, -hw, hw, z, z + 1.0, GREEN, 0.65, 'facade')
    _box(B, F, fs - 0.6, fs + 0.6, -21.6, 21.6, 14.6, 16.6, PINK, 0.65, 'facade')
    # crociera + tre tribune poligonali (dalle impronte OSM)
    core = _octa(F, 0, 0, 27.6)
    B.prism(core, 0, 31, WHITE, f=0.1, g='tribune', top=TILE, simp=0)
    _bands(B, core, (2, 9, 17, 30), 0.15, 'tribune')
    tribs = {90: [(-22, 25), (-19, 38), (-9, 48), (7, 48), (17, 37), (19, 25)],
             -90: [(-22, -25), (-22, -37), (-11, -48), (5, -49), (15, -38), (19, -25)],
             0: [(25, 20), (36, 17), (46, 7), (46, -8), (35, -19), (25, -21)]}
    for k, (ang, pts) in enumerate(tribs.items()):
        f = 0.3 + 0.15 * k; q = F.poly(pts)
        B.prism(q, 0, 28, WHITE, f=f, g='tribune', simp=0)
        _bands(B, q, (2, 9, 17, 27), f, 'tribune')
        a = math.radians(ang); cs, ct = 27 * math.cos(a), 27 * math.sin(a)
        # tetto a semicupola ribassata + cappella alta interna (la forma a 'petali' delle tribune)
        _frustum(B, F, cs, ct, 20.0, 12.0, 28, 34, TILE, f + 0.05, 'tribune')
        _frustum(B, F, cs, ct, 12.0, 2.0, 34, 40, TILE, f + 0.08, 'tribune')
        for p0, p1 in zip(pts, pts[1:]):   # contrafforti agli spigoli e finestre
            ms, mt = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
            ex, ey = p1[0] - p0[0], p1[1] - p0[1]
            nrm = math.degrees(math.atan2(ex, -ey))
            if math.cos(math.radians(nrm)) * ms + math.sin(math.radians(nrm)) * mt < 0: nrm += 180
            _arch(B, F, ms, mt, nrm, 6, 22, 3.0, f, 'tribune')
            x, y = F.at(*p1); B.cyl(x, y, 1.3, 0, 31, WHITE, f=f, g='tribune', seg=6)
            B.cone(x, y, 1.5, 0.1, 31, 35, WHITE, f=f + 0.05, g='tribune', seg=4)
    # tribune morte (le piccole esedre agli angoli del tamburo, 1439-1445)
    for ang in (45, 135, 225, 315):
        a = math.radians(ang); x, y = F.at(27 * math.cos(a), 27 * math.sin(a))
        B.cyl(x, y, 8.5, 30, 41, WHITE, f=0.2, g='exedrae', seg=14)
        B.cyl(x, y, 9.2, 40.2, 41.4, GREEN, f=0.5, g='exedrae', seg=14)
        B.dome(x, y, 8.6, 41.4, 6.0, TILE, f=0.8, g='exedrae')
    # tamburo ottagonale con oculi (finito ~1418), quota d'imposta della cupola 55 m
    for i, (z0, z1) in enumerate(((31, 40), (40, 47), (47, 53))):
        B.prism(_octa(F, 0, 0, 27.0), z0, z1, WHITE, f=0.8 + 0.05 * i, g='drum', top=DARK if i == 2 else None, simp=0)   # senza cupola il tamburo e' aperto
    _bands(B, _octa(F, 0, 0, 27.0), (40, 52.6), 0.93, 'drum', out=0.8, h=1.4)
    _bands(B, _octa(F, 0, 0, 27.0), (43, 50.5), 0.9, 'drum', out=0.15, h=0.6)
    B.prism(_octa(F, 0, 0, 27.9), 54, 55.2, WHITE, f=0.98, g='drum', simp=0)
    ap = 27.0 * math.cos(math.pi / 8)
    for k in range(8):
        a = math.radians(45 * k)
        _disc(B, F, ap * math.cos(a), ap * math.sin(a), 45 * k, 46.5, 4.4, GREEN, 0.95, 'drum', out=0.45)
        _disc(B, F, ap * math.cos(a), ap * math.sin(a), 45 * k, 46.5, 3.0, DARK, 0.97, 'drum', out=0.7)
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        x, y = F.at(27.1 * math.cos(a), 27.1 * math.sin(a)); B.cyl(x, y, 1.0, 31, 54.5, GREEN, f=0.92, g='drum', seg=4)
    return B


# ------------------------------------------------------------------ cupola del Brunelleschi
@preset('firenze_cupola')
def cupola(ctx):
    """Cupola ottagonale a sesto di quinto acuto, imposta 55 m, serraglio ~91 m, lanterna e palla fino a 116 m."""
    B, F = Builder(ctx), ctx.F
    r0, zs, H = 27.0, 55.2, 36.0
    R, off = 1.6 * r0, 0.6 * r0
    hmax = math.sqrt(R * R - (0.2 * r0 + off) ** 2)       # quota (normalizzata) del serraglio, raggio 0,2 r0
    def prof(u): return math.sqrt(R * R - (u * hmax) ** 2) - off, zs + u * H
    n = 12
    for i in range(n):
        (ra, za), (rb, zb) = prof(i / n), prof((i + 1) / n)
        f = i / n
        _frustum(B, F, 0, 0, ra, rb, za, zb, BRICK, f, 'dome')
        for k in range(8):
            a = math.radians(22.5 + 45 * k)
            B.beam(F.p3((ra + 0.2) * math.cos(a), (ra + 0.2) * math.sin(a), za), F.p3((rb + 0.2) * math.cos(a), (rb + 0.2) * math.sin(a), zb),
                   2.1, 1.7, RIB, f=min(1.0, f + 0.04), g='dome')
    zt = zs + H
    B.prism(_octa(F, 0, 0, 7.6), zt - 0.6, zt + 1.2, RIB, f=1.0, g='dome', simp=0)
    # lanterna (1446-1461), palla (1471)
    B.prism(_octa(F, 0, 0, 4.0), zt + 1.2, zt + 14, RIB, f=0.2, g='lantern', simp=0)
    ap = 4.0 * math.cos(math.pi / 8)
    for k in range(8):
        a = math.radians(45 * k)
        _arch(B, F, ap * math.cos(a), ap * math.sin(a), 45 * k, zt + 3, zt + 12, 1.6, 0.4, 'lantern')
        b = math.radians(22.5 + 45 * k)
        B.beam(F.p3(7.0 * math.cos(b), 7.0 * math.sin(b), zt + 1.2), F.p3(3.9 * math.cos(b), 3.9 * math.sin(b), zt + 11), 1.0, 1.6, RIB, f=0.3, g='lantern')
    B.prism(_octa(F, 0, 0, 5.0), zt + 14, zt + 15.2, RIB, f=0.6, g='lantern', simp=0)
    _frustum(B, F, 0, 0, 3.8, 0.7, zt + 15.2, zt + 22, RIB, 0.75, 'lantern')
    x, y = F.at(0, 0)
    B.dome(x, y, 1.5, zt + 23.2, 1.5, GOLD, f=0.9, g='lantern')
    B.cone(x, y, 0.2, 1.5, zt + 21.8, zt + 23.2, GOLD, f=0.9, g='lantern', seg=10)
    _box(B, F, -0.25, 0.25, -0.25, 0.25, zt + 24.4, zt + 27.5, GOLD, 1.0, 'lantern')
    _box(B, F, -0.25, 0.25, -1.1, 1.1, zt + 25.8, zt + 26.4, GOLD, 1.0, 'lantern')
    return B


# ------------------------------------------------------------------ campanile di Giotto
@preset('firenze_campanile')
def campanile(ctx):
    B, F = Builder(ctx), ctx.F
    w = 6.6   # semilato del fusto (con i contrafforti ottagonali il lato e' ~15 m)
    levels = [(0, 12, 'base'), (12, 23, 'niche'), (23, 37, 'bifore'), (37, 52, 'bifore'), (52, 79, 'trifora')]
    for i, (z0, z1, kind) in enumerate(levels):
        f = i / 6.0
        _box(B, F, -w, w, -w, w, z0, z1, WHITE, f, 'body')
        for sg in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            x, y = F.at(sg[0] * w, sg[1] * w)
            p = B.cyl(x, y, 2.0, z0, z1, WHITE, f=f, g='body', seg=8)
            if p: p['phase'] = round(math.radians(F.ang + 22.5), 4)
            for z in (z0 + (z1 - z0) * 0.35, z0 + (z1 - z0) * 0.68):
                B.cyl(x, y, 2.25, z, z + 0.7, GREEN, f=f + 0.02, g='body', seg=8)
        for face, (ds, dt) in zip((0, 90, 180, 270), ((1, 0), (0, 1), (-1, 0), (0, -1))):
            def pos(o, _d=ds, _t=dt): return (_d * w - _t * o, _t * w + _d * o)
            if kind == 'base':
                for o in (-2.6, 2.6): _disc(B, F, *pos(o), face, 7.5, 1.3, PINK, f, 'body', n=3)
            elif kind == 'niche':
                for o in (-3.3, -1.1, 1.1, 3.3): _arch(B, F, *pos(o), face, 14, 20.5, 1.2, f, 'body')
            elif kind == 'bifore':
                for o in (-2.4, 2.4):
                    _arch(B, F, *pos(o), face, z0 + 2, z1 - 2.5, 3.6, f, 'body', c=PINK, out=0.25)
                    _arch(B, F, *pos(o), face, z0 + 2.5, z1 - 4, 2.4, f, 'body', out=0.45)
            else:
                _arch(B, F, *pos(0), face, z0 + 2.5, z1 - 3, 9.6, f, 'body', c=PINK, out=0.25)
                for o in (-2.8, 0, 2.8): _arch(B, F, *pos(o), face, z0 + 3.5, z1 - 9, 2.0, f, 'body', out=0.5)
        sq = F.rect(-w - 1.2, w + 1.2, -w - 1.2, w + 1.2)
        B.prism(sq, z1 - 1.6, z1 - 0.7, PINK, f=f + 0.05, g='body', simp=0)
        B.prism(F.rect(-w - 1.7, w + 1.7, -w - 1.7, w + 1.7), z1 - 0.7, z1 + 0.3, WHITE, f=f + 0.06, g='body', simp=0)
    # coronamento: grande cornice sporgente su mensole e terrazza piana con parapetto
    B.prism(F.rect(-8.6, 8.6, -8.6, 8.6), 79, 81, GREEN, f=0.92, g='roof', simp=0)
    B.prism(F.rect(-10.0, 10.0, -10.0, 10.0), 81, 82.8, WHITE, f=0.95, g='roof', top=ROUGH, simp=0)
    for a, b, c, d in ((-10, 10, -10, -9.2), (-10, 10, 9.2, 10), (-10, -9.2, -9.2, 9.2), (9.2, 10, -9.2, 9.2)):
        _box(B, F, a, b, c, d, 82.8, 84.7, WHITE, 1.0, 'roof')
    return B


# ------------------------------------------------------------------ battistero
@preset('firenze_battistero')
def battistero(ctx):
    B, F = Builder(ctx), ctx.F
    r = 18.4   # raggio ai vertici (34 m tra le facce, impronta OSM)
    ap = r * math.cos(math.pi / 8)
    B.prism(_octa(F, 0, 0, r + 1), 0, 1.0, ROUGH, f=0.0, g='found', simp=0)
    for i, (z0, z1) in enumerate(((1, 9), (9, 18), (18, 23))):
        B.prism(_octa(F, 0, 0, r), z0, z1, WHITE, f=0.1 + 0.2 * i, g='body', simp=0)
        _bands(B, _octa(F, 0, 0, r), (z1 - 0.9,), 0.2 + 0.2 * i, 'body', out=0.6, h=1.0)
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        x, y = F.at((r + 0.1) * math.cos(a), (r + 0.1) * math.sin(a))
        B.cyl(x, y, 1.4, 1, 23, GREEN, f=0.3, g='body', seg=6)
        face = 45 * k; fa = math.radians(face)
        def pos(o): return (ap * math.cos(fa) - math.sin(fa) * o, ap * math.sin(fa) + math.cos(fa) * o)
        for o in (-4.4, 0, 4.4):
            _arch(B, F, *pos(o), face, 10.5, 16.5, 3.4, 0.45, 'body', c=GREEN, out=0.3)
            _arch(B, F, *pos(o), face, 11.5, 15.2, 1.5, 0.45, 'body', out=0.5)
            _box2 = pos(o)
            _disc(B, F, _box2[0], _box2[1], face, 20.4, 1.0, GREEN, 0.6, 'body', n=3)
        if face in (0, 90, 270): _arch(B, F, *pos(0), face, 1, 8.2, 4.6, 0.2, 'body', c='#9a7b3c', out=0.5)   # porte di bronzo
    _bands(B, _octa(F, 0, 0, r), (4.5,), 0.25, 'body', out=0.2, h=0.6)
    _frustum(B, F, 0, 0, r + 0.6, 3.2, 23, 33, '#d8d3c6', 0.75, 'roof')
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        B.beam(F.p3((r + 0.4) * math.cos(a), (r + 0.4) * math.sin(a), 23.2), F.p3(3.2 * math.cos(a), 3.2 * math.sin(a), 33.2), 0.8, 0.7, '#b9b4a6', f=0.8, g='roof')
    B.prism(_octa(F, 0, 0, 2.6), 33, 37, WHITE, f=0.9, g='lantern', simp=0)
    _frustum(B, F, 0, 0, 3.0, 0.2, 37, 40, WHITE, 0.95, 'lantern')
    _box(B, F, -ap - 7, -ap + 0.5, -6.5, 6.5, 0, 14, WHITE, 0.4, 'body')   # scarsella a ovest
    B.hip(F.rect(-ap - 7, -ap + 0.5, -6.5, 6.5), 14, 3.0, '#d8d3c6', f=0.45, g='body')
    return B


# ------------------------------------------------------------------ Palazzo Vecchio e torre di Arnolfo
@preset('firenze_vecchio')
def vecchio(ctx):
    """u = est; origine al centro del blocco di Arnolfo (facciata ovest sulla piazza). Ala est (gruppo 'wing') piu' tarda."""
    B, F = Builder(ctx), ctx.F
    body = F.poly([(-20, -22), (-17, 24), (18, 24), (18, -26)])
    B.prism(body, 0, 2.2, BROWN2, f=0.0, g='found', simp=0)
    for i, (z0, z1) in enumerate(((2.2, 13), (13, 25), (25, 33.5))):
        B.prism(body, z0, z1, BROWN, f=0.15 + 0.18 * i, g='body', simp=0)
        _bands(B, body, (z1 - 0.5,), 0.2 + 0.18 * i, 'body', c=BROWN2, out=0.35, h=0.6)
    for z0, z1 in ((14.5, 23.0), (24.5, 32.5)):   # due ordini di bifore sopra le finestrelle del piano terra
        for t in (-15.5, -7.5, 0.5, 8.5, 16.5): _bifora(B, F, -18.6 + (t + 2) * 0.06, t, 184, z0, z1, 5.4, 0.6, 'body')
        for u in (-10, -1, 8):
            _bifora(B, F, u, 24, 90, z0, z1, 5.4, 0.6, 'body')
            _bifora(B, F, u, -23.7 - (u + 1) * 0.11, 264, z0, z1, 5.4, 0.6, 'body')
    for t in (-14, -7, 7, 14): _rarch(B, F, -18.6 + (t + 2) * 0.06, t, 184, 4.0, 8.0, 2.4, 0.6, 'body', out=0.5)
    _rarch(B, F, -18.5, 0.5, 184, 0.2, 10.0, 5.0, 0.6, 'body', out=0.7)   # portone
    gal = body.buffer(3.4, join_style=2)
    for k, (z0, z1, o) in enumerate(((33.5, 35, 1.0), (35, 36.6, 2.2))):   # mensole a gradini del ballatoio
        B.prism(body.buffer(o, join_style=2), z0, z1, BROWN2, f=0.72 + 0.03 * k, g='body', simp=0)
    B.prism(gal, 36.6, 42.5, '#b3966c', f=0.8, g='body', simp=0)
    _bands(B, gal, (36.6, 41.9), 0.82, 'body', c='#e6d6b4', out=0.4, h=0.7)
    for t in range(-22, 26, 4):   # archetti del ballatoio: lato piazza
        _rarch(B, F, -23.2 + (t + 2) * 0.05, t, 184, 34.0, 36.4, 2.6, 0.83, 'body', out=0.6)
        _rarch(B, F, -23.2 + (t + 2) * 0.05, t, 184, 37.8, 40.8, 1.8, 0.84, 'body', out=0.6)
    for u in range(-18, 20, 4):
        for tt, face in ((27.4, 90), (-27.0 - (u + 1) * 0.11, 264)):
            _rarch(B, F, u, tt, face, 37.8, 40.8, 1.8, 0.84, 'body', out=0.5)
    B.hip(body, 42.5, 5.0, TILE2, f=0.92, g='roof')
    B.merlons(gal, 42.5, '#b3966c', f=0.9, g='merlons', mh=3.4, mw=2.2, gap=2.0, maxn=70)
    wing = F.poly([(18, -27), (18, 24), (50, 22), (74, 18), (60, -18), (44, -44), (26, -36)])
    B.prism(wing, 0, 29, SIDE, f=0.4, g='wing', simp=0)
    B.hip(wing, 29, 6.0, TILE, f=0.9, g='wing')
    pts = [(18, -27), (26, -36), (44, -44), (60, -18), (74, 18), (50, 22), (18, 24)]   # bordo esterno dell'ala
    cs, ct = 40.0, -6.0
    for (a0, b0), (a1, b1) in zip(pts, pts[1:]):   # finestre su tre piani lungo tutti i lati (era un blocco liscio)
        L = math.hypot(a1 - a0, b1 - b0); nx, ny = (b1 - b0) / L, -(a1 - a0) / L
        if ((a0 + a1) / 2 - cs) * nx + ((b0 + b1) / 2 - ct) * ny < 0: nx, ny = -nx, -ny
        face = math.degrees(math.atan2(ny, nx)); n = max(1, int(L / 7))
        for k in range(n):
            u = (k + 0.5) / n; x, y = a0 + (a1 - a0) * u, b0 + (b1 - b0) * u
            for z, hh in ((4, 4), (12, 5), (21, 4)): _arch(B, F, x, y, face, z, z + hh, 2.4, 0.42, 'wing', out=0.6)
    _bands(B, wing, (10, 19, 28), 0.43, 'wing', c=BROWN2, out=0.5, h=0.8)
    return B


@preset('firenze_arnolfo')
def arnolfo(ctx):
    """Torre di Arnolfo (94 m): fusto in facciata, ballatoio a mensole con merli, cella su 4 colonne, seconda corona, guglia."""
    B, F = Builder(ctx), ctx.F
    w = 4.4
    def sq(h): return F.rect(-h, h, -h, h)
    B.prism(sq(w), 0, 40, BROWN, f=0.1, g='body', simp=0)
    B.prism(sq(w), 40, 58, BROWN, f=0.35, g='body', simp=0)
    for face, (ds, dt) in zip((0, 90, 180, 270), ((1, 0), (0, 1), (-1, 0), (0, -1))):
        _arch(B, F, ds * w, dt * w, face, 47, 52, 1.6, 0.4, 'body')
    for face, (ds, dt) in zip((180, 270), ((-1, 0), (0, -1))):   # orologio su piazza e via della Ninna
        _disc(B, F, ds * w, dt * w, face, 54.5, 3.9, GOLD, 0.45, 'body', out=0.5, n=13)
        _disc(B, F, ds * w, dt * w, face, 54.5, 3.1, '#f4efe0', 0.46, 'body', out=0.8, n=11)
    B.beam(F.p3(-w - 1.0, 0, 54.5), F.p3(-w - 1.0, 0, 57.1), 0.5, 0.5, DARK, f=0.47, g='body')
    B.beam(F.p3(-w - 1.0, 0, 54.5), F.p3(-w - 1.0, -1.9, 54.5), 0.5, 0.5, DARK, f=0.47, g='body')
    for z0, z1, h in ((58, 59.6, 5.0), (59.6, 61.2, 5.7)): B.prism(sq(h), z0, z1, BROWN2, f=0.5, g='body', simp=0)
    B.prism(sq(6.4), 61.2, 66, BROWN, f=0.58, g='belfry', simp=0)
    for face, (ds, dt) in zip((0, 90, 180, 270), ((1, 0), (0, 1), (-1, 0), (0, -1))):
        for o in (-3.2, 0, 3.2): _arch(B, F, ds * 6.4 - dt * o, dt * 6.4 + ds * o, face, 62, 65, 1.5, 0.6, 'belfry')
    B.merlons(sq(6.4), 66, BROWN, f=0.62, g='belfry', mh=2.2, mw=1.6, gap=1.3)
    for a in (-1, 1):
        for b in (-1, 1):
            x, y = F.at(a * 2.8, b * 2.8); B.cyl(x, y, 1.25, 66, 76, BROWN, f=0.7, g='belfry', seg=10)
    B.prism(sq(1.0), 67.5, 72, DARK, f=0.72, g='belfry', simp=0)   # campana
    for z0, z1, h in ((76, 77.4, 4.6), (77.4, 80, 5.3)): B.prism(sq(h), z0, z1, BROWN2 if h < 5 else BROWN, f=0.8, g='roof', simp=0)
    B.merlons(sq(5.3), 80, BROWN, f=0.84, g='roof', mh=1.8, mw=1.3, gap=1.1)
    x, y = F.at(0, 0)
    B.hip(sq(3.6), 80, 8.0, BROWN2, f=0.9, g='roof')
    _box(B, F, -0.25, 0.25, -0.25, 0.25, 87.5, 94, DARK, 0.95, 'spire')
    _box(B, F, -1.4, 0.6, -0.2, 0.2, 91, 92.6, GOLD, 1.0, 'spire')
    return B


# ------------------------------------------------------------------ Ponte Vecchio
@preset('firenze_pontevecchio')
def pontevecchio(ctx):
    """u = asse del ponte (da sud verso nord), v = valle (ovest); monte = -v (Corridoio Vasariano)."""
    B, F = Builder(ctx), ctx.F
    L, hw, zd = 102.0, 10.0, 8.5
    spans = [(-46, -17.5), (-13.5, 15.5), (19.5, 46)]
    stone = '#b7a58a'
    for a, b in ((-L / 2, -46), (-17.5, -13.5), (15.5, 19.5), (46, L / 2)):
        _box(B, F, a, b, -hw, hw, -3, zd, stone, 0.05, 'piers')
    for a, b in ((-17.5, -13.5), (15.5, 19.5)):   # rostri a monte e a valle
        for sg in (-1, 1):
            B.prism(F.poly([(a, sg * hw), ((a + b) / 2, sg * (hw + 7)), (b, sg * hw)]), -3, 5, stone, f=0.1, g='piers', simp=0)
    for i, (a, b) in enumerate(spans):   # archi ribassati: timpani a fette sopra la curva
        n = 10
        for k in range(n):
            p, q = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
            x = 2 * ((p + q) / 2 - a) / (b - a) - 1
            zz = 1.0 + 4.8 * math.sqrt(max(0.0, 1 - x * x * 0.92))
            _box(B, F, p, q, -hw, hw, zz, zd, stone, 0.2 + 0.05 * i, 'arches')
    _box(B, F, -L / 2, L / 2, -hw - 0.6, hw + 0.6, zd, zd + 0.9, '#cdbf9f', 0.4, 'arches', top='#a89a84')
    # botteghe sui due lati, sporgenti sull'acqua, altezze e colori diversi; al centro la loggia aperta
    cols = ['#d9a64e', '#e0bd75', '#c78d4c', '#e8cf96', '#b9774a', '#d8b469', '#c99a62']
    z0 = zd + 0.9
    s = -L / 2 + 3; k = 0
    widths = [6.5, 5.0, 7.5, 4.5, 6.0, 5.5]
    while s < L / 2 - 5:
        w = min(widths[k % 6], L / 2 - 3 - s)
        if -10 < s + w / 2 < 10: s += w; k += 1; continue
        for sg, off in ((-1, 0), (1, 3)):
            h = 6.0 + (k * 7 + off * 3) % 5 * 0.8; out = 1.0 + (k * 5 + off) % 3 * 1.0
            t0, t1 = sorted((sg * 3.5, sg * (hw + out)))
            c = cols[(k + off) % len(cols)]
            _box(B, F, s, s + w - 0.25, t0, t1, z0 - (0.8 if out > 1.5 else 0), z0 + h, c, 0.5 + 0.3 * k / 18, 'shops')
            B.gable(F, s - 0.1, s + w - 0.15, t0, t1, z0 + h, 2.0, c, TILE, f=0.6 + 0.3 * k / 18, g='shops', along='u')
            for o in (-w * 0.22, w * 0.22):
                _arch(B, F, s + w / 2 + o, sg * (hw + out), sg * 90, z0 + 1.5, z0 + 3.8, 1.3, 0.8, 'shops')
            for bk in (0.25, 0.75):
                if out > 1.5:   # puntoni di legno sotto gli sporti
                    B.beam(F.p3(s + w * bk, sg * (hw + 0.2), zd - 2.6), F.p3(s + w * bk, sg * (hw + out - 0.2), z0 - 0.8), 0.5, 0.5, '#6e5238', f=0.7, g='shops')
        s += w; k += 1
    for sg in (-1, 1):   # loggia centrale a tre arcate
        for o in (-9.5, -3.2, 3.2, 9.5): _box(B, F, o - 0.8, o + 0.8, *sorted((sg * (hw - 1.2), sg * hw)), z0, z0 + 6, '#e3d3ae', 0.8, 'shops')
        _box(B, F, -10.3, 10.3, *sorted((sg * (hw - 1.4), sg * (hw + 0.1))), z0 + 6, z0 + 7.6, '#e3d3ae', 0.85, 'shops')
    # Corridoio Vasariano (1565) sul lato a monte
    cz = z0 + 9.0
    for o in range(-48, 49, 8): _box(B, F, o - 0.5, o + 0.5, -hw - 0.4, -hw + 2.0, z0, cz, '#c9a469', 0.2, 'corridor')
    _box(B, F, -L / 2 - 4, L / 2 + 4, -hw - 0.8, -hw + 4.2, cz, cz + 5.0, '#e2c27c', 0.6, 'corridor')
    for o in range(-48, 49, 5):
        _box(B, F, o - 0.9, o + 0.9, -hw - 1.15, -hw - 0.7, cz + 1.4, cz + 3.4, DARK, 0.8, 'corridor')
    B.gable(F, -L / 2 - 4.3, L / 2 + 4.3, -hw - 1.2, -hw + 4.6, cz + 5.0, 2.2, '#e2c27c', TILE2, f=0.95, g='corridor', along='u')
    return B


# ------------------------------------------------------------------ chiese basilicali (Santa Croce, SMN, San Lorenzo)
def _nave(B, F, L, hn, ha, nh, ah, c_side, roof, g_f=0.0, windows=True, bays=5):
    """Corpo a tre navate da s=0 (facciata) a s=L. hn/ha = semilarghezza navata/totale; nh/ah = altezze muro."""
    for i in range(bays):
        a, b = L * i / bays, L * (i + 1) / bays; f = g_f + 0.12 * i
        for sg in (-1, 1):
            _box(B, F, a, b, *sorted((sg * hn, sg * ha)), 0, ah, c_side, f, 'nave')
            B.wedge(F.rect(a, b, *sorted((sg * (hn - 0.5), sg * (ha + 0.5)))), ah - 0.3, ah + 6, ah + 0.5, (F.v[0] * sg, F.v[1] * sg), c_side, roof, f=f + 0.03, g='roof')
            if windows:
                _arch(B, F, (a + b) / 2, sg * ha, sg * 90, ah * 0.3, ah * 0.85, 2.4, f, 'nave')
                _box(B, F, a - 0.7, a + 0.7, *sorted((sg * ha, sg * (ha + 1.4))), 0, ah, c_side, f, 'nave')
                _disc(B, F, (a + b) / 2, sg * hn, sg * 90, nh - 3.5, 1.7, DARK, f, 'nave', n=3)
        _box(B, F, a, b, -hn, hn, ah - 1, nh, c_side, f + 0.02, 'nave')
        B.gable(F, a, b, -hn - 0.6, hn + 0.6, nh, hn * 0.55, c_side, roof, f=f + 0.05, g='roof')


def _cross(B, F, s0, s1, half, apse_s, hn, nh, c, roof, apse_h):
    """Transetto (s0..s1, +-half) e cappelle/abside fino ad apse_s."""
    _box(B, F, s0, s1, -half, half, 0, nh, c, 0.6, 'transept')
    B.gable(F, s0 - 0.6, s1 + 0.6, -half, half, nh, (s1 - s0) * 0.28, c, roof, f=0.7, g='transept', along='v')
    for sg in (-1, 1): _disc(B, F, (s0 + s1) / 2, sg * half, sg * 90, nh * 0.7, 3.0, DARK, 0.75, 'transept')
    for t in (-half + 5, -half + 13, half - 13, half - 5):
        _box(B, F, s1 - 0.5, s1 + 7, t - 3.6, t + 3.6, 0, apse_h - 5, c, 0.65, 'transept')
        B.hip(F.rect(s1 - 0.5, s1 + 7.4, t - 4, t + 4), apse_h - 5, 3.0, roof, f=0.75, g='transept')
    _box(B, F, s1 - 0.5, apse_s - 4, -hn * 0.75, hn * 0.75, 0, apse_h, c, 0.6, 'transept')
    x, y = F.at(apse_s - 5, 0)
    B.cyl(x, y, hn * 0.7, 0, apse_h, c, f=0.65, g='transept', seg=7)
    B.cone(x, y, hn * 0.78, 0.2, apse_h, apse_h + 6, roof, f=0.8, g='transept', seg=7)
    B.gable(F, s1 - 0.5, apse_s - 5, -hn * 0.78, hn * 0.78, apse_h, 6.0, c, roof, f=0.75, g='transept')


def _campanile_small(B, F, s, t, w, h, c, spire_h, spire_c, g='tower'):
    for i, (z0, z1) in enumerate(((0, h * 0.4), (h * 0.4, h * 0.62), (h * 0.62, h * 0.82), (h * 0.82, h))):
        _box(B, F, s - w / 2, s + w / 2, t - w / 2, t + w / 2, z0, z1, c, 0.1 + 0.18 * i, g)
        _box(B, F, s - w / 2 - 0.5, s + w / 2 + 0.5, t - w / 2 - 0.5, t + w / 2 + 0.5, z1 - 0.7, z1, '#d8d0bc', 0.12 + 0.18 * i, g)
        if i >= 2:
            for face, (ds, dt) in zip((0, 90, 180, 270), ((1, 0), (0, 1), (-1, 0), (0, -1))):
                _arch(B, F, s + ds * w / 2, t + dt * w / 2, face, z0 + 2, z1 - 2, w * 0.35, 0.15 + 0.18 * i, g)
    B.hip(F.rect(s - w / 2, s + w / 2, t - w / 2, t + w / 2), h, spire_h, spire_c, f=0.95, g=g)


@preset('firenze_santacroce')
def santacroce(ctx):
    """u = verso l'abside (est-sud-est), origine al centro della facciata. 115 m x 40 m, transetto 66 m."""
    B, F = Builder(ctx), ctx.F
    nh, ah, hn, ha = 32.0, 20.0, 10.5, 20.0
    _nave(B, F, 87.0, hn, ha, nh, ah, SIDE, TILE)
    _cross(B, F, 87.0, 101.0, 33.0, 117.0, hn, nh, SIDE, TILE, 26.0)
    # facciata: pietra grezza fino al 1857, poi marmo neogotico a tre cuspidi (1857-1863)
    for g, c, x in (('facade_old', ROUGH, 0.0), ('facade', WHITE, 0.6)):
        _box(B, F, -1.6 - x, 0.4, -ha - 0.5, ha + 0.5, 0, ah + 2, c, 0.15, g)
        _box(B, F, -1.6 - x, 0.4, -hn - 0.5, hn + 0.5, ah + 2, nh + 1, c, 0.35, g)
        for t0, t1, z, top in ((-hn - 0.5, hn + 0.5, nh + 1, nh + 10), (-ha - 0.5, -hn - 0.5, ah + 2, ah + 9), (hn + 0.5, ha + 0.5, ah + 2, ah + 9)):
            tm = (t0 + t1) / 2
            B.wedge(F.rect(-1.6 - x, 0.4, t0, tm), z, z, top, F.v, c, c, f=0.55, g=g)
            B.wedge(F.rect(-1.6 - x, 0.4, tm, t1), z, z, top, (-F.v[0], -F.v[1]), c, c, f=0.55, g=g)
        fs = -1.8 - x
        for t, w, h in ((0, 5.5, 13), (-15, 4.0, 10), (15, 4.0, 10)): _arch(B, F, fs, t, 180, 0.1, h, w, 0.6, g)
        _disc(B, F, fs, 0, 180, 24, 4.0, DARK, 0.65, g)
    fs = -2.6
    for t in (-ha - 0.3, -hn - 0.3, hn + 0.3, ha + 0.3):
        z = nh + 3 if abs(t) < 15 else ah + 4
        _box(B, F, fs - 0.6, fs + 0.8, t - 0.8, t + 0.8, 0, z, WHITE, 0.6, 'facade')
        x, y = F.at(fs, t); B.cone(x, y, 1.1, 0.1, z, z + 6, WHITE, f=0.85, g='facade', seg=4)
    for t0, t1 in ((-ha - 0.5, -hn), (hn, ha + 0.5)): _disc(B, F, fs - 0.1, (t0 + t1) / 2, 180, 17, 2.0, DARK, 0.7, 'facade')
    for z, h in ((14.5, ha + 0.6), (ah + 1.6, ha + 0.6), (nh + 0.6, hn + 0.6)): _box(B, F, fs - 0.5, fs + 0.5, -h, h, z, z + 1.0, GREEN, 0.65, 'facade')
    x, y = F.at(fs - 0.3, 0)
    B.cone(x, y, 1.2, 0.1, nh + 10, nh + 15, WHITE, f=0.95, g='facade', seg=4)
    _campanile_small(B, F, 103.0, 20.0, 8.0, 62.0, '#c9b592', 16.0, '#8f7a62')
    for k in range(2):   # stella di David (facciata di Niccolo' Matas): due triangoli
        pts = [(5.6 * math.cos(math.radians(90 + 120 * i + 180 * k)), 5.6 * math.sin(math.radians(90 + 120 * i + 180 * k))) for i in range(3)]
        for i in range(3):
            (t0, z0), (t1, z1) = pts[i], pts[(i + 1) % 3]
            B.beam(F.p3(-3.4, t0, nh + 3.0 + z0 * 0.7), F.p3(-3.4, t1, nh + 3.0 + z1 * 0.7), 0.8, 0.8, '#2d4a86', f=0.9, g='facade')
    _box(B, F, -16.0, -8.0, 24.0, 32.0, 0, 6.0, '#d8d3c4', 0.3, 'dante')   # monumento a Dante (1865), sul lato nord
    x, y = F.at(-12.0, 28.0)
    B.cone(x, y, 2.6, 1.3, 6.0, 14.0, '#f4f1ea', f=0.6, g='dante', seg=8)
    B.dome(x, y, 1.3, 14.0, 2.4, '#f4f1ea', f=0.9, g='dante')
    return B


@preset('firenze_smn')
def smn(ctx):
    """u = nord (verso l'abside), origine al centro della facciata dell'Alberti. ~102 x 34 m, transetto 60 m."""
    B, F = Builder(ctx), ctx.F
    nh, ah, hn, ha = 28.0, 17.0, 8.0, 16.5
    _nave(B, F, 63.0, hn, ha, nh, ah, SIDE, TILE, windows=False)
    _cross(B, F, 63.0, 78.0, 30.0, 103.0, hn + 2, nh, SIDE, TILE, 25.0)
    for g, c, x in (('facade_old', ROUGH, 0.0), ('facade', WHITE, 0.6)):
        hf = ha + 1.0
        _box(B, F, -1.8 - x, 0.4, -hf, hf, 0, ah, c, 0.15, g)
        _box(B, F, -1.8 - x, 0.4, -hf, hf, ah, ah + 3.5, c, 0.3, g)
        _box(B, F, -1.8 - x, 0.4, -hn - 0.6, hn + 0.6, ah + 3.5, nh + 2, c, 0.45, g)
        B.wedge(F.rect(-1.8 - x, 0.4, -hn - 1.6, 0), nh + 2, nh + 2, nh + 9, F.v, c, c, f=0.6, g=g)
        B.wedge(F.rect(-1.8 - x, 0.4, 0, hn + 1.6), nh + 2, nh + 2, nh + 9, (-F.v[0], -F.v[1]), c, c, f=0.6, g=g)
        for sg in (-1, 1):   # volute: profilo concavo a gradini
            for i in range(8):
                u0, u1 = i / 8, (i + 1) / 8
                t0, t1 = hn + 0.6 + (hf - hn - 0.6) * u0, hn + 0.6 + (hf - hn - 0.6) * u1
                z = ah + 3.5 + 8.5 * (1 - (u0 + u1) / 2) ** 1.8
                _box(B, F, -1.8 - x, 0.4, *sorted((sg * t0, sg * t1)), ah + 3.5, z, c, 0.55, g)
    fs = -2.6
    for t, w, h in ((0, 4.6, 12), (-12.0, 2.6, 9), (12.0, 2.6, 9)): _arch(B, F, fs, t, 180, 0.1, h, w, 0.6, 'facade', out=0.6)
    for t in (-15.0, -9.0, -4.5, 4.5, 9.0, 15.0): _box(B, F, fs - 0.4, fs + 0.4, t - 0.55, t + 0.55, 0, ah - 1, GREEN, 0.5, 'facade')
    for z, h in ((ah - 0.8, ha + 1.2), (ah + 3.4, ha + 1.2), (nh + 0.8, hn + 0.9)): _box(B, F, fs - 0.6, fs + 0.6, -h, h, z, z + 1.2, GREEN, 0.65, 'facade')
    for t in (-hn, -2.8, 2.8, hn): _box(B, F, fs - 0.3, fs + 0.4, t - 0.6, t + 0.6, ah + 4.6, nh + 0.8, GREEN, 0.68, 'facade')
    _disc(B, F, fs - 0.1, 0, 180, 24.6, 4.0, GREEN, 0.7, 'facade', out=0.5, n=11)
    _disc(B, F, fs - 0.1, 0, 180, 24.6, 2.8, WHITE, 0.71, 'facade', out=0.7, n=9)
    _disc(B, F, fs - 0.1, 0, 180, 24.6, 1.9, DARK, 0.72, 'facade', out=0.9, n=9)
    for s_ in (-26.0, -74.0):   # i due obelischi della piazza (Corsa dei Cocchi, 1608), ingranditi
        _box(B, F, s_ - 3.0, s_ + 3.0, -3.0, 3.0, 0, 2.0, '#b9b2a4', 0.3, 'obelisks')
        x, y = F.at(s_, 0); B.cone(x, y, 2.6, 0.9, 2.0, 19.0, '#f1ece0', f=0.6, g='obelisks', seg=4)
        B.cone(x, y, 1.0, 0.05, 19.0, 22.0, GOLD, f=0.9, g='obelisks', seg=4)
    for t in (-12.0, 12.0): _disc(B, F, fs - 0.1, t, 180, ah + 6.5, 1.8, GREEN, 0.75, 'facade', out=0.5)
    _campanile_small(B, F, 80.0, 24.0, 8.0, 54.0, '#b7936f', 15.0, '#8a6a54')
    return B


@preset('firenze_sanlorenzo')
def sanlorenzo(ctx):
    """u = ovest (verso l'abside), origine al centro della facciata grezza. Tiburio sulla crociera e cupola dei Principi."""
    B, F = Builder(ctx), ctx.F
    nh, ah, hn, ha = 23.0, 15.0, 8.0, 16.0
    _nave(B, F, 52.0, hn, ha, nh, ah, ROUGH, TILE, bays=4)
    # facciata incompiuta: pietra grezza a corsi irregolari, tre portali
    _box(B, F, -1.8, 0.4, -ha - 0.6, ha + 0.6, 0, ah + 3, '#a98a66', 0.3, 'nave')
    _box(B, F, -1.8, 0.4, -hn - 1.0, hn + 1.0, ah + 3, nh + 2, '#a98a66', 0.4, 'nave')
    B.wedge(F.rect(-1.8, 0.4, -hn - 1, 0), nh + 2, nh + 2, nh + 6.5, F.v, '#a98a66', '#a98a66', f=0.5, g='nave')
    B.wedge(F.rect(-1.8, 0.4, 0, hn + 1), nh + 2, nh + 2, nh + 6.5, (-F.v[0], -F.v[1]), '#a98a66', '#a98a66', f=0.5, g='nave')
    for z in (4, 8, 12, 16, 20): _box(B, F, -2.1, -1.7, -(ha if z < 18 else hn), (ha if z < 18 else hn), z, z + 0.7, '#8f7252', 0.45, 'nave')
    for t, w, h in ((0, 4.4, 10), (-11, 2.8, 7), (11, 2.8, 7)): _arch(B, F, -2.0, t, 180, 0.1, h, w, 0.5, 'nave', out=0.5)
    _cross(B, F, 52.0, 68.0, 26.0, 80.0, hn + 1, nh, ROUGH, TILE, 21.0)
    # tiburio ottagonale della crociera
    B.prism(_octa(F, 60, 0, 10.0), nh, nh + 11, '#e0d2b4', f=0.82, g='transept', simp=0)
    _frustum(B, F, 60, 0, 10.8, 2.0, nh + 11, nh + 18, TILE, 0.9, 'transept')
    B.prism(_octa(F, 60, 0, 1.8), nh + 18, nh + 22, WHITE, f=0.95, g='transept', simp=0)
    # Cappella dei Principi (1604 ->): ottagono alto e grande cupola, ~59 m
    B.prism(_octa(F, 97, 0, 19.0), 0, 30, '#b9a183', f=0.2, g='chapel', simp=0)
    _bands(B, _octa(F, 97, 0, 19.0), (29,), 0.3, 'chapel', c=WHITE, out=0.8, h=1.4)
    B.prism(_octa(F, 97, 0, 15.5), 30, 38, '#d8c9a8', f=0.45, g='chapel', simp=0)
    for k in range(8):
        a = math.radians(45 * k); ap = 15.5 * math.cos(math.pi / 8)
        _disc(B, F, 97 + ap * math.cos(a), ap * math.sin(a), 45 * k, 34, 2.4, DARK, 0.55, 'chapel', n=3)
    for i, (ra, rb, z0, z1) in enumerate(((16.0, 14.4, 38, 43), (14.4, 11.0, 43, 48), (11.0, 5.0, 48, 52.5))):
        _frustum(B, F, 97, 0, ra, rb, z0, z1, BRICK, 0.6 + 0.1 * i, 'chapel')
        for k in range(8):
            a = math.radians(22.5 + 45 * k)
            B.beam(F.p3(97 + (ra + 0.1) * math.cos(a), (ra + 0.1) * math.sin(a), z0), F.p3(97 + (rb + 0.1) * math.cos(a), (rb + 0.1) * math.sin(a), z1),
                   1.0, 0.8, RIB, f=0.62 + 0.1 * i, g='chapel')
    B.prism(_octa(F, 97, 0, 3.4), 52.5, 57, WHITE, f=0.92, g='chapel', simp=0)
    _frustum(B, F, 97, 0, 3.8, 0.3, 57, 60, WHITE, 0.98, 'chapel')
    return B


# ------------------------------------------------------------------ Palazzo Pitti, sinagoga, Ognissanti, stadio Franchi
STONE, CORNICE = '#8f6f48', '#e3cfa6'


@preset('firenze_pitti')
def pitti(ctx):
    """u = lungo la facciata (sud-ovest -> nord-est), +v = fronte (nord-ovest). Bugnato di pietraforte, tre piani di archi,
    due rondo' bassi che abbracciano la piazza, ali del cortile verso Boboli. Misure stimate [non verificate]."""
    B, F = Builder(ctx), ctx.F
    L, h = 196.0, 36.0
    _box(B, F, -L / 2, L / 2, 8.0, 34.0, 0, h, STONE, 0.2, 'body', top='#8f6c48')
    for z, t in ((12.0, 1.2), (23.5, 1.2), (h - 0.3, 2.0)):
        _box(B, F, -L / 2 - 0.6, L / 2 + 0.6, 7.4, 35.2, z, z + t, CORNICE, 0.3 + z * 0.01, 'body')
    k = 0
    for row in range(16):   # bugnato: conci sfalsati, sporgenti, di tre toni, con fughe
        z0 = row * 2.25; u = -L / 2 + (3.0 if row % 2 else 0.0)
        while u < L / 2 - 1.0:
            u1 = min(L / 2, u + 6.2); k += 1
            _box(B, F, u + 0.3, u1 - 0.3, 33.8, 34.5 + 0.2 * (k % 2), z0 + 0.25, z0 + 2.0, ('#c9a574', '#b79263', '#d3b383')[(k * 7) % 3], 0.35 + row * 0.01, 'body')
            u = u1
    for i in range(19):
        u = -L / 2 + L * (i + 0.5) / 19
        for z0, z1 in ((0.3, 10.8), (13.2, 22.8), (24.7, 34.6)):
            _rarch(B, F, u, 34.0, 90, z0, z1 + 0.6, 7.6, 0.55 + z0 * 0.005, 'body', c=CORNICE, out=1.0)   # ghiera di conci
            _rarch(B, F, u, 34.0, 90, z0, z1 - 1.0, 4.6, 0.6 + z0 * 0.005, 'body', c=DARK, out=1.3)
    B.hip(F.rect(-L / 2, L / 2, 8.0, 34.0), h + 1.7, 5.0, TILE, f=0.9, g='body')
    for sg in (-1, 1):   # ali del cortile (verso Boboli) e rondo' sulla piazza
        a, b = sorted((sg * 34.0, sg * 56.0))
        _box(B, F, a, b, -42.0, 8.0, 0, 26.0, STONE, 0.3, 'body'); B.hip(F.rect(a, b, -42.0, 8.0), 26.0, 4.0, TILE, f=0.9, g='body')
        a, b = sorted((sg * 80.0, sg * 98.0))
        _box(B, F, a, b, 34.0, 76.0, 0, 15.0, STONE, 0.3, 'rondo'); B.hip(F.rect(a, b, 34.0, 76.0), 15.0, 3.5, TILE, f=0.9, g='rondo')
        for k in range(4):
            v = 40.0 + k * 10.0
            _arch(B, F, sg * 80.0, v, 180 if sg > 0 else 0, 1.0, 10.0, 4.5, 0.6, 'rondo', c=DARK, out=0.5)
    B.clear_geoms = [F.rect(-101.0, 101.0, -46.0, 84.0)]
    return B


@preset('firenze_sinagoga')
def sinagoga(ctx):
    """u = est, facciata a ovest. Fasce di travertino chiaro e pietra rosa, cupola di rame verde e due torrette con cupolini."""
    B, F = Builder(ctx), ctx.F
    CREAM, ROSE, COPPER = '#e8dcc4', '#d3a68e', '#5e9a86'
    def striped(u0, u1, v0, v1, h, f, g):
        n = int(h / 2.6)
        for i in range(n): _box(B, F, u0, u1, v0, v1, h * i / n, h * (i + 1) / n, CREAM if i % 2 == 0 else ROSE, f + 0.4 * i / n, g)
    striped(-20.0, 22.0, -15.0, 15.0, 22.0, 0.05, 'body')
    B.gable(F, -20.0, 22.0, -15.5, 15.5, 22.0, 4.0, CREAM, '#a87460', f=0.6, g='body')
    striped(-7.0, 13.0, -10.0, 10.0, 30.0, 0.3, 'body')
    x, y = F.at(3.0, 0)
    B.cyl(x, y, 10.5, 30.0, 37.0, CREAM, f=0.6, g='body', seg=16)
    B.cyl(x, y, 11.2, 36.0, 37.4, ROSE, f=0.65, g='body', seg=16)
    B.dome(x, y, 11.0, 37.4, 16.0, COPPER, f=0.8, g='roof')
    B.cyl(x, y, 1.8, 52.5, 57.0, CREAM, f=0.9, g='roof', seg=8); B.dome(x, y, 2.0, 57.0, 3.0, COPPER, f=0.95, g='roof')
    for sg in (-1, 1):
        striped(-22.0, -13.0, *sorted((sg * 9.0, sg * 18.0)), 34.0, 0.2, 'body')
        x, y = F.at(-17.5, sg * 13.5)
        B.cyl(x, y, 4.0, 34.0, 39.0, CREAM, f=0.7, g='body', seg=8); B.dome(x, y, 4.6, 39.0, 7.0, COPPER, f=0.9, g='roof')
        for z0, z1 in ((14.0, 21.0), (25.0, 31.0)): _arch(B, F, -22.0, sg * 13.5, 180, z0, z1, 4.0, 0.7, 'body', c=DARK, out=0.5)
    for t in (-5.6, 0.0, 5.6): _arch(B, F, -20.0, t, 180, 0.1, 10.0, 4.4, 0.6, 'body', c=DARK, out=0.6)
    _disc(B, F, -20.0, 0, 180, 17.0, 3.4, DARK, 0.7, 'body', out=0.6, n=9)
    return B


@preset('firenze_ognissanti')
def ognissanti(ctx):
    """u = nord (verso l'abside), facciata a sud su piazza Ognissanti: facciata barocca chiara (1637) con lunetta invetriata."""
    B, F = Builder(ctx), ctx.F
    _box(B, F, -27.0, 24.0, -11.0, 11.0, 0, 18.0, '#cdb48d', 0.1, 'body')
    B.gable(F, -27.0, 24.0, -11.6, 11.6, 18.0, 5.0, '#cdb48d', TILE, f=0.6, g='body')
    _box(B, F, 20.0, 32.0, -8.0, 8.0, 0, 15.0, '#cdb48d', 0.2, 'body'); B.hip(F.rect(20.0, 32.0, -8.0, 8.0), 15.0, 4.0, TILE, f=0.7, g='body')
    for g, c in (('facade_old', ROUGH), ('facade', '#e9e1cf')):
        _box(B, F, -29.0, -27.0, -13.0, 13.0, 0, 19.0, c, 0.2, g)
        _box(B, F, -29.0, -27.0, -9.0, 9.0, 19.0, 25.0, c, 0.4, g)
        B.wedge(F.rect(-29.0, -27.0, -10.0, 0), 25.0, 25.0, 30.0, F.v, c, c, f=0.6, g=g)
        B.wedge(F.rect(-29.0, -27.0, 0, 10.0), 25.0, 25.0, 30.0, (-F.v[0], -F.v[1]), c, c, f=0.6, g=g)
    for t in (-12.0, -7.0, 7.0, 12.0): _box(B, F, -29.7, -29.0, t - 0.7, t + 0.7, 0, 18.0, '#a99676', 0.5, 'facade')
    for z, w in ((10.5, 13.6), (18.6, 13.6), (24.8, 9.6)): _box(B, F, -29.9, -28.8, -w, w, z, z + 0.9, '#a99676', 0.6, 'facade')
    _arch(B, F, -29.0, 0, 180, 0.1, 9.0, 5.0, 0.3, 'facade', out=0.6)
    _disc(B, F, -29.0, 0, 180, 12.2, 3.0, '#3f6ea5', 0.7, 'facade', out=0.6, n=9)   # lunetta robbiana
    _disc(B, F, -29.0, 0, 180, 12.2, 1.9, '#f4f1ea', 0.75, 'facade', out=0.9, n=7)
    _arch(B, F, -29.0, 0, 180, 19.8, 24.4, 3.6, 0.8, 'facade', out=0.6)
    _campanile_small(B, F, 12.0, 15.0, 7.0, 40.0, '#b7805c', 10.0, TILE2)
    return B


@preset('firenze_franchi')
def franchi(ctx):
    """Stadio di Nervi: pianta a D, lato dritto = tribuna coperta (l'edificio lungo vero del rilievo, 196 x 24 m, asse 52 gradi
    da est), cemento senza finestre, Torre di Maratona sul lato opposto. u = lungo la tribuna (verso nord-est), +v = verso la
    tribuna (nord-ovest); 'at' = centro del campo, 62 m a sud-est dell'asse della tribuna. Quote stimate [non verificate]."""
    B, F = Builder(ctx), ctx.F
    CONC, VIOLA = '#cbc7bb', '#8d7ba6'
    def pt(a, b, vmax, th): return (a * math.cos(th), min(b * math.sin(th), vmax))
    # il rilievo sotto lo stadio sale fino a 2 m sopra il centro: piazzale, campo e spalti stanno sopra il terreno
    B.prism(F.poly([pt(72.5, 45.5, 40.5, 2 * math.pi * i / 48) for i in range(48)]), -2.0, 2.3, '#b9b5a8', f=0.0, g='body', simp=0)
    _box(B, F, -60.0, 60.0, -38.0, 38.0, 2.3, 2.7, '#5f9a48', 0.0, 'body')
    for u0, u1, v0, v1 in ((-52, 52, -34, -33), (-52, 52, 33, 34), (-52, -51, -34, 34), (51, 52, -34, 34), (-0.5, 0.5, -34, 34)):
        _box(B, F, u0, u1, v0, v1, 2.7, 2.9, '#f2f2ec', 0.02, 'body')
    n = 48
    for i in range(n):
        t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; tm = (t0 + t1) / 2
        o0, o1 = pt(125, 80, 50, t0), pt(125, 80, 50, t1); i0, i1 = pt(72, 45, 40, t0), pt(72, 45, 40, t1)
        straight = 80 * math.sin(tm) >= 50
        ax = F.dirv(0.0, 1.0) if straight else F.dirv(math.cos(tm) / 125, math.sin(tm) / 80)
        B.wedge(F.poly([o0, o1, i1, i0]), -2.0, 3.0, 8.0 if straight else 16.0, ax, CONC, VIOLA if i % 4 else CONC, 0.05, 0.2 + 0.4 * i / n, 'body')
        if not straight:
            k = 1.035
            B.prism(F.poly([o0, o1, (o1[0] * k, o1[1] * k), (o0[0] * k, o0[1] * k)]), -2.0, 19.0, CONC, f=0.2 + 0.5 * i / n, g='body', simp=0)
    B.wedge(F.rect(-98.0, 98.0, 50.0, 70.0), -2.0, 8.0, 18.0, F.dirv(0.0, 1.0), CONC, VIOLA, 0.05, 0.4, 'body')   # gradinata della tribuna
    _box(B, F, -98.0, 98.0, 70.0, 74.0, -2.0, 20.0, CONC, 0.5, 'body')                                              # fronte sulla strada
    _box(B, F, -86.0, 86.0, 52.0, 76.0, 26.0, 27.5, '#efece2', 0.85, 'body')   # pensilina della tribuna
    for u in range(-84, 85, 24): _box(B, F, u - 1.0, u + 1.0, 70.0, 73.0, 20.0, 26.0, CONC, 0.6, 'body')
    _box(B, F, -4.0, 4.0, -92.0, -86.0, -2.0, 68.0, '#f1eee4', 0.3, 'tower')   # Torre di Maratona
    _box(B, F, -1.4, 1.4, -93.2, -92.0, 4.0, 62.0, '#54606a', 0.6, 'tower')
    _box(B, F, -6.0, 6.0, -94.0, -84.0, 56.0, 58.0, CONC, 0.8, 'tower')
    x, y = F.at(0, -89.0); B.cyl(x, y, 0.6, 68.0, 80.0, '#8a8f96', f=0.95, g='tower', seg=5)
    B.clear_geoms = [F.ell(0, 0, 131.0, 86.0, n=48), F.rect(-101.0, 101.0, 38.0, 77.0)]
    return B


import kit.presets_firenze_palazzi   # noqa: E402,F401  (Uffizi, corridoio, loggia, palazzi)
