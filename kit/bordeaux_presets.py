"""Monumenti di Bordeaux (preset 'bdx_*', importati in fondo a landmarks_kit). Pietra calcarea chiara, ardesia, niente finestre
di shader. Quote e forme da fr.wikipedia (cattedrale 124 m e torri 81 m sul fronte nord, Pey-Berland 66 m con statua dorata,
fleche Saint-Michel 114,6 m a 15 m dalla facciata, Grosse Cloche 40 m, Porte Cailhau 35 m, Grand Theatre 88x47 con 12 colonne
e 12 statue, Girondins 54 m, pont de pierre 17 archi, Palais Gallien 132x111x25, Cite du Vin 55 m). Dettagli stilizzati."""
import math

from .landmarks_kit import Builder, preset, npoly, A_STONE

ST, ST2, ST3 = '#cfc7b3', '#bbb29d', '#ddd6c4'
SLATE, LEAD, DARK, GOLD = '#535b66', '#8a9198', '#3a3732', '#e6b63c'
BRICK, TILE, BRONZE = '#9a6c5c', '#9c6a56', '#5d6f62'


def _box(B, F, s0, s1, t0, t1, z0, z1, c, f, g='body', top=None):
    return B.prism(F.rect(s0, s1, t0, t1), z0, z1, c, A_STONE, f, g, top=top, simp=0)


def _gab(B, F, s0, s1, t0, t1, z, rh, f, along='u', roof=SLATE, c=ST, g='roof'):
    B.gable(F, s0, s1, t0, t1, z, rh, c, roof, f, g, along=along)


def _arch(B, F, s, t, face, w, z0, zs, f, g='body', c=DARK, pointed=True, d=0.3):
    """Apertura scura ad arco su un muro: face 'u' (muro perpendicolare a u) o 'v'. zs = imposta."""
    n = 4
    def slab(hw, a, b):
        if face == 'u': _box(B, F, s - d, s + d, t - hw, t + hw, a, b, c, f, g)
        else: _box(B, F, s - hw, s + hw, t - d, t + d, a, b, c, f, g)
    hw = w / 2
    slab(hw, z0, zs)
    top = hw * (1.5 if pointed else 1.0)
    for i in range(n):
        k = (i + 0.5) / n
        h2 = hw * ((1 - k) ** 0.75 if pointed else math.sqrt(1 - k * k))
        slab(max(h2, 0.12), zs + top * i / n, zs + top * (i + 1) / n)


def _pin(B, F, s, t, r, z0, z1, f, g='spire', c=ST):
    x, y = F.at(s, t); B.cone(x, y, r, 0.05, z0, z1, c, A_STONE, f, g, seg=4)


def _cyl(B, F, s, t, r, z0, z1, c, f, g='body', seg=12):
    x, y = F.at(s, t); B.cyl(x, y, r, z0, z1, c, A_STONE, f, g, seg)


def _cone(B, F, s, t, r0, r1, z0, z1, c, f, g='roof', seg=8):
    x, y = F.at(s, t); B.cone(x, y, r0, r1, z0, z1, c, A_STONE, f, g, seg)


def _spire(B, F, s, t, r, z0, z1, f, c=ST2, g='spire', holes=4):
    """Guglia ottagonale in pietra traforata (fessure scure sulle facce), pinnacoli alla base, crochet e croce."""
    _cone(B, F, s, t, r, 0.25, z0, z1, c, f, g, 8)
    H = z1 - z0
    for i in range(holes):
        z = z0 + H * (0.1 + 0.19 * i); rr = r * (1 - (z - z0) / H)
        for k in range(4):
            a = math.pi / 2 * k + math.pi / 8
            _cyl(B, F, s + rr * 0.9 * math.cos(a), t + rr * 0.9 * math.sin(a), max(0.25, rr * 0.16), z, z + H * 0.07, DARK, f + 0.001, g, 6)
        for k in range(8):
            a = math.pi / 4 * k
            _cyl(B, F, s + rr * math.cos(a), t + rr * math.sin(a), 0.3, z - H * 0.03, z - H * 0.03 + 0.7, ST3, f + 0.002, g, 4)
    for sx in (-1, 1):
        for sy in (-1, 1): _pin(B, F, s + sx * r * 0.95, t + sy * r * 0.95, r * 0.28, z0 - 1.0, z0 + H * 0.24, f, g)
    _cyl(B, F, s, t, 0.35, z1 - 1.0, z1 + 1.6, DARK, f + 0.003, g, 4)


def _flyer(B, F, s, t_wall, t_pier, z_wall, pier_h, f, g='nave'):
    """Contrafforte esterno con pinnacolo e arco rampante (t = verso v)."""
    sg = 1 if t_pier > t_wall else -1
    _box(B, F, s - 0.8, s + 0.8, t_pier - 1.3, t_pier + 1.3, 0, pier_h, ST, f, g)
    _pin(B, F, s, t_pier, 1.3, pier_h, pier_h + 7, f, g)
    B.beam(F.p3(s, t_pier - sg * 0.8, pier_h - 1.5), F.p3(s, t_wall, z_wall), 0.9, 1.1, ST3, A_STONE, f + 0.002, g)


@preset('bdx_saint_andre')
def bdx_saint_andre(ctx):
    """Cattedrale Saint-Andre: navata unica 18 m (volta 23), facciata ovest nuda, coro alto 29 m con deambulatorio, cappelle
    radiali e archi rampanti, transetto con le DUE guglie di 81 m sul fronte nord e due torri tronche a sud. u = est."""
    B, F = Builder(ctx), ctx.F
    W0, E = -62.0, 46.0                      # facciata ovest, fine del rettangolo del coro
    xc, th = 8.0, 9.0                        # centro e semilarghezza del transetto
    TT = 22.0                                # semilunghezza del transetto
    # chiesa romanica consacrata nel 1096 (forma stilizzata): bassa, archi a tutto sesto, coppi, niente guglie
    R0, RA = 'rom', 'rom_east'
    _box(B, F, W0 + 2, xc - 6, -9.0, 9.0, 0, 14, ST2, 0.2, R0); _gab(B, F, W0 + 2, xc - 6, -9.5, 9.5, 14, 6.0, 0.5, roof=TILE, c=ST2, g=R0)
    s = W0 + 7.0
    while s < xc - 10:
        for sg in (-1, 1):
            _box(B, F, s - 0.8, s + 0.8, sg * 9.0 - 1.0, sg * 9.0 + 1.0, 0, 11, ST, 0.3, R0)
            _arch(B, F, s + 4.0, sg * 9.05, 'v', 2.0, 6, 9.5, 0.32, R0, pointed=False)
        s += 8.0
    for t, w in ((0, 4.0), (-5.2, 1.8), (5.2, 1.8)): _arch(B, F, W0 + 1.95, t, 'u', w, 0.2, 5.0, 0.4, R0, pointed=False)
    _box(B, F, xc - 6, xc + 6, -16, 16, 0, 15, ST2, 0.25, RA); _gab(B, F, xc - 6, xc + 6, -16, 16, 15, 5.5, 0.55, roof=TILE, c=ST2, along='v', g=RA)
    _box(B, F, xc + 6, 34, -8.5, 8.5, 0, 13, ST2, 0.1, RA); _gab(B, F, xc + 6, 34, -9.0, 9.0, 13, 5.0, 0.45, roof=TILE, c=ST2, g=RA)
    B.prism(F.ell(34, 0, 8.5, 8.5, 10, -math.pi / 2, math.pi / 2), 0, 11, ST2, A_STONE, 0.12, RA, simp=0)
    x_, y_ = F.at(34, 0); B.cone(x_, y_, 8.9, 0.3, 11, 16, TILE, A_STONE, 0.48, RA, seg=16)
    for t in (-12, 12):
        B.prism(F.ell(xc + 6, t, 4, 4, 8, -math.pi / 2, math.pi / 2), 0, 8, ST, A_STONE, 0.14, RA, simp=0, top=TILE)
    _box(B, F, xc - 5, xc + 5, -5, 5, 15, 26, ST, 0.7, RA)   # torre di crociera tozza
    for d in (-1, 1):
        for o in (-1.8, 1.8):
            _arch(B, F, xc + d * 5.05, o, 'u', 1.8, 21, 23.5, 0.75, RA, pointed=False); _arch(B, F, xc + o, d * 5.05, 'v', 1.8, 21, 23.5, 0.75, RA, pointed=False)
    B.hip(F.rect(xc - 5.6, xc + 5.6, -5.6, 5.6), 26, 6.0, TILE, 0.9, RA)
    _box(B, F, W0 - 0.8, E, -11.5, 11.5, 0, 1.2, ST2, 0.0, 'found')
    # navata alta e stretta, contrafforti, finestre
    _box(B, F, W0, xc - th, -9.5, 9.5, 0, 25, ST, 0.2, 'nave')
    _gab(B, F, W0 + 0.6, xc - th, -10.0, 10.0, 25, 9.5, 0.5, g='nave')
    s = W0 + 1.0
    while s < xc - th - 3:
        for sg in (-1, 1):
            _box(B, F, s - 1.0, s + 1.0, sg * 9.5 - 2.6 * (sg < 0), sg * 9.5 + 2.6 * (sg > 0), 0, 21, ST, 0.22, 'nave')
            _pin(B, F, s, sg * 11.4, 1.2, 21, 26, 0.24, 'nave')
            _arch(B, F, s + 4.5, sg * 9.55, 'v', 3.2, 9, 17.5, 0.26, 'nave')
        s += 9.0
    # facciata ovest nuda: timpano con due torrette
    _gab(B, F, W0, W0 + 1.6, -10.0, 10.0, 25, 11.5, 0.6, g='facade')
    for sg in (-1, 1):
        _box(B, F, W0 - 1.0, W0 + 2.0, sg * 9.6 - 1.6, sg * 9.6 + 1.6, 0, 27, ST, 0.55, 'facade'); _pin(B, F, W0 + 0.5, sg * 9.6, 2.0, 27, 35, 0.6, 'facade')
    for t in (-4.0, 0.0, 4.0): _arch(B, F, W0 - 0.05, t, 'u', 2.2, 11, 18, 0.62, 'facade')
    # coro: deambulatorio e cappelle radiali bassi, abside alta
    for i in range(7):
        a = -math.pi / 2 + math.pi * i / 6
        cs, ct = E + 15.0 * math.cos(a), 15.0 * math.sin(a)
        B.prism(F.ngon(cs, ct, 5.4, 6, math.degrees(a)), 0, 12, ST, A_STONE, 0.06, 'apse', simp=0)
        _cone(B, F, cs, ct, 5.8, 0.3, 12, 17, TILE, 0.08, 'apse', 6)
        _arch(B, F, E + 20.0 * math.cos(a), 20.0 * math.sin(a), 'u' if abs(math.cos(a)) > 0.7 else 'v', 2.2, 3, 8, 0.09, 'apse')
    for i in range(6):   # archi rampanti dell'abside
        a = -math.pi / 2 + math.pi * (i + 0.5) / 6
        ps, pt = E + 19.5 * math.cos(a), 19.5 * math.sin(a)
        _cyl(B, F, ps, pt, 1.2, 0, 22, ST, 0.14, 'apse', 8); _pin(B, F, ps, pt, 1.5, 22, 30, 0.16, 'apse')
        B.beam(F.p3(ps, pt, 20.5), F.p3(E + 11 * math.cos(a), 11 * math.sin(a), 27), 0.9, 1.1, ST3, A_STONE, 0.18, 'flyer')
    B.prism(F.ell(E, 0, 15, 15, 12, -math.pi / 2, math.pi / 2), 0, 13, ST, A_STONE, 0.1, 'apse', top=TILE, simp=0)
    B.prism(F.ell(E, 0, 11, 11, 10, -math.pi / 2, math.pi / 2), 13, 30, ST, A_STONE, 0.12, 'apse', simp=0)
    for i in range(10):   # tetto dell'abside in ardesia, a ventaglio
        a0, a1 = -math.pi / 2 + math.pi * i / 10, -math.pi / 2 + math.pi * (i + 1) / 10
        am = (a0 + a1) / 2
        _arch(B, F, E + 11 * math.cos(am), 11 * math.sin(am), 'u' if abs(math.cos(am)) > 0.7 else 'v', 1.8, 18, 25, 0.2, 'apse')
    ax, ay = F.at(E, 0)
    B.cone(ax, ay, 11.3, 0.3, 30, 40, SLATE, A_STONE, 0.22, 'apse', seg=20)
    _box(B, F, xc + th, E, -11, 11, 0, 30, ST, 0.24, 'choir'); _gab(B, F, xc + th, E, -11.3, 11.3, 30, 10, 0.3, g='choir')
    for sg in (-1, 1):
        _box(B, F, xc + th, E, sg * 11 - 6 * (sg < 0), sg * 11 + 6 * (sg > 0), 0, 13, ST, 0.15, 'choir', top=TILE)
        for k in range(4):
            s = xc + th + 3 + k * 8.5
            _flyer(B, F, s, sg * 11, sg * 18.5, 26, 21, 0.26, g='flyer')
            _arch(B, F, s + 3.5, sg * 11.05, 'v', 3.0, 16, 25, 0.28, 'choir')
    # transetto
    _box(B, F, xc - th, xc + th, -TT, TT, 0, 30, ST, 0.34, 'transept'); _gab(B, F, xc - th, xc + th, -TT, TT, 30, 10, 0.42, along='v', g='transept')
    for sg in (-1, 1):
        te = sg * (TT + 0.1)
        _arch(B, F, xc, te, 'v', 5.0, 0.2, 7, 0.45, 'transept')
        x_ = 3.6   # rosone
        for k, hw in enumerate((1.6, 3.0, 3.6, 3.6, 3.0, 1.6)):
            _box(B, F, xc - hw, xc + hw, te - 0.3, te + 0.3, 16 + k * 1.2, 17.2 + k * 1.2, DARK, 0.46, 'transept')
        for k in (-1, 1):   # due torri per testata: 6,4 m in pianta
            s = xc + k * (th - 2.6); t = sg * (TT - 2.6)
            _box(B, F, s - 3.3, s + 3.3, t - 3.3, t + 3.3, 0, 30, ST, 0.5, 'towers')
            for i in (-1, 1):
                for j in (-1, 1): _box(B, F, s + i * 3.3 - 0.7, s + i * 3.3 + 0.7, t + j * 3.3 - 0.7, t + j * 3.3 + 0.7, 0, 40 if sg > 0 else 34, ST3, 0.52, 'towers')
            top = 42 if sg > 0 else 36
            _box(B, F, s - 3.0, s + 3.0, t - 3.0, t + 3.0, 30, top, ST, 0.6, 'towers')
            for d in (-1, 1):
                _arch(B, F, s + d * 3.05, t, 'u', 2.4, 31.5, top - 4.5, 0.63, 'towers'); _arch(B, F, s, t + d * 3.05, 'v', 2.4, 31.5, top - 4.5, 0.63, 'towers')
            _box(B, F, s - 3.5, s + 3.5, t - 3.5, t + 3.5, top, top + 0.8, ST3, 0.66, 'towers')
            if sg > 0: _spire(B, F, s, t, 3.6, top + 0.8, 81.0, 0.8, g='spire')
            else: _cone(B, F, s, t, 4.0, 0.3, top + 0.8, top + 7, SLATE, 0.7, 'towers', 8)
    _cone(B, F, xc, 0, 1.6, 0.1, 39, 52, LEAD, 0.75, 'crossing')
    return B


@preset('bdx_pey_berland')
def bdx_pey_berland(ctx):
    """Tour Pey-Berland: 66 m, campanile staccato a est dell'abside; terrazza a ~50 m, guglia, statua dorata di 6 m (60-66)."""
    B, F = Builder(ctx), ctx.F
    _box(B, F, -6.5, 6.5, -6.5, 6.5, 0, 2, ST2, 0.0, 'found')
    z = 2.0
    for i, (h, hw) in enumerate(((14, 5.2), (13, 4.9), (19, 4.6))):
        _box(B, F, -hw, hw, -hw, hw, z, z + h, ST, 0.1 + 0.15 * i, 'body')
        for sx in (-1, 1):
            for sy in (-1, 1): _box(B, F, sx * hw - 0.9, sx * hw + 0.9, sy * hw - 0.9, sy * hw + 0.9, z, z + h - 1, ST3, 0.11 + 0.15 * i, 'body')
        for d in (-1, 1):
            for off in ((-1.5, 1.5) if i == 2 else (0.0,)):
                zs = z + h - (5 if i == 2 else 6)
                _arch(B, F, d * (hw + 0.02), off, 'u', 1.9, z + 4, zs, 0.14 + 0.15 * i)
                _arch(B, F, off, d * (hw + 0.02), 'v', 1.9, z + 4, zs, 0.14 + 0.15 * i)
        z += h
        _box(B, F, -hw - 0.6, hw + 0.6, -hw - 0.6, hw + 0.6, z - 0.6, z + 0.2, ST3, 0.16 + 0.15 * i, 'body')
    for sx in (-1, 1):   # z = 48: galleria con pinnacoli
        for sy in (-1, 1): _pin(B, F, sx * 4.8, sy * 4.8, 1.3, 48, 58, 0.6, 'belfry')
    _cyl(B, F, 0, 0, 3.6, 48, 52, ST, 0.62, 'belfry', 8)
    _spire(B, F, 0, 0, 3.2, 52, 60.5, 0.75, holes=2)
    # Notre-Dame d'Aquitaine, dorata (un poco piu' grossa del vero: si deve leggere)
    _cyl(B, F, 0, 0, 1.3, 59.0, 60.0, ST3, 0.9, 'lantern', 8)
    _cone(B, F, 0, 0, 2.0, 0.9, 60.0, 64.0, GOLD, 0.93, 'lantern', 10)
    _cyl(B, F, 0, 0, 0.9, 64.0, 65.4, GOLD, 0.95, 'lantern', 10)
    _cyl(B, F, 1.2, 0.4, 0.7, 62.8, 64.6, GOLD, 0.96, 'lantern', 8)   # il Bambino
    _cyl(B, F, 0, 0, 1.1, 65.4, 65.8, GOLD, 0.97, 'lantern', 10); _cone(B, F, 0, 0, 0.7, 0.05, 65.8, 66.6, GOLD, 0.98, 'lantern')
    return B


@preset('bdx_saint_michel')
def bdx_saint_michel(ctx):
    """Basilica Saint-Michel: 75 x 38 m, navata 23 m, collaterali con timpani a falde sul fianco, transetto. u = est."""
    B, F = Builder(ctx), ctx.F
    W0, E = -37.0, 30.0
    _box(B, F, W0 - 0.6, E, -17, 17, 0, 1.0, ST2, 0.0, 'found')
    _box(B, F, W0, E, -8, 8, 0, 23, ST, 0.3, 'nave'); _gab(B, F, W0, E, -8.4, 8.4, 23, 8, 0.55, roof=LEAD)
    for sg in (-1, 1):
        for k in range(7):
            s0 = W0 + 1 + k * 9.4; s1 = s0 + 8.6
            if 22 < s0 + 4 - W0 - 8 < 34: continue
            t0, t1 = sorted((sg * 8, sg * 16))
            _box(B, F, s0, s1, t0, t1, 0, 11, ST, 0.15, 'nave')
            _gab(B, F, s0, s1, t0, t1, 11, 6.5, 0.2, along='v', roof=LEAD)   # una falda per cappella: la fila di timpani
            _arch(B, F, (s0 + s1) / 2, sg * 16.05, 'v', 3.4, 3, 8.5, 0.22, 'nave')
            _box(B, F, s0 - 0.8, s0 + 0.6, sg * 16 - 1.2, sg * 16 + 1.2, 0, 14, ST3, 0.18, 'nave'); _pin(B, F, s0 - 0.1, sg * 16, 1.1, 14, 19, 0.24, 'nave')
            _arch(B, F, (s0 + s1) / 2, sg * 8.05, 'v', 2.6, 17, 20, 0.35, 'nave')
    _box(B, F, -3, 9, -19, 19, 0, 23, ST, 0.4, 'transept'); _gab(B, F, -3, 9, -19, 19, 23, 8, 0.6, along='v', roof=LEAD)
    for sg in (-1, 1):
        _arch(B, F, 3, sg * 19.1, 'v', 4.0, 0.2, 6, 0.62, 'transept'); _arch(B, F, 3, sg * 19.1, 'v', 5.0, 11, 17, 0.63, 'transept')
        for s in (-3, 9): _box(B, F, s - 0.9, s + 0.9, sg * 19 - 1, sg * 19 + 1, 0, 27, ST3, 0.58, 'transept'); _pin(B, F, s, sg * 19, 1.3, 27, 34, 0.65, 'transept')
    B.prism(F.ell(E, 0, 9, 8, 8, -math.pi / 2, math.pi / 2), 0, 22, ST, A_STONE, 0.1, 'apse', simp=0)
    x, y = F.at(E, 0); B.cone(x, y, 8.4, 0.3, 22, 29, LEAD, A_STONE, 0.5, 'roof', seg=16)
    for sg in (-1, 1): _box(B, F, E - 2, E + 3, sg * 8, sg * 14, 0, 11, ST, 0.12, 'apse', top=LEAD) if sg > 0 else _box(B, F, E - 2, E + 3, -14, -8, 0, 11, ST, 0.12, 'apse', top=LEAD)
    _arch(B, F, W0 - 0.05, 0, 'u', 6.0, 0.2, 7, 0.7, 'facade'); _arch(B, F, W0 - 0.05, 0, 'u', 7.0, 13, 17, 0.72, 'facade')
    _gab(B, F, W0, W0 + 1.5, -8.6, 8.6, 23, 9.5, 0.7, g='facade')
    for sg in (-1, 1): _box(B, F, W0 - 0.8, W0 + 1.8, sg * 8.3 - 1.3, sg * 8.3 + 1.3, 0, 26, ST3, 0.66, 'facade'); _pin(B, F, W0 + 0.5, sg * 8.3, 1.8, 26, 34, 0.75, 'facade')
    return B


@preset('bdx_fleche')
def bdx_fleche(ctx):
    """Fleche Saint-Michel, 114,6 m, staccata: base esagonale ad arconi (46 m), tre piani finestrati, tamburo, guglia traforata
    (gruppo 'spire': caduta nel 1768, rifatta 1861-69). params.spire_only = solo la guglia."""
    B, F = Builder(ctx), ctx.F
    def ring_(z0, z1, r, f, g='body', n=6):
        B.prism(F.ngon(0, 0, r, n), z0, z1, ST, A_STONE, f, g, simp=0)
    def butt(z0, z1, r, rb, f, g='body'):
        for k in range(6):
            a = math.pi / 3 * k
            _cyl(B, F, r * math.cos(a), r * math.sin(a), rb, z0, z1, ST3, f, g, 6); _pin(B, F, r * math.cos(a), r * math.sin(a), rb * 1.3, z1, z1 + 6, f, g)
    def windows(z0, zs, r, w, f, g='body'):
        ap = r * math.cos(math.pi / 6)
        for k in range(6):
            a = math.pi / 3 * k + math.pi / 6
            dirs = (math.cos(a), math.sin(a))
            for i in range(5):
                zz0 = z0 + (zs - z0) * i / 5 if i < 4 else zs
                zz1 = z0 + (zs - z0) * (i + 1) / 5 if i < 4 else zs + w
                hw = w / 2 if i < 4 else w / 4
                p, q = (ap + 0.1) * dirs[0], (ap + 0.1) * dirs[1]; tx, ty = -dirs[1], dirs[0]
                B.prism(F.poly([(p - tx * hw - dirs[0] * 0.3, q - ty * hw - dirs[1] * 0.3), (p - tx * hw + dirs[0] * 0.15, q - ty * hw + dirs[1] * 0.15),
                                (p + tx * hw + dirs[0] * 0.15, q + ty * hw + dirs[1] * 0.15), (p + tx * hw - dirs[0] * 0.3, q + ty * hw - dirs[1] * 0.3)]),
                        zz0, zz1, DARK, A_STONE, f, g, simp=0)
    if not ctx.g('spire_only', False):
        ring_(0, 2, 10.0, 0.0, 'found')
        ring_(2, 30, 7.4, 0.1); windows(3, 24, 7.4, 3.6, 0.12); butt(2, 32, 7.8, 1.4, 0.15)
        ring_(30, 31.5, 8.1, 0.2)
        ring_(31.5, 46, 6.4, 0.25); windows(34, 41, 6.4, 2.6, 0.27); butt(31.5, 46, 6.7, 1.1, 0.3)
        ring_(46, 47.2, 7.0, 0.32)
        ring_(47.2, 61, 5.5, 0.4); windows(49, 57, 5.5, 2.3, 0.42); butt(47.2, 60, 5.8, 0.85, 0.45)
        ring_(61, 62, 6.0, 0.47)
    ring_(62, 72, 4.6, 0.5, 'spire'); windows(63, 69, 4.6, 1.8, 0.52, 'spire'); butt(62, 70, 4.9, 0.7, 0.55, 'spire')
    _spire(B, F, 0, 0, 4.4, 72, 113.0, 0.8, holes=5)
    return B


@preset('bdx_saint_seurin')
def bdx_saint_seurin(ctx):
    """Saint-Seurin: basilica bassa a tre navi, facciata neoromanica a ovest, campanile romanico a portico, portale sud e
    campanile del 1540 accanto. u = est."""
    B, F = Builder(ctx), ctx.F
    W0, E = -32.0, 30.0
    _box(B, F, W0 - 0.5, E, -13, 13, 0, 1.0, ST2, 0.0, 'found')
    _box(B, F, W0, E, -7, 7, 0, 16, ST, 0.3, 'nave'); _gab(B, F, W0, E, -7.4, 7.4, 16, 5.5, 0.5, roof=TILE)
    for sg in (-1, 1):
        _box(B, F, W0 + 2, E - 4, min(sg * 7, sg * 13), max(sg * 7, sg * 13), 0, 9.5, ST, 0.2, 'nave', top=TILE)
        for k in range(7):
            s = W0 + 6 + k * 7.5
            _box(B, F, s - 0.7, s + 0.7, sg * 13 - 0.9, sg * 13 + 0.9, 0, 9, ST3, 0.25, 'nave'); _arch(B, F, s + 3.6, sg * 13.05, 'v', 1.8, 3, 6, 0.27, 'nave', pointed=False)
            _arch(B, F, s + 3.6, sg * 7.05, 'v', 1.4, 11.5, 13.5, 0.4, 'nave', pointed=False)
    for t, r in ((0, 6.5), (-9.5, 3.5), (9.5, 3.5)):
        B.prism(F.ell(E if not t else E - 4, t, r, r, 8, -math.pi / 2, math.pi / 2), 0, 14 if not t else 8, ST, A_STONE, 0.1, 'apse', top=TILE, simp=0)
    # facciata neoromanica + campanile
    _box(B, F, W0 - 3, W0, -9, 9, 0, 15, ST, 0.6, 'facade'); _gab(B, F, W0 - 3, W0, -9.4, 9.4, 15, 5, 0.65, roof=LEAD, g='facade')
    for t, w in ((0, 4.6), (-5.8, 2.6), (5.8, 2.6)): _arch(B, F, W0 - 3.05, t, 'u', w, 0.2, 5.5, 0.66, 'facade', pointed=False)
    for t in (-6, -3, 0, 3, 6): _arch(B, F, W0 - 3.05, t, 'u', 1.5, 9.5, 12, 0.68, 'facade', pointed=False)
    _box(B, F, W0 + 0.5, W0 + 8.5, -4, 4, 0, 31, ST, 0.75, 'towers')
    for d in (-1, 1):
        for o in (-1.6, 1.6):
            _arch(B, F, W0 + 4.5 + d * 4.05, o, 'u', 1.8, 24, 27.5, 0.78, 'towers', pointed=False); _arch(B, F, W0 + 4.5 + o, d * 4.05, 'v', 1.8, 24, 27.5, 0.78, 'towers', pointed=False)
    x, y = F.at(W0 + 4.5, 0); B.hip(F.rect(W0, W0 + 9, -4.5, 4.5), 31, 6, TILE, 0.85)
    # portico sud + campanile del 1540
    _box(B, F, -8, 2, -18, -13, 0, 9, ST3, 0.5, 'portal'); _gab(B, F, -8, 2, -18, -13, 9, 3.5, 0.55, along='v', roof=LEAD)
    _arch(B, F, -3, -18.05, 'v', 4.5, 0.2, 4.5, 0.56, 'portal')
    _box(B, F, 4, 10, -20, -14, 0, 27, ST, 0.7, 'towers')
    for d in (-1, 1): _arch(B, F, 7 + d * 3.05, -17, 'u', 1.8, 19, 23, 0.72, 'towers'); _arch(B, F, 7, -17 + d * 3.05, 'v', 1.8, 19, 23, 0.72, 'towers')
    _cone(B, F, 7, -17, 3.6, 0.2, 27, 34, SLATE, 0.9, 'roof', 8)
    return B


@preset('bdx_sainte_croix')
def bdx_sainte_croix(ctx):
    """Abbaziale Sainte-Croix: facciata romanica a ovest ad arcate, torre sud antica e torre nord aggiunta da Abadie
    (gruppo 'north_tower'). u = est."""
    B, F = Builder(ctx), ctx.F
    W0, E = -30.0, 27.0
    _box(B, F, W0 - 0.5, E, -12, 12, 0, 1.0, ST2, 0.0, 'found')
    _box(B, F, W0, E, -7.5, 7.5, 0, 18, ST, 0.3, 'nave'); _gab(B, F, W0, E, -7.9, 7.9, 18, 6, 0.5, roof=TILE)
    for sg in (-1, 1):
        _box(B, F, W0 + 3, E - 3, min(sg * 7.5, sg * 12.5), max(sg * 7.5, sg * 12.5), 0, 10, ST, 0.2, 'nave', top=TILE)
        for k in range(6):
            s = W0 + 10 + k * 7.5
            _box(B, F, s - 0.6, s + 0.6, sg * 12.5 - 0.8, sg * 12.5 + 0.8, 0, 9.5, ST3, 0.25, 'nave'); _arch(B, F, s + 3.6, sg * 12.55, 'v', 1.8, 3, 6.5, 0.27, 'nave', pointed=False)
    _box(B, F, 6, 16, -17, 17, 0, 17, ST, 0.35, 'transept'); _gab(B, F, 6, 16, -17, 17, 17, 6, 0.45, along='v', roof=TILE)
    B.prism(F.ell(E, 0, 7, 7, 8, -math.pi / 2, math.pi / 2), 0, 15, ST, A_STONE, 0.1, 'apse', top=TILE, simp=0)
    # facciata
    _box(B, F, W0 - 2, W0, -8, 8, 0, 19, ST3, 0.6, 'facade'); _gab(B, F, W0 - 2, W0, -8, 8, 19, 5.5, 0.65, roof=LEAD, g='facade')
    for t, w in ((0, 5.0), (-5.6, 2.8), (5.6, 2.8)): _arch(B, F, W0 - 2.05, t, 'u', w, 0.2, 5.5, 0.66, 'facade', pointed=False)
    for t in (-6, -3, 0, 3, 6): _arch(B, F, W0 - 2.05, t, 'u', 1.8, 11, 14, 0.68, 'facade', pointed=False)
    for sg, g in ((-1, 'towers'), (1, 'north_tower')):
        t = sg * 11.6
        _box(B, F, W0 - 2.5, W0 + 5.5, t - 4, t + 4, 0, 33, ST, 0.75, g)
        for z in (10, 17, 24):
            _box(B, F, W0 - 2.9, W0 + 5.9, t - 4.4, t + 4.4, z - 0.5, z + 0.2, ST3, 0.77, g)
        for z in (12, 19, 26):
            for o in (-1.7, 1.7):
                _arch(B, F, W0 - 2.55, t + o, 'u', 1.7, z, z + 2.8, 0.8, g, pointed=False); _arch(B, F, W0 + 1.5 + o, t + sg * 4.05, 'v', 1.7, z, z + 2.8, 0.8, g, pointed=False)
        B.prism(F.ngon(W0 + 1.5, t, 4.0, 8, 22.5), 33, 35, ST, A_STONE, 0.85, g, simp=0)
        _cone(B, F, W0 + 1.5, t, 4.2, 0.2, 35, 43, ST2, 0.9, g, 8)
    return B


@preset('bdx_grosse_cloche')
def bdx_grosse_cloche(ctx):
    """Grosse Cloche: due torri tonde di 40 m a pepiniere, arco sulla rue Saint-James, sopra la cella aperta con la campana,
    orologio sui due lati, leopardo dorato. u = lungo la facciata (torri), v = attraverso (la strada)."""
    B, F = Builder(ctx), ctx.F
    R, X = 4.6, 9.4
    for sg in (-1, 1):
        _cyl(B, F, sg * X, 0, R + 0.5, 0, 2, ST2, 0.0, 'found', 20)
        _cyl(B, F, sg * X, 0, R, 2, 29, ST, 0.3, 'towers', 20)
        for z in (11, 20): _cyl(B, F, sg * X, 0, R + 0.25, z, z + 0.6, ST3, 0.32, 'towers', 20)
        for z in (7, 15, 23):
            for d in (-1, 1): _arch(B, F, sg * X, d * R, 'v', 1.1, z, z + 1.8, 0.34, 'towers')
        _cyl(B, F, sg * X, 0, R + 0.7, 29, 30.2, ST3, 0.5, 'merlons', 20)
        for k in range(10):
            a = 2 * math.pi * k / 10
            _cyl(B, F, sg * X + (R + 0.35) * math.cos(a), (R + 0.35) * math.sin(a), 0.65, 30.2, 31.6, ST3, 0.52, 'merlons', 4)
        _cyl(B, F, sg * X, 0, R - 1.0, 30.2, 32, ST, 0.55, 'roof', 20)
        _cone(B, F, sg * X, 0, R - 0.4, 0.15, 32, 41, SLATE, 0.7, 'roof', 20)
        _cyl(B, F, sg * X, 0, 0.25, 40.5, 42.5, GOLD, 0.72, 'roof', 4)
    x0 = X - R + 0.3
    # corpo sopra l'arco (da 10 a 17 m) e arco vero (passaggio vuoto)
    for i in range(6):
        k = (i + 0.5) / 6; hw = x0 * math.sqrt(1 - k * k)
        for sg in (-1, 1): _box(B, F, min(sg * hw, sg * x0), max(sg * hw, sg * x0), -3.2, 3.2, 7 + 0.7 * i, 7.7 + 0.7 * i, ST, 0.4, 'body')
    for sg in (-1, 1): _box(B, F, min(sg * 3.6, sg * x0), max(sg * 3.6, sg * x0), -3.2, 3.2, 0, 7, ST, 0.35, 'body')
    _box(B, F, -x0, x0, -3.2, 3.2, 11.2, 16, ST, 0.45, 'body'); _box(B, F, -x0, x0, -3.6, 3.6, 16, 16.8, ST3, 0.48, 'body')
    # cella della campana: due pilastri e architrave, vuota in mezzo
    for sg in (-1, 1): _box(B, F, min(sg * 3.4, sg * x0), max(sg * 3.4, sg * x0), -2.6, 2.6, 16.8, 25, ST, 0.55, 'belfry')
    _box(B, F, -x0, x0, -2.8, 2.8, 25, 27, ST, 0.62, 'belfry')
    _box(B, F, -3.4, 3.4, -0.25, 0.25, 23.6, 24.1, DARK, 0.63, 'belfry')   # giogo
    _cone(B, F, 0, 0, 2.2, 1.0, 19.2, 22.4, '#5a4a32', 0.64, 'belfry', 16); _cyl(B, F, 0, 0, 1.0, 22.4, 23.6, '#5a4a32', 0.65, 'belfry', 12)
    for i, hw in enumerate((4.6, 3.6, 2.5, 1.4)):
        _box(B, F, -hw, hw, -2.6, 2.6, 27 + i * 1.3, 28.3 + i * 1.3, ST, 0.66, 'crown')
    for d in (-1, 1):   # orologio
        for k, hw in enumerate((0.8, 1.4, 1.6, 1.4, 0.8)):
            _box(B, F, -hw, hw, d * 3.25 - 0.2, d * 3.25 + 0.2, 11.8 + k * 0.7, 12.5 + k * 0.7, '#ece7da', 0.67, 'clock')
        _box(B, F, -0.12, 0.12, d * 3.5 - 0.1, d * 3.5 + 0.1, 13.5, 14.9, DARK, 0.68, 'clock'); _box(B, F, -0.1, 0.9, d * 3.5 - 0.1, d * 3.5 + 0.1, 13.4, 13.65, DARK, 0.68, 'clock')
    _cyl(B, F, 0, 0, 0.18, 32.2, 34, DARK, 0.9, 'crown', 4)
    _box(B, F, -1.2, 1.2, -0.2, 0.2, 34, 35, GOLD, 0.95, 'crown'); _box(B, F, 0.7, 1.6, -0.2, 0.2, 35, 35.8, GOLD, 0.96, 'crown')
    return B


@preset('bdx_porte_cailhau')
def bdx_porte_cailhau(ctx):
    """Porte Cailhau, 35 m: torre rettangolare con arco, torrette angolari, caditoie, tetto ripidissimo in ardesia e abbaini.
    u = lungo il quai, v = attraverso il passaggio (-v = fiume se u punta a nord)."""
    B, F = Builder(ctx), ctx.F
    for sg in (-1, 1):
        _box(B, F, min(sg * 2.8, sg * 6.5), max(sg * 2.8, sg * 6.5), -4.5, 4.5, 0, 7, ST, 0.15, 'body')
    for i in range(4):
        k = (i + 0.5) / 4; hw = 2.8 * math.sqrt(1 - k * k)
        for sg in (-1, 1): _box(B, F, min(sg * hw, sg * 2.8), max(sg * hw, sg * 2.8), -4.5, 4.5, 4 + i * 0.75, 4.75 + i * 0.75, ST, 0.16, 'body')
    _box(B, F, -6.5, 6.5, -4.5, 4.5, 7, 21, ST, 0.3, 'body')
    for d in (-1, 1):
        for s, z in ((0, 9.5), (-3.6, 15), (0, 15), (3.6, 15)):
            _arch(B, F, s, d * 4.55, 'v', 2.0, z, z + 2.6, 0.35, 'body', pointed=False)
    _box(B, F, -7.1, 7.1, -5.1, 5.1, 21, 22.4, ST3, 0.45, 'merlons')
    for k in range(9):
        s = -6.4 + k * 1.6
        for d in (-1, 1): _box(B, F, s - 0.3, s + 0.3, d * 4.8 - 0.35, d * 4.8 + 0.35, 19.8, 21, DARK, 0.44, 'merlons')
    for sx in (-1, 1):
        for sy in (-1, 1):
            _cyl(B, F, sx * 6.3, sy * 4.3, 1.7, 8, 25, ST, 0.5, 'towers', 12); _cone(B, F, sx * 6.3, sy * 4.3, 2.1, 0.1, 25, 31.5, SLATE, 0.7, 'towers', 12)
    B.hip(F.rect(-6.2, 6.2, -4.4, 4.4), 22.4, 12.0, SLATE, 0.65)
    for d in (-1, 1):
        _box(B, F, -1.6, 1.6, d * 3.9 - 0.7, d * 3.9 + 0.7, 22.4, 27, ST3, 0.75, 'roof'); _gab(B, F, -1.7, 1.7, d * 3.9 - 0.8, d * 3.9 + 0.8, 27, 2.6, 0.78, along='v', c=ST3)
        _arch(B, F, 0, d * 4.65, 'v', 1.4, 23.3, 25.3, 0.8, 'roof', pointed=False)
    _cyl(B, F, 0, 0, 0.3, 34, 36, GOLD, 0.95, 'crown', 4)
    return B


@preset('bdx_grand_theatre')
def bdx_grand_theatre(ctx):
    """Grand Theatre: 88 x 47 m, portico di 12 colonne corinzie a ovest, 12 statue sul cornicione, fianchi ad arcate,
    tetto in metallo grigio con la torre scenica. u = est (facciata a -u)."""
    B, F = Builder(ctx), ctx.F
    L, H = 44.0, 23.5
    _box(B, F, -L - 4, L + 0.5, -24.5, 24.5, 0, 1.2, ST2, 0.0, 'found')
    _box(B, F, -L + 6, L, -22, 22, 1.2, 18, ST, 0.3, 'body')
    for sg in (-1, 1):   # arcate e lesene sui fianchi
        for k in range(14):
            s = -L + 11 + k * 5.6
            _arch(B, F, s, sg * 22.05, 'v', 2.6, 1.3, 5.5, 0.32, 'body', pointed=False)
            _box(B, F, s - 0.9, s + 0.9, sg * 22 - 0.25, sg * 22 + 0.25, 9, 14, DARK, 0.34, 'body')
            _box(B, F, s + 2.2, s + 3.4, sg * 22.2 - 0.4, sg * 22.2 + 0.4, 7.5, 17, ST3, 0.36, 'body')
    for k in range(7): _arch(B, F, L + 0.05, -16.5 + k * 5.5, 'u', 2.6, 1.3, 5.5, 0.37, 'body', pointed=False)
    # portico: parete di fondo, 12 colonne, trabeazione
    for k in range(9): _arch(B, F, -L + 6 - 0.05, -18 + k * 4.5, 'u', 2.4, 1.3, 6, 0.38, 'portal', pointed=False)
    for i in range(12):
        t = -21.6 + i * 43.2 / 11
        _box(B, F, -L - 1.4, -L + 1.4, t - 1.3, t + 1.3, 1.2, 2.2, ST2, 0.4, 'portal')
        _cyl(B, F, -L, t, 1.0, 2.2, 15.6, ST3, 0.5, 'portal', 14)
        _box(B, F, -L - 1.3, -L + 1.3, t - 1.25, t + 1.25, 15.6, 17, ST3, 0.55, 'portal')
    _box(B, F, -L - 1.6, -L + 6, -23, 23, 17, 19.6, ST, 0.6, 'roof')
    _box(B, F, -L - 2.2, L + 0.6, -23.4, 23.4, 19.6, 20.5, ST3, 0.65, 'roof')
    _box(B, F, -L + 6, L, -22, 22, 18, 19.6, ST, 0.62, 'roof')
    _box(B, F, -L - 0.6, L - 0.4, -22, 22, 20.5, H, ST, 0.7, 'roof')
    for i in range(12):   # statue
        t = -21.6 + i * 43.2 / 11
        _box(B, F, -L - 1.7, -L - 0.5, t - 0.6, t + 0.6, 20.5, 21.4, ST2, 0.75, 'statues')
        _cone(B, F, -L - 1.1, t, 0.75, 0.35, 21.4, 23.4, ST3, 0.76, 'statues', 8); _cyl(B, F, -L - 1.1, t, 0.4, 23.4, 24.2, ST3, 0.77, 'statues', 8)
    B.hip(F.rect(-L + 1, L - 1, -21, 21), H, 5.0, LEAD, 0.85)
    _box(B, F, 8, 30, -12, 12, H, 29, ST, 0.9, 'roof'); B.hip(F.rect(7.5, 30.5, -12.5, 12.5), 29, 4.5, LEAD, 0.95)
    return B


@preset('bdx_bourse')
def bdx_bourse(ctx):
    """Place de la Bourse (Gabriel): due palazzi a mansarda e il padiglione centrale, piazza aperta verso il fiume (-v),
    fontana delle Tre Grazie (gruppo 'fountain', 1869) e miroir d'eau (gruppo 'mirror', 2006). u = lungo il quai."""
    B, F = Builder(ctx), ctx.F
    def wing(s0, s1, t0, t1, f, front='v', ft=None):
        _box(B, F, s0, s1, t0, t1, 0, 15, ST, f, 'body')
        _box(B, F, s0 - 0.3, s1 + 0.3, t0 - 0.3, t1 + 0.3, 6.2, 7, ST3, f + 0.02, 'body'); _box(B, F, s0 - 0.5, s1 + 0.5, t0 - 0.5, t1 + 0.5, 15, 16, ST3, f + 0.2, 'body')
        for d, t in ((-1, t0), (1, t1)):
            n = max(1, int((s1 - s0) / 4.2))
            for i in range(n):
                s = s0 + (i + 0.5) * (s1 - s0) / n
                _arch(B, F, s, t + d * 0.05, 'v', 2.4, 0.2, 4.0, f + 0.05, 'body', pointed=False, d=0.25)
                _box(B, F, s - 0.8, s + 0.8, t - 0.2 + d * 0.05, t + 0.2 + d * 0.05, 8.2, 13.6, DARK, f + 0.06, 'body')
        for d, s in ((-1, s0), (1, s1)):
            n = max(1, int((t1 - t0) / 4.2))
            for i in range(n):
                t = t0 + (i + 0.5) * (t1 - t0) / n
                _arch(B, F, s + d * 0.05, t, 'u', 2.4, 0.2, 4.0, f + 0.07, 'body', pointed=False, d=0.25)
                _box(B, F, s - 0.2 + d * 0.05, s + 0.2 + d * 0.05, t - 0.8, t + 0.8, 8.2, 13.6, DARK, f + 0.08, 'body')
        # mansarda ripida in ardesia con abbaini
        B.hip(F.rect(s0, s1, t0, t1), 16, 7.5, SLATE, f + 0.3)
        n = max(1, int((s1 - s0) / 7))
        for i in range(n):
            s = s0 + (i + 0.5) * (s1 - s0) / n
            for t in (t0 + 1.0, t1 - 1.0): _box(B, F, s - 0.8, s + 0.8, t - 0.7, t + 0.7, 16, 19, ST3, f + 0.32, 'roof')
    # ali lungo il fiume + ali di ritorno: due palazzi a L che abbracciano la piazza
    for sg in (-1, 1):
        wing(*sorted((sg * 26, sg * 68)), -6, 10, 0.1 if sg < 0 else 0.3)
        wing(*sorted((sg * 52, sg * 68)), 10, 34, 0.15 if sg < 0 else 0.35)
    wing(-12, 12, 18, 33, 0.5)                                        # padiglione centrale, in fondo alla piazza
    _gab(B, F, -6, 6, 17, 19, 16, 4.5, 0.85, c=ST3, roof=SLATE)
    _cyl(B, F, 0, 0, 7.5, 0, 0.9, ST2, 0.9, 'fountain', 24); _cyl(B, F, 0, 0, 6.6, 0.9, 1.05, '#7d939a', 0.91, 'fountain', 24)
    _cyl(B, F, 0, 0, 1.6, 0.9, 3.6, ST3, 0.93, 'fountain', 8); _cyl(B, F, 0, 0, 3.0, 3.6, 4.1, ST2, 0.94, 'fountain', 16)
    for k in range(3):
        a = 2 * math.pi * k / 3
        _cone(B, F, 0.9 * math.cos(a), 0.9 * math.sin(a), 0.65, 0.3, 4.1, 6.4, BRONZE, 0.95, 'fountain'); _cyl(B, F, 0.9 * math.cos(a), 0.9 * math.sin(a), 0.4, 6.4, 7.1, BRONZE, 0.96, 'fountain', 8)
    md = float(ctx.g('mirror_t', -42.0))
    _box(B, F, -48, 48, md - 13, md + 13, 0, 0.55, '#8796a0', 0.99, 'mirror')
    return B


@preset('bdx_girondins')
def bdx_girondins(ctx):
    """Monumento ai Girondini: zoccolo con due fontane (cavalli in bronzo) a nord e sud, colonna bianca di 43 m, Genio della
    Liberta' in bronzo a 54 m. u = asse delle Quinconces."""
    B, F = Builder(ctx), ctx.F
    _box(B, F, -14, 14, -36, 36, 0, 0.8, ST2, 0.0, 'found')
    for sg in (-1, 1):
        t = sg * 21
        _cyl(B, F, 0, t, 14, 0, 2.2, ST, 0.2, 'body', 28); _cyl(B, F, 0, t, 12.8, 2.2, 2.4, '#6f8f98', 0.22, 'body', 28)
        _cyl(B, F, 0, t - sg * 3, 5.0, 2.4, 4.0, BRONZE, 0.3, 'body', 9)
        for k in (-2, -1, 1, 2):   # quadriga marina
            s, tt = k * 2.3, t + sg * (2.5 - abs(k))
            B.beam(F.p3(s, tt, 2.6), F.p3(s * 1.5, tt + sg * 3.2, 6.0), 1.1, 1.4, BRONZE, A_STONE, 0.33, 'body')
            _cyl(B, F, s * 1.5, tt + sg * 3.5, 0.7, 5.6, 7.2, BRONZE, 0.34, 'body', 6)
        _cone(B, F, 0, t - sg * 4, 1.6, 0.5, 4.0, 9.0, BRONZE, 0.36, 'body')
    _box(B, F, -8, 8, -8, 8, 0.8, 4, ST2, 0.4, 'body'); _box(B, F, -6, 6, -6, 6, 4, 9, ST, 0.45, 'body')
    _box(B, F, -4, 4, -4, 4, 9, 15, ST3, 0.5, 'body'); _box(B, F, -4.7, 4.7, -4.7, 4.7, 15, 16, ST2, 0.52, 'body')
    for sx in (-1, 1):
        for sy in (-1, 1): _cone(B, F, sx * 5, sy * 5, 1.3, 0.4, 9, 13, BRONZE, 0.53, 'body')
    _cyl(B, F, 0, 0, 2.6, 16, 18, ST3, 0.55, 'shaft', 20)
    _cone(B, F, 0, 0, 2.1, 1.75, 18, 44, '#e4e0d4', 0.7, 'shaft', 20)
    for z in (27, 36): _cyl(B, F, 0, 0, 2.2, z, z + 0.8, ST2, 0.72, 'shaft', 20)
    _cyl(B, F, 0, 0, 2.6, 44, 45.5, ST3, 0.8, 'top', 8); _cyl(B, F, 0, 0, 3.2, 45.5, 46.3, ST3, 0.82, 'top', 8)
    _cyl(B, F, 0, 0, 1.2, 46.3, 47.6, GOLD, 0.85, 'top', 12)
    _cone(B, F, 0, 0, 1.0, 0.55, 47.6, 51.5, BRONZE, 0.9, 'top', 8); _cyl(B, F, 0, 0, 0.55, 51.5, 52.8, BRONZE, 0.92, 'top', 8)
    for sg in (-1, 1): B.beam(F.p3(0, 0, 50.0), F.p3(0, sg * 3.4, 53.6), 0.7, 1.2, BRONZE, A_STONE, 0.95, 'top')   # ali
    B.beam(F.p3(0, 0, 51.2), F.p3(1.6, 0, 54.0), 0.45, 0.45, BRONZE, A_STONE, 0.96, 'top')
    return B


@preset('bdx_pont_pierre')
def bdx_pont_pierre(ctx):
    """Pont de pierre: 17 archi in mattoni con ghiere di pietra, pile con rostri e medaglioni bianchi, lampioni. Usa lm.line."""
    B = Builder(ctx)
    (x0, y0), (x1, y1) = ctx.line[0], ctx.line[-1]
    L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; vx, vy = -uy, ux
    n = int(ctx.g('n', 17)); hw = float(ctx.g('w', 19.0)) / 2; dz = float(ctx.g('deck_z', 7.0))
    span = L / n; pw = 4.2
    def P(s, t): return (x0 + ux * s + vx * t, y0 + uy * s + vy * t)
    def quad(s0, s1, t0, t1, z0, z1, c, f, g):
        B.prism([list(P(s0, t0)), list(P(s1, t0)), list(P(s1, t1)), list(P(s0, t1))], z0, z1, c, A_STONE, f, g, simp=0)
    for i in range(n + 1):
        s = i * span; f = 0.05 + 0.4 * i / n
        quad(s - pw / 2, s + pw / 2, -hw, hw, -2.5, 1.2, ST, f, 'piers')
        for sg in (-1, 1):
            x, y = P(s, sg * hw); B.cyl(x, y, pw / 2, -2.5, 1.2, ST, A_STONE, f, 'piers', 12)
            B.cone(x, y, pw / 2, 0.4, 1.2, 2.6, ST3, A_STONE, f, 'piers', 12)
        quad(s - pw / 2, s + pw / 2, -hw + 0.3, hw - 0.3, 1.2, dz - 1.2, BRICK, f + 0.02, 'piers')
        for sg in (-1, 1):   # medaglione bianco
            x, y = P(s, sg * (hw - 0.2)); B.beam((x - vx * sg * 0.3, y - vy * sg * 0.3, dz - 2.6), (x + vx * sg * 0.3, y + vy * sg * 0.3, dz - 2.6), 1.8, 1.8, '#e9e5da', A_STONE, f + 0.03, 'piers')
    k = 8
    for i in range(n):
        a, b = i * span + pw / 2, (i + 1) * span - pw / 2; f = 0.5 + 0.35 * i / n
        sm, r = (a + b) / 2, (b - a) / 2
        for j in range(k):
            s0, s1 = a + (b - a) * j / k, a + (b - a) * (j + 1) / k
            q = max(abs(s0 - sm), abs(s1 - sm)) if j not in (k // 2 - 1, k // 2) else r / k
            z = 0.2 + (dz - 2.6) * math.sqrt(max(0.0, 1 - (q / r) ** 2))   # intradosso
            quad(s0, s1, -hw + 0.3, hw - 0.3, z, dz - 1.2, BRICK, f, 'arches')
        for sg in (-1, 1):   # ghiera di pietra
            pts = [(sm - r * math.cos(math.pi * j / 10), 0.2 + (dz - 2.4) * math.sin(math.pi * j / 10)) for j in range(11)]
            for (sa, za), (sb, zb) in zip(pts, pts[1:]):
                B.beam((*P(sa, sg * (hw - 0.1)), za), (*P(sb, sg * (hw - 0.1)), zb), 0.5, 0.9, ST3, A_STONE, f + 0.02, 'arches')
    quad(0, L, -hw - 0.6, hw + 0.6, dz - 1.2, dz - 0.4, ST3, 0.9, 'deck')
    quad(0, L, -hw, hw, dz - 0.4, dz, '#8f8a80', 0.92, 'deck')
    for sg in (-1, 1): quad(0, L, sg * hw - 0.3, sg * hw + 0.3, dz, dz + 1.1, ST, 0.94, 'deck')
    for i in range(1, n):
        for sg in (-1, 1):
            x, y = P(i * span, sg * (hw - 0.2)); B.cyl(x, y, 0.22, dz, dz + 5.5, DARK, A_STONE, 0.97, 'deck', 6); B.cyl(x, y, 0.65, dz + 5.5, dz + 6.4, '#e8dcb0', A_STONE, 0.98, 'deck', 8)
    return B


@preset('bdx_gallien')
def bdx_gallien(ctx):
    """Palais Gallien: anfiteatro 132 x 111 m (arena 70 x 47), alto 25 m: muro ad arcate in pietra con fasce di laterizio,
    gradinate di legno. u = asse maggiore."""
    B, F = Builder(ctx), ctx.F
    A, Bb, H, n = 66.0, 55.5, 25.0, 48
    for i, (k0, k1, z) in enumerate(((0.56, 0.65, 4.0), (0.65, 0.75, 7.5), (0.75, 0.85, 11.0), (0.85, 0.93, 14.5))):
        B.sectors(F, A * k1, Bb * k1, A * k0, Bb * k0, 0, z, '#a8957a' if i % 2 else '#9d8b72', A_STONE, 0.2 + 0.08 * i, 'tiers', n=n)
    for z0, z1, c, f in ((0, 6, ST, 0.5), (6, 7.3, BRICK, 0.55), (7.3, 13.5, ST, 0.6), (13.5, 14.8, BRICK, 0.65), (14.8, 20.5, ST, 0.7), (20.5, 21.6, BRICK, 0.75), (21.6, H, ST, 0.85)):
        B.sectors(F, A, Bb, A - 3.5, Bb - 3.2, z0, z1, c, A_STONE, f, 'ring', n=n)
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        s, t = (A + 0.1) * math.cos(a), (Bb + 0.1) * math.sin(a)
        face = 'u' if abs(math.cos(a)) > 0.72 else 'v'
        if i % (n // 2) == 0: _arch(B, F, s, t, face, 6.0, 0.2, 9, 0.87, 'ring', pointed=False, d=0.7)
        else: _arch(B, F, s, t, face, 3.2, 0.3, 3.8, 0.87, 'ring', pointed=False, d=0.6)
        for z in (8.2, 15.7): _arch(B, F, s, t, face, 2.6, z, z + 2.6, 0.9, 'ring', pointed=False, d=0.6)
    return B


@preset('bdx_gallien_gate')
def bdx_gallien_gate(ctx):
    """I resti di oggi: la porta di nord-ovest (due ordini di arcate, timpano rotto) e un tratto di muro curvo."""
    B, F = Builder(ctx), ctx.F
    for t0, t1 in ((-9, -3.2), (3.2, 9)): _box(B, F, -1.8, 1.8, t0, t1, 0, 10, ST, 0.2, 'body')
    for i in range(5):
        k = (i + 0.5) / 5; hw = 3.2 * math.sqrt(1 - k * k)
        for sg in (-1, 1): _box(B, F, -1.8, 1.8, min(sg * hw, sg * 3.2), max(sg * hw, sg * 3.2), 7 + 0.64 * i, 7.64 + 0.64 * i, ST, 0.4, 'body')
    _box(B, F, -2.0, 2.0, -9.2, 9.2, 10, 11.4, BRICK, 0.5, 'body')
    for t in (-7.5, -2.5, 2.5, 7.5): _box(B, F, -1.6, 1.6, t - 1.2, t + 1.2, 11.4, 17, ST, 0.7, 'top')
    _box(B, F, -1.6, 1.6, -8.7, 8.7, 17, 18.2, BRICK, 0.8, 'top')
    for t, z in ((-6, 21), (-2, 20), (2, 22), (6, 19.5)): _box(B, F, -1.5, 1.5, t - 2, t + 2, 18.2, z, ST, 0.9, 'top')
    for t in (-6.2, 6.2):
        for d in (-1, 1): _arch(B, F, d * 1.85, t, 'u', 2.0, 0.2, 4, 0.95, 'body', pointed=False, d=0.12)
    for i in range(1, 6):   # muro curvo adiacente
        a = i * 0.17
        s, t = 30 * (1 - math.cos(a)), -9 - 30 * math.sin(a)
        _cyl(B, F, s, t, 2.4, 0, 12 - i * 1.3, ST, 0.3, 'body', 8); _cyl(B, F, s, t, 2.6, 4, 4.8, BRICK, 0.35, 'body', 8)
    return B


@preset('bdx_cite_vin')
def bdx_cite_vin(ctx):
    """Cite du Vin: corpo curvo basso che sale in una torre a decanter di 55 m, alluminio e vetro oro pallido / grigio,
    belvedere scuro a 35 m."""
    B, F = Builder(ctx), ctx.F
    GD, SI, GL = '#bdb293', '#b4b6b1', '#515e63'
    for i in range(10):   # base a goccia che si ritira
        z0, z1 = i * 1.8, (i + 1) * 1.8; k = i / 10
        B.prism(F.ell(-6 + 12 * k, 0, 42 * (1 - 0.45 * k * k), 26 * (1 - 0.4 * k * k), 40), z0, z1, GD if i % 3 else SI, A_STONE, 0.02 + 0.13 * k, 'body', top=SI, simp=0)
    N = 24
    for i in range(N):   # torre: si strozza e si gonfia, il centro ruota
        k = i / N; z0, z1 = 18 + i * 1.5, 18 + (i + 1) * 1.5
        r = 13.5 - 5.0 * math.sin(math.pi * min(k * 1.25, 1.0)) + (1.5 if k > 0.7 else 0)
        if k > 0.8: r *= math.sqrt(max(0.05, 1 - ((k - 0.8) / 0.21) ** 2))
        a = k * 3.6
        c = GL if 34 <= z0 < 37 else (GD if (i // 2) % 2 == 0 else SI)
        B.prism(F.ell(10 + 3.2 * math.cos(a), 3.2 * math.sin(a), r, r * 0.86, 28), z0, z1, c, A_STONE, 0.18 + 0.27 * k, 'shell', top=GD, simp=0)
    _cyl(B, F, 10, 0, 0.3, 54, 56, SI, 1.0, 'shell', 4)
    return B


@preset('bdx_citadel')
def bdx_citadel(ctx):
    """Chateau Trompette di Vauban: cinta a stella con baluardi in pietra chiara, terrapieno erboso, caserme in ardesia."""
    B, F = Builder(ctx), ctx.F
    R = float(ctx.g('r', 165.0)); H = 11.0
    pts = []
    for i in range(5):   # pentagono bastionato
        a = math.radians(90 + 72 * i)
        for da, k in ((-27, 0.66), (-15, 0.86), (0, 1.0), (15, 0.86), (27, 0.66)):
            pts.append((R * k * math.cos(a + math.radians(da)), R * k * math.sin(a + math.radians(da))))
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        B.beam(F.p3(x0, y0, H / 2), F.p3(x1, y1, H / 2), 5.0, H, ST, A_STONE, 0.15, 'walls')
        B.beam(F.p3(x0, y0, H + 0.4), F.p3(x1, y1, H + 0.4), 5.8, 0.8, ST3, A_STONE, 0.2, 'walls')
    for i in range(5):
        a = math.radians(90 + 72 * i)
        _cone(B, F, R * 0.97 * math.cos(a), R * 0.97 * math.sin(a), 3.0, 0.2, H, H + 8, SLATE, 0.3, 'towers', 8)
    B.prism(F.ngon(0, 0, R * 0.62, 5, 90), 0, 0.6, '#b9ae94', A_STONE, 0.05, 'found', simp=0)
    for i in range(5):   # caserme attorno alla piazza d'armi
        a = math.radians(90 + 72 * i + 36); cx, cy = R * 0.4 * math.cos(a), R * 0.4 * math.sin(a)
        tx, ty = -math.sin(a), math.cos(a); nx, ny = math.cos(a), math.sin(a); hl, hw = R * 0.2, 7.0
        q = F.poly([(cx + tx * sl * hl + nx * sn * hw, cy + ty * sl * hl + ny * sn * hw) for sl, sn in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        B.prism(q, 0, 10, ST, A_STONE, 0.38, 'keep', simp=0); B.hip(q, 10, 5.5, SLATE, 0.45)
    _cyl(B, F, 0, 0, 0.4, 0.6, 18, DARK, 1.0, 'keep', 4)
    return B


@preset('bdx_sub_base')
def bdx_sub_base(ctx):
    """Base sottomarina: 245 x 162 m, 20 m, 11 alveoli sul bacino (-v), tetto spesso a travi (Fangrost), bunker annesso
    48 x 73 a nord-ovest. u = lungo il bacino."""
    B, F = Builder(ctx), ctx.F
    C, C2, C3, DK = '#8f8e88', '#77766f', '#a5a39a', '#22262a'
    A, D, H = 122.5, 81.0, 20.0
    _box(B, F, -A, A, -D + 22, D, -3, 14, C, 0.1, 'body')
    step = 2 * A / 11
    for i in range(12):   # setti fra gli alveoli, sporgenti nel bacino
        s = -A + i * step
        _box(B, F, max(-A, s - 3.6), min(A, s + 3.6), -D, -D + 22, -3, 14, C3, 0.2, 'body')
    for i in range(11):
        s0, s1 = -A + i * step + 3.6, -A + (i + 1) * step - 3.6
        _box(B, F, s0, s1, -D + 21.4, -D + 21.9, -1.4, 11.5, DK, 0.25, 'pens')     # buio in fondo all'alveolo
        _box(B, F, s0, s1, -D, -D + 22, -1.45, -1.3, DK, 0.22, 'pens')             # acqua scura dentro
        _box(B, F, s0, s1, -D + 1.5, -D + 22, 11.5, 14, C2, 0.3, 'pens')           # architrave arretrata
    _box(B, F, -A - 1.5, A + 1.5, -D - 1.5, D + 1.5, 14, H - 3.5, C, 0.4, 'roof')
    for k in range(int(2 * A / 7)):   # feritoie sotto il tetto
        s = -A + 4 + k * 7
        if s < A - 2:
            for t in (-D - 1.6, D + 1.6): _box(B, F, s, s + 2.2, t - 0.15, t + 0.15, 14.8, 15.8, DK, 0.42, 'roof')
    _box(B, F, -A - 3.5, A + 3.5, -D - 3.5, D + 3.5, H - 3.5, H, C2, 0.5, 'roof')
    k = -A + 2
    while k < A:   # griglia di travi sul tetto
        _box(B, F, k, k + 3.0, -D - 2, D * 0.55, H, H + 2.2, C3, 0.65, 'roof'); k += 8.5
    for t in (-D + 4, -20, D * 0.5): _box(B, F, -A - 1, A + 1, t - 1.6, t + 1.6, H + 2.2, H + 3.0, C, 0.75, 'roof')
    _box(B, F, -A - 48, -A - 3.5, 8, D, -3, 17, C3, 0.6, 'annex'); _box(B, F, -A - 49.5, -A - 3.5, 6.5, D + 1.5, 17, 20, C2, 0.7, 'annex')
    for j in range(5): _box(B, F, -A - 48.2, -A - 47.8, 16 + j * 13, 22 + j * 13, 6, 9, DK, 0.72, 'annex')
    return B


@preset('bdx_chaban')
def bdx_chaban(ctx):
    """Pont Jacques Chaban-Delmas: 575 m, 4 piloni di 77 m su isolotti, campata mobile di 117 m (mostrata sollevata).
    Usa lm.line (centro = meta' del fiume)."""
    B = Builder(ctx)
    (x0, y0), (x1, y1) = ctx.line[0], ctx.line[-1]
    L0 = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L0, (y1 - y0) / L0; vx, vy = -uy, ux
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    half, lift, hw, dz, up = 287.5, 58.5, float(ctx.g('w', 32.0)) / 2, 11.0, float(ctx.g('raised_z', 40.0))
    STEEL, CONC, DECK = '#c9ced3', '#b9b4a8', '#6e7278'
    def P(s, t): return (cx + ux * s + vx * t, cy + uy * s + vy * t)
    def quad(s0, s1, t0, t1, z0, z1, c, f, g):
        B.prism([list(P(s0, t0)), list(P(s1, t0)), list(P(s1, t1)), list(P(s0, t1))], z0, z1, c, A_STONE, f, g, simp=0)
    for sg in (-1, 1):
        for i in range(1, 5):   # pile delle campate d'approccio
            s = sg * (lift + 8 + i * (half - lift - 8) / 5)
            quad(s - 2.5, s + 2.5, -hw * 0.6, hw * 0.6, -2.5, dz - 2.4, CONC, 0.1 + 0.02 * i, 'piers')
        quad(*sorted((sg * lift, sg * half)), -hw, hw, dz - 2.4, dz, STEEL, 0.3, 'deck')
        quad(*sorted((sg * lift, sg * half)), -hw * 0.7, hw * 0.7, dz, dz + 0.3, DECK, 0.32, 'deck')
    for se in (-1, 1):
        for te in (-1, 1):
            s, t = se * (lift + 5), te * (hw + 3)
            x, y = P(s, t)
            B.cyl(x, y, 8.0, -2.5, 3.0, CONC, A_STONE, 0.15, 'piers', 16)
            B.cone(x, y, 4.2, 3.3, 3.0, 30, STEEL, A_STONE, 0.45, 'pylons', 10)
            B.cone(x, y, 3.3, 2.2, 30, 72, STEEL, A_STONE, 0.6, 'pylons', 10)
            B.cyl(x, y, 3.0, 72, 77, '#8d9aa6', A_STONE, 0.7, 'pylons', 10)
            for k in (-1, 1): B.beam((x, y, 70), (*P(se * (lift - 2 - 14 * (k > 0)), te * hw), up + 1), 0.7, 0.7, '#4f5a62', A_STONE, 0.9, 'cables')
    quad(-lift, lift, -hw, hw, up - 3.0, up, STEEL, 0.8, 'span')
    quad(-lift, lift, -hw * 0.7, hw * 0.7, up, up + 0.3, DECK, 0.82, 'span')
    for te in (-1, 1): quad(-lift, lift, te * hw - 0.4, te * hw + 0.4, up, up + 1.6, '#eef0f2', 0.85, 'span')
    return B


@preset('bdx_lescure')
def bdx_lescure(ctx):
    """Parc Lescure (1933-1938), oggi Stade Chaban-Delmas: prato 105x68, pista da velodromo (tolta nel 1986), tribune in cemento
    a gradoni, volte sottili senza pilastri sui due lati lunghi. Forma stilizzata (fonte: fr.wikipedia, Stade Chaban-Delmas).
    u = asse lungo del campo."""
    B, F = Builder(ctx), ctx.F
    C1, C2, CW = '#cdc9bf', '#b4b0a6', '#c3bfb4'
    B.prism(F.ell(0, 0, 100, 80, 64), 0, 0.5, '#bdb8ab', A_STONE, 0.0, 'found', simp=0)
    B.prism(F.ell(0, 0, 72, 50, 64), 0.5, 0.6, '#8d9670', A_STONE, 0.02, 'found', simp=0)      # prato attorno al campo
    for i in range(10):   # campo 105 x 68 a strisce di taglio
        _box(B, F, -52.5 + 10.5 * i, -42 + 10.5 * i, -34, 34, 0.6, 0.8, '#557a3c' if i % 2 else '#628746', 0.05, 'pitch')
    W = '#e4e4da'
    for t in (-33.5, 33.5): _box(B, F, -52.5, 52.5, t - 0.35, t + 0.35, 0.8, 0.86, W, 0.08, 'pitch')
    for x in (-52.15, 0, 52.15): _box(B, F, x - 0.35, x + 0.35, -34, 34, 0.8, 0.86, W, 0.08, 'pitch')
    B.sectors(F, 9.5, 9.5, 8.8, 8.8, 0.8, 0.86, W, A_STONE, 0.08, 'pitch', 24)
    for sg in (-1, 1):
        for x0, x1, hw in ((36.0, 52.5, 20.0),):
            for t in (-hw, hw): _box(B, F, min(sg * x0, sg * x1), max(sg * x0, sg * x1), t - 0.3, t + 0.3, 0.8, 0.86, W, 0.08, 'pitch')
            _box(B, F, sg * x0 - 0.3, sg * x0 + 0.3, -hw, hw, 0.8, 0.86, W, 0.08, 'pitch')
        for t in (-3.7, 3.7): _box(B, F, sg * 52.8 - 0.2, sg * 52.8 + 0.2, t - 0.2, t + 0.2, 0.8, 3.3, W, 0.1, 'pitch')
        _box(B, F, sg * 52.8 - 0.2, sg * 52.8 + 0.2, -3.7, 3.7, 3.1, 3.4, W, 0.12, 'pitch')
    # pista: tre fasce inclinate (piu' alta all'esterno), terracotta spenta
    for k, (a, c) in enumerate(((72.0, '#a89488'), (74.7, '#b19d90'), (77.3, '#a89488'))):
        B.sectors(F, a + 2.7, a - 19.3, a, a - 22.0, 0.5, 1.0 + 0.7 * k, c, A_STONE, 0.15, 'track', 64)
    # tribune a gradoni: 8 file; alle testate piu' basse (5 file)
    side = lambda tm: abs(math.sin(tm)) > 0.55
    for k in range(8):
        a, b = 80.0 + 2.5 * k, 58.0 + 2.75 * k
        B.sectors(F, a + 2.5, b + 2.75, a, b, 0.5, 3.0 + 2.0 * k, C1 if k % 2 == 0 else C2, A_STONE, 0.2 + 0.04 * k, 'stands', 64,
                  keep=None if k < 5 else side)
    # muro perimetrale liscio con lesene, nessuna finestra
    B.sectors(F, 101.5, 81.5, 100.0, 80.0, 0.5, 18.0, CW, A_STONE, 0.6, 'wall', 64, keep=side)
    B.sectors(F, 101.5, 81.5, 100.0, 80.0, 0.5, 12.0, CW, A_STONE, 0.6, 'wall', 64, keep=lambda tm: not side(tm))
    for i in range(48):
        a = 2 * math.pi * (i + 0.5) / 48
        x_, y_ = F.at(102.0 * math.cos(a), 82.0 * math.sin(a))
        B.cyl(x_, y_, 0.9, 0.5, 19.0 if side(a) else 13.0, C1, A_STONE, 0.65, 'wall', 6)
    # volte sottili a sbalzo, senza pilastri, sui due lati lunghi
    for i in range(12):
        s0 = -66.0 + 11.0 * i; m = s0 + 5.5
        tout = 80.0 * math.sqrt(1 - (m / 101.5) ** 2) + 1.5
        for sg in (-1, 1):
            t0, t1 = sorted((sg * (tout - 21.0), sg * tout))
            B.gable(F, s0 + 0.2, s0 + 10.8, t0, t1, 21.0, 2.8, '#bab7ae', '#c3c0b7', 0.85, 'roof', along='v')
    # gradinate aggiunte sull'ex velodromo (dopo il 1986)
    for k in range(6):
        a, b = 62.0 + 3.0 * k, 40.0 + 3.0 * k
        B.sectors(F, a + 3.0, b + 3.0, a, b, 0.5, 1.2 + 0.55 * k, C2 if k % 2 == 0 else C1, A_STONE, 0.3, 'ends', 64)
    return B


@preset('bdx_docks')
def bdx_docks(ctx):
    """Bacini a flot: banchine in pietra sulla riva vera (params.quays = segmenti dal poligono OSM, metri), ponte girevole del
    Pertuis (1912) e porte delle chiuse sul fiume. Fonte date: fr.wikipedia, Bassins a flot de Bordeaux."""
    B = Builder(ctx)
    from shapely.geometry import Polygon
    for r in ctx.g('apron', []):   # piazzali delle banchine (48 m dalla riva vera)
        B.prism(Polygon(r), 0.0, 0.45, '#9f988a', A_STONE, 0.1, 'apron', simp=0)
    for (ax, ay), (bx, by) in ctx.g('quays', []):
        B.beam([ax, ay, 0.9], [bx, by, 0.9], 5.0, 1.8, '#b9b2a3', A_STONE, 0.3, 'quays')
    for (ax, ay), (bx, by) in ctx.g('gates', []):   # porte di chiusa: due battenti a V
        mx, my = (ax + bx) / 2, (ay + by) / 2; dx, dy = bx - ax, by - ay; n = math.hypot(dx, dy) or 1.0
        px, py = mx - dy / n * 3.5, my + dx / n * 3.5
        for p0 in ((ax, ay), (bx, by)): B.beam([p0[0], p0[1], 1.6], [px, py, 1.6], 1.6, 3.0, '#4d463c', A_STONE, 0.6, 'gates')
    for (ax, ay), (bx, by) in ctx.g('bridge', []):
        B.beam([ax, ay, 2.6], [bx, by, 2.6], 9.0, 1.0, '#6b6f72', A_STONE, 0.8, 'bridge')
        B.cyl((ax + bx) / 2, (ay + by) / 2, 4.0, 0.0, 2.2, '#b9b2a3', A_STONE, 0.7, 'bridge', 12)
    return B
