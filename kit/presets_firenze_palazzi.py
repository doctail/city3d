"""Firenze (opt-in, kind 'firenze_*'): Uffizi, Corridoio Vasariano, Loggia dei Lanzi, palazzi e chiese riconoscibili.
Piante dalle impronte OSM (Regione/OpenStreetMap); quote e partiti di facciata stimati dalle foto [non verificati].
Ogni preset dichiara le aree da liberare (clear_geoms). Uffizi e corridoio seguono il rilievo a conci (gz per concio)."""
import math
from shapely.geometry import LineString
from kit.landmarks_kit import Builder, preset, Frame
from kit.presets_firenze import _box, _arch, _rarch, _disc, _bifora, _octa, _frustum, TILE, TILE2, DARK, GOLD, ROUGH

PLASTER, SERENA, SERENA2 = '#e9e4d6', '#6d6a66', '#8b8680'    # intonaco chiaro e pietra serena
MARBLE, VERDE = '#ebe7da', '#3f5c4a'
FORTE, FORTE_D, FORTE_L = '#a39178', '#877660', '#b8a78c'     # pietraforte
BRONZE = '#3d4a3e'


def _tag(B, n0, x, y):
    """Le parti aggiunte da n0 poggiano sul rilievo in (x, y) (concio rigido)."""
    for p in B.parts[n0:]: p['gz'] = [round(x, 2), round(y, 2)]


def _wv(B, F, u, v, sg, z0, z1, w, f, g, c=DARK, out=0.35):
    """Finestra rettangolare su una parete parallela a u (normale sg*v)."""
    _box(B, F, u - w / 2, u + w / 2, *sorted((v - sg * 0.2, v + sg * out)), z0, z1, c, f, g)


def _wu(B, F, u, v, sg, z0, z1, w, f, g, c=DARK, out=0.35):
    """Finestra rettangolare su una testata (normale sg*u)."""
    _box(B, F, *sorted((u - sg * 0.2, u + sg * out)), v - w / 2, v + w / 2, z0, z1, c, f, g)


def _statue(B, F, u, v, z, h, c, f, g, k=1.0):
    x, y = F.at(u, v)
    B.cone(x, y, 0.75 * k, 0.35 * k, z, z + h * 0.78, c, f=f, g=g, seg=7)
    B.dome(x, y, 0.42 * k, z + h * 0.78, h * 0.22, c, f=f, g=g)


# ------------------------------------------------------------------ Uffizi (1560-1581)
@preset('firenze_uffizi')
def uffizi(ctx):
    """u = asse del piazzale, dall'Arno (u=0) verso piazza della Signoria (u=139); +v = ala di ponente. Pianta a U."""
    B, F = Builder(ctx), ctx.F
    U0, U1, UE = -12.0, 6.0, 139.0
    hi = 11.0                                 # semilarghezza del piazzale (vera ~9: allargata per leggerla dall'alto)
    ov = {1: 29.0, -1: -32.0}                 # filo esterno delle ali
    H = 25.5
    n = 18
    step = (UE - U1) / n
    for sg in (1, -1):
        out = abs(ov[sg])
        def rng(a, b): return tuple(sorted((sg * a, sg * b)))
        for i in range(n):
            a, b = U1 + step * i, U1 + step * (i + 1); um = (a + b) / 2
            f = 0.75 - 0.7 * i / n            # il cantiere parte dal lato della piazza
            n0 = len(B.parts)
            # piano terra: muro di fondo del loggiato, soffitto e fronte su pilastri e colonne
            _box(B, F, a, b, *rng(hi + 5.0, out), 0, 9.2, PLASTER, f, 'body')
            _box(B, F, a, b, *rng(hi + 4.9, hi + 5.0), 0.4, 8.0, '#4a4540', f, 'body')
            _box(B, F, a - 0.9, a + 0.9, *rng(hi, hi + 1.6), 0, 8.0, PLASTER, f, 'body')
            _box(B, F, a - 0.55, a + 0.55, *rng(hi - 0.15, hi), 1.6, 5.8, DARK, f, 'body')       # nicchia
            _statue(B, F, a, sg * (hi - 0.45), 1.7, 3.8, MARBLE, f, 'body')
            for k in (1, 2):
                x, y = F.at(a + step * k / 3.0, sg * (hi + 0.6))
                B.cyl(x, y, 0.6, 0, 7.6, SERENA2, f=f, g='body', seg=8)
            _box(B, F, a, b, *rng(hi - 0.2, hi + 5.0), 8.0, 9.4, SERENA, f + 0.02, 'body')       # trabeazione
            # piani alti
            _box(B, F, a, b, *rng(hi, out), 9.4, H, PLASTER, f + 0.03, 'body', top=TILE2)
            for z0, z1, o in ((12.4, 13.3, 0.7), (20.3, 21.1, 0.7), (H - 0.3, H + 0.7, 1.7)):
                _box(B, F, a, b, *rng(hi - o, hi + 0.3), z0, z1, SERENA, f + 0.05, 'body')
                _box(B, F, a, b, *rng(out - 0.3, out + o), z0, z1, SERENA, f + 0.05, 'body')
            for k in range(3):                 # tre assi di finestre per campata
                u = a + step * (k + 0.5) / 3.0
                for v, s_ in ((sg * hi, -sg), (sg * out, sg)):
                    _wv(B, F, u, v, s_, 10.2, 11.6, 1.2, f + 0.05, 'body')                    # mezzanino
                    _wv(B, F, u, v, s_, 14.3, 18.3, 1.3, f + 0.05, 'body', c=SERENA, out=0.25)
                    _wv(B, F, u, v, s_, 14.6, 17.9, 0.85, f + 0.06, 'body', out=0.45)         # piano nobile
                    _wv(B, F, u, v, s_, 18.5, 18.9 if k != 1 else 19.4, 1.8 if k != 1 else 1.3, f + 0.06, 'body', c=SERENA, out=0.55)   # timpani alterni
                    _wv(B, F, u, v, s_, 21.9, 24.4, 1.1, f + 0.07, 'body')                    # ultimo piano
                _box(B, F, u - 1.3, u - 1.0, *rng(hi - 0.35, hi), 21.1, H - 0.3, SERENA2, f + 0.07, 'body')
            roof = F.rect(a - 0.02, b + 0.02, *rng(hi - 1.7, out + 1.7))
            B.gable(F, a, b, *rng(hi - 1.7, out + 1.7), H + 0.7, 3.4, TILE, TILE, f=f + 0.1, g='roof')
            _box(B, F, um - 0.45, um + 0.45, sg * (hi + out) / 2 - 0.45, sg * (hi + out) / 2 + 0.45, H + 3.0, H + 4.8, TILE2, f + 0.12, 'roof')   # comignoli
            _tag(B, n0, *F.at(um, 0))
        # testate delle ali verso la Signoria
        n0 = len(B.parts)
        for t in (hi + 3.5, hi + 9.0, hi + 14.5):
            if t > out - 1.5: continue
            _wu(B, F, UE, sg * t, 1, 0.2, 6.6, 2.6, 0.1, 'body')
            for z0, z1 in ((10.2, 11.6), (14.4, 18.2), (21.9, 24.4)): _wu(B, F, UE, sg * t, 1, z0, z1, 1.2, 0.1, 'body')
        for z0, z1 in ((8.0, 9.4), (12.4, 13.3), (20.3, 21.1), (H - 0.3, H + 0.7)):
            _box(B, F, UE - 0.1, UE + 0.8, *rng(hi - 0.6, out + 0.6), z0, z1, SERENA, 0.12, 'body')
        _tag(B, n0, *F.at(UE - step / 2, 0))
    # testata sull'Arno: grande serliana passante (arco al centro, due luci architravate) e loggia al piano nobile
    n0 = len(B.parts)
    f = 0.8
    for sg in (1, -1):
        a, b = sorted((sg * 10.0, ov[sg]))
        _box(B, F, U0, U1, a, b, 0, H, PLASTER, f, 'body', top=TILE2)
        for u_ in (U0 + 2.6, U1 - 2.6):
            for d in (-1.0, 1.0):
                x, y = F.at(u_ + d * 1.6, sg * 6.4); B.cyl(x, y, 0.7, 0, 7.6, SERENA2, f=f, g='body', seg=10)
        _box(B, F, U0, U1, *sorted((sg * 6.2, sg * 10.0)), 7.6, 8.8, SERENA, f, 'body')            # architrave delle luci laterali
        _box(B, F, U0, U1, *sorted((sg * 9.2, sg * 10.0)), 0, 7.6, PLASTER, f, 'body')
    R, spring = 5.6, 7.0
    for i in range(7):                        # timpani dell'arco a fette
        za, zb = spring + R * i / 7, spring + R * (i + 1) / 7
        hw = R * math.sqrt(max(0.0, 1 - ((i + 0.5) / 7) ** 2))
        for sg in (1, -1):
            _box(B, F, U0 + 0.2, U1 - 0.2, *sorted((sg * hw, sg * 10.0)), max(za, 8.8 if hw >= 6.2 else za), zb, PLASTER, f + 0.01, 'body')
            for u_, s_ in ((U0, -1), (U1, 1)):   # ghiera in pietra serena
                _box(B, F, *sorted((u_ - s_ * 0.2, u_ + s_ * 0.55)), *sorted((sg * hw, sg * (hw + 0.9))), za, zb + 0.3, SERENA, f + 0.02, 'body')
    _box(B, F, U0, U1, -10.0, 10.0, spring + R, H, PLASTER, f + 0.03, 'body', top=TILE2)
    for u_, s_ in ((U0, -1), (U1, 1)):
        for t, w in ((0, 4.0), (-6.4, 2.4), (6.4, 2.4)):
            if t == 0: _rarch(B, F, u_, 0, 0 if s_ > 0 else 180, 14.0, 19.6, w, f + 0.05, 'body', out=0.45)
            else: _wu(B, F, u_, t, s_, 14.0, 17.4, w, f + 0.05, 'body', out=0.45)
        for t in (-9.0, -3.2, 3.2, 9.0):
            _box(B, F, *sorted((u_, u_ + s_ * 0.8)), t - 0.45, t + 0.45, 13.3, 20.3, SERENA2, f + 0.05, 'body')
        for t in (-22.0, -17.0, -13.0, 13.0, 17.0, 22.0):
            _wu(B, F, u_, t, s_, 2.0, 6.4, 1.8, f + 0.04, 'body')
            for z0, z1 in ((10.2, 11.6), (14.4, 18.2), (21.9, 24.4)): _wu(B, F, u_, t, s_, z0, z1, 1.3, f + 0.05, 'body')
        for t in (-6.4, 0.0, 6.4): _wu(B, F, u_, t, s_, 21.9, 24.4, 1.6, f + 0.07, 'body')
        for z0, z1, o in ((12.4, 13.3, 0.7), (20.3, 21.1, 0.7), (H - 0.3, H + 0.7, 1.6)):
            _box(B, F, *sorted((u_ - s_ * 0.2, u_ + s_ * o)), ov[-1] - 0.6, ov[1] + 0.6, z0, z1, SERENA, f + 0.06, 'body')
    _statue(B, F, U1 + 1.2, 0, 13.3, 5.2, MARBLE, 0.95, 'body', k=1.3)     # Cosimo I, affacciato sul piazzale
    B.gable(F, U0 - 1.6, U1 + 1.6, ov[-1] - 0.5, ov[1] + 0.5, H + 0.7, 4.6, PLASTER, TILE, f=0.95, g='roof', along='v')
    _tag(B, n0, *F.at((U0 + U1) / 2, 0))
    # piazzale lastricato, a conci che seguono il rilievo
    for i in range(24):
        a, b = U1 + (UE + 4 - U1) * i / 24, U1 + (UE + 4 - U1) * (i + 1) / 24
        n0 = len(B.parts)
        _box(B, F, a, b + 0.05, -hi - 4.9, hi + 4.9, -2.0, 0.45, '#b9b3a6', 0.02, 'found')
        _box(B, F, a, a + 0.4, -hi, hi, 0.45, 0.5, '#8e8980', 0.02, 'found')
        _tag(B, n0, *F.at((a + b) / 2, 0))
    B.clear_geoms = [F.rect(U0 - 1.0, UE + 1.0, ov[-1] - 1.0, ov[1] + 1.0)]
    return B


# ------------------------------------------------------------------ Corridoio Vasariano (1565)
@preset('firenze_vasariano')
def vasariano(ctx):
    """Galleria sopraelevata lungo 'line' (tratti a terra; il tratto sul ponte e' nel Ponte Vecchio). params.z = quota
    del pavimento (m dal suolo) per ogni vertice; params.skip = indici dei segmenti da non disegnare."""
    B = Builder(ctx)
    pts = ctx.line; zs = ctx.g('z', [11.0] * len(pts)); skip = set(ctx.g('skip', []))
    WALL = '#e6d3a6'; ROOF = '#96503c'; h = 5.0; hw = 3.2
    tot = sum(math.dist(p, q) for p, q in zip(pts, pts[1:])); run = 0.0; clear = []
    for i, ((ax, ay), (bx, by)) in enumerate(zip(pts, pts[1:])):
        L = math.hypot(bx - ax, by - ay)
        if i in skip or L < 0.5: run += L; continue
        ang = math.degrees(math.atan2(by - ay, bx - ax))
        m = max(1, int(L / 9.0))
        for k in range(m):
            t0, t1 = k / m, (k + 1) / m; tm = (t0 + t1) / 2; l = L / m
            x, y = ax + (bx - ax) * tm, ay + (by - ay) * tm
            F = Frame(x, y, ang); n0 = len(B.parts)
            z = zs[i] + (zs[i + 1] - zs[i]) * tm
            f = (run + L * tm) / max(tot, 1.0)
            _box(B, F, -l / 2 - 0.4, l / 2 + 0.4, -hw, hw, z, z + h, WALL, f, 'corridor')
            _box(B, F, -l / 2 - 0.4, l / 2 + 0.4, -hw - 0.35, hw + 0.35, z - 0.5, z + 0.1, SERENA2, f, 'corridor')
            for u in (-l / 4, l / 4):
                for sg in (-1, 1): _wv(B, F, u, sg * hw, sg, z + 1.6, z + 3.4, 1.7, f, 'corridor', out=0.3)
            B.gable(F, -l / 2 - 0.4, l / 2 + 0.4, -hw - 0.5, hw + 0.5, z + h, 2.0, WALL, ROOF, f=f, g='corridor')
            for sg in (-1, 1):                # pilastri sotto, con mensola ad arco
                _box(B, F, -l / 2, -l / 2 + 1.3, *sorted((sg * (hw - 1.3), sg * hw)), -2.0, z, '#c9b793', f, 'corridor')
                _box(B, F, -l / 2 + 1.3, -l / 2 + 2.3, *sorted((sg * (hw - 1.3), sg * hw)), z - 2.2, z, '#c9b793', f, 'corridor')
                _box(B, F, l / 2 - 1.0, l / 2, *sorted((sg * (hw - 1.3), sg * hw)), z - 2.2, z, '#c9b793', f, 'corridor')
            _tag(B, n0, x, y)
        run += L
        clear.append(LineString([(ax, ay), (bx, by)]).buffer(hw + 1.8, cap_style=2))
    B.clear_geoms = clear
    return B


# ------------------------------------------------------------------ Loggia dei Lanzi (1376-1382)
@preset('firenze_lanzi')
def lanzi(ctx):
    """u = lungo il fronte (verso est-sud-est), +v = verso piazza della Signoria. Tre grandi archi a tutto sesto sul
    fronte e uno sul fianco ovest, terrazza con parapetto; dentro, statue scure e chiare (ingrandite)."""
    B, F = Builder(ctx), ctx.F
    ST, ST2 = '#d6ccb4', '#a89a80'
    hl, hd = 20.0, 6.8
    spring, R, top = 9.0, 5.3, 15.6
    for k, (z0, z1, o) in enumerate(((0, 0.5, 2.4), (0.5, 1.0, 1.6), (1.0, 1.5, 0.8))):
        _box(B, F, -hl - o, hl + o, -hd - 0.3, hd + o, z0, z1, ST2, 0.02 * k, 'found')
    _box(B, F, -hl, hl, -hd, -hd + 1.4, 1.5, top, ST, 0.2, 'body')                  # parete di fondo
    _box(B, F, hl - 1.6, hl, -hd, hd, 1.5, top, ST, 0.2, 'body')
    _box(B, F, -hl + 1.6, hl - 1.6, -hd + 1.4, -hd + 1.6, 1.5, spring, '#8d8064', 0.22, 'body')
    piers = [-hl + 1.3 + i * (2 * hl - 2.6) / 3 for i in range(4)]
    for u in piers:
        _box(B, F, u - 1.3, u + 1.3, hd - 2.4, hd, 1.5, spring, ST, 0.3, 'body')
        _box(B, F, u - 1.6, u + 1.6, hd - 2.7, hd + 0.3, spring - 0.7, spring, ST2, 0.35, 'body')
        _box(B, F, u - 0.45, u + 0.45, hd, hd + 0.35, 1.5, top, ST2, 0.4, 'body')
    R = (piers[1] - piers[0] - 2.6) / 2
    for a, b in zip(piers, piers[1:]):        # timpani sopra i tre archi
        uc = (a + b) / 2
        for i in range(8):
            za, zb = spring + R * i / 8, spring + R * (i + 1) / 8
            w = R * math.sqrt(max(0.0, 1 - ((i + 0.5) / 8) ** 2))
            for p0, p1 in ((a + 1.3, uc - w), (uc + w, b - 1.3)):
                if p1 - p0 > 0.05: _box(B, F, p0, p1, hd - 2.4, hd, za, zb, ST, 0.45, 'body')
            for sg in (-1, 1):                # ghiera
                _box(B, F, *sorted((uc + sg * w, uc + sg * (w + 0.7))), hd, hd + 0.3, za, zb + 0.25, ST2, 0.5, 'body')
    for a in piers: _box(B, F, a - 1.3, a + 1.3, hd - 2.4, hd, spring, top, ST, 0.45, 'body')
    for t in (-hd + 1.3, hd - 1.3):           # fianco ovest: un arco
        _box(B, F, -hl, -hl + 2.4, t - 1.3, t + 1.3, 1.5, spring, ST, 0.3, 'body')
    Rw = hd - 2.6
    for i in range(8):
        za, zb = spring + Rw * i / 8, spring + Rw * (i + 1) / 8
        w = Rw * math.sqrt(max(0.0, 1 - ((i + 0.5) / 8) ** 2))
        for sg in (-1, 1): _box(B, F, -hl, -hl + 2.4, *sorted((sg * w, sg * hd)), za, zb, ST, 0.45, 'body')
    _box(B, F, -hl, -hl + 2.4, -hd, hd, spring + Rw, top, ST, 0.5, 'body')
    _box(B, F, -hl, hl, -hd, hd, top - 0.5, top + 0.8, ST, 0.65, 'body')
    for z0, z1, o in ((top + 0.8, top + 1.8, 0.5), (top + 1.8, top + 3.0, 1.1)):
        _box(B, F, -hl - o, hl + o, -hd - o, hd + o, z0, z1, ST2 if o < 1 else ST, 0.75, 'roof')
    for u0, u1, v0, v1 in ((-hl - 1, hl + 1, hd + 0.3, hd + 1.0), (-hl - 1, hl + 1, -hd - 1.0, -hd - 0.3), (-hl - 1, -hl - 0.3, -hd, hd), (hl + 0.3, hl + 1, -hd, hd)):
        _box(B, F, u0, u1, v0, v1, top + 3.0, top + 4.6, ST, 0.9, 'roof')
    for i, u in enumerate((piers[0] + R + 1.3, piers[1] + R + 1.3, piers[2] + R + 1.3)):
        c = (BRONZE, MARBLE, MARBLE)[i]
        _box(B, F, u - 1.2, u + 1.2, 1.2, 3.6, 1.5, 4.0, MARBLE, 0.6, 'statues')
        _statue(B, F, u, 2.4, 4.0, 5.6, c, 0.8, 'statues', k=1.5)
    for u in (piers[1] + 1.8, piers[2] - 1.8):   # i due leoni
        _box(B, F, u - 0.7, u + 0.7, hd + 0.4, hd + 2.2, 1.0, 2.6, MARBLE, 0.7, 'statues')
    B.clear_geoms = [F.rect(-hl - 3, hl + 3, -hd - 0.5, hd + 9)]
    return B


# ------------------------------------------------------------------ Bargello
@preset('firenze_bargello')
def bargello(ctx):
    """u = est. Blocco merlato in pietraforte con cortile, bifore, torre Volognana (57 m) sul lato di via del Proconsolo."""
    B, F = Builder(ctx), ctx.F
    hl, hw, H = 33.0, 20.0, 21.0
    court = (-6.0, 14.0, -7.0, 8.0)
    wings = [(-hl, court[0], -hw, hw), (court[1], hl, -hw, hw), (court[0], court[1], -hw, court[2]), (court[0], court[1], court[3], hw)]
    for k, (a, b, c, d) in enumerate(wings):
        _box(B, F, a, b, c, d, 0, H, FORTE, 0.15 + 0.1 * k, 'body', top=TILE2)
    for z in (8.6, 15.0):
        _box(B, F, -hl - 0.35, hl + 0.35, -hw - 0.35, -hw + 0.3, z, z + 0.6, FORTE_D, 0.55, 'body')
        _box(B, F, -hl - 0.35, hl + 0.35, hw - 0.3, hw + 0.35, z, z + 0.6, FORTE_D, 0.55, 'body')
        for sg in (-1, 1): _box(B, F, *sorted((sg * (hl - 0.3), sg * (hl + 0.35))), -hw + 0.3, hw - 0.3, z, z + 0.6, FORTE_D, 0.55, 'body')
    for sg in (-1, 1):
        for u in range(-27, 30, 9):
            _wv(B, F, u, sg * hw, sg, 3.0, 5.6, 1.4, 0.5, 'body')
            _bifora(B, F, u, sg * hw, sg * 90, 10.0, 14.6, 3.6, 0.6, 'body')
            _rarch(B, F, u, sg * hw, sg * 90, 16.2, 19.6, 2.0, 0.65, 'body', out=0.45)
        for t in (-12, -2, 8):
            _bifora(B, F, sg * hl, t, 0 if sg > 0 else 180, 10.0, 14.6, 3.6, 0.6, 'body')
            _wu(B, F, sg * hl, t, sg, 3.0, 5.6, 1.4, 0.5, 'body')
    _rarch(B, F, -hl, 3.0, 180, 0.1, 6.6, 3.6, 0.5, 'body', out=0.55)
    gal = F.rect(-hl, hl, -hw, hw)
    _box(B, F, -hl - 0.8, hl + 0.8, -hw - 0.8, -hw + 0.4, H - 1.2, H + 0.6, FORTE_D, 0.75, 'roof')
    _box(B, F, -hl - 0.8, hl + 0.8, hw - 0.4, hw + 0.8, H - 1.2, H + 0.6, FORTE_D, 0.75, 'roof')
    for sg in (-1, 1): _box(B, F, *sorted((sg * (hl - 0.4), sg * (hl + 0.8))), -hw + 0.4, hw - 0.4, H - 1.2, H + 0.6, FORTE_D, 0.75, 'roof')
    B.merlons(gal.buffer(0.8, join_style=2), H + 0.6, FORTE, f=0.82, g='merlons', mh=2.4, mw=2.2, gap=2.0, maxn=80)
    # torre Volognana
    a, b, c, d = -hl + 1.0, -hl + 10.0, -2.0, 7.0
    _box(B, F, a, b, c, d, 0, 45.0, FORTE, 0.4, 'tower')
    _box(B, F, a - 0.9, b + 0.9, c - 0.9, d + 0.9, 45.0, 47.0, FORTE_D, 0.6, 'tower')
    _box(B, F, a - 0.2, b + 0.2, c - 0.2, d + 0.2, 47.0, 55.0, FORTE, 0.7, 'tower')
    um, vm = (a + b) / 2, (c + d) / 2
    for o in (-2.2, 2.2):
        for sg in (-1, 1):
            _rarch(B, F, um + o, vm + sg * 4.7, sg * 90, 48.0, 53.4, 2.6, 0.75, 'tower', out=0.5)
            _rarch(B, F, um + sg * 4.7, vm + o, 0 if sg > 0 else 180, 48.0, 53.4, 2.6, 0.75, 'tower', out=0.5)
    sq = F.rect(a - 0.6, b + 0.6, c - 0.6, d + 0.6)
    _box(B, F, a - 0.6, b + 0.6, c - 0.6, d + 0.6, 55.0, 56.0, FORTE_D, 0.85, 'tower')
    B.merlons(sq, 56.0, FORTE, f=0.95, g='tower', mh=2.2, mw=1.8, gap=1.6)
    B.clear_geoms = [F.rect(-hl - 3, hl + 3, -hw - 3, hw + 3)]
    return B


# ------------------------------------------------------------------ palazzi del Rinascimento (Medici Riccardi, Strozzi)
@preset('firenze_palazzo')
def palazzo(ctx):
    """u = lungo il fronte. Cubo bugnato a tre piani, finestre a bifora, cornicione molto sporgente, cortile al centro.
    params: l, w, h, court [lc, wc]."""
    B, F = Builder(ctx), ctx.F
    hl, hw, H = float(ctx.g('l', 60.0)) / 2, float(ctx.g('w', 44.0)) / 2, float(ctx.g('h', 27.0))
    lc, wc = [v / 2 for v in ctx.g('court', [18.0, 14.0])]
    z1, z2 = H * 0.38, H * 0.66
    tones = [('#8f7f68', 0.0, z1), (FORTE, z1, z2), (FORTE_L, z2, H)]
    for k, (c, za, zb) in enumerate(tones):
        for a, b, cc, d in ((-hl, -lc, -hw, hw), (lc, hl, -hw, hw), (-lc, lc, -hw, -wc), (-lc, lc, wc, hw)):
            _box(B, F, a, b, cc, d, za, zb, c, 0.1 + 0.2 * k, 'body', top=TILE2)
    def rim(o, za, zb, c, f, g):
        for a, b, cc, d in ((-hl - o, hl + o, -hw - o, -hw + 0.3), (-hl - o, hl + o, hw - 0.3, hw + o), (-hl - o, -hl + 0.3, -hw + 0.3, hw - 0.3), (hl - 0.3, hl + o, -hw + 0.3, hw - 0.3)):
            _box(B, F, a, b, cc, d, za, zb, c, f, g)
    k = 0.9
    while k < z1 - 0.5:                        # bugnato: fughe marcate al piano terra, piu' fini sopra
        rim(0.3, k, k + 0.45, '#6e604d', 0.25, 'body'); k += 1.7
    k = z1 + 1.6
    while k < H - 2.0:
        rim(0.18, k, k + 0.18, FORTE_D, 0.45, 'body'); k += 1.6
    rim(0.7, z1, z1 + 0.7, '#d5c7a8', 0.5, 'body'); rim(0.7, z2, z2 + 0.7, '#d5c7a8', 0.6, 'body')
    def faces(uvs):
        for u, v, face in uvs:
            _rarch(B, F, u, v, face, 0.1 if abs(u) < 3 or abs(v) < 3 else 2.2, 6.6 if abs(u) < 3 or abs(v) < 3 else 5.0, 3.6 if abs(u) < 3 or abs(v) < 3 else 1.8, 0.4, 'body', out=0.6)
            _bifora(B, F, u, v, face, z1 + 1.3, z2 - 0.9, 3.8, 0.55, 'body')
            _bifora(B, F, u, v, face, z2 + 1.3, H - 2.2, 3.6, 0.65, 'body')
    nu, nv = max(3, int(2 * hl / 7.4) | 1), max(3, int(2 * hw / 7.4) | 1)
    faces([(-hl + 2 * hl * (i + 0.5) / nu, sg * hw, sg * 90) for i in range(nu) for sg in (-1, 1)])
    faces([(sg * hl, -hw + 2 * hw * (i + 0.5) / nv, 0 if sg > 0 else 180) for i in range(nv) for sg in (-1, 1)])
    rim(1.0, H - 1.2, H, '#8a7a62', 0.75, 'roof'); rim(2.2, H, H + 1.3, '#d8caa9', 0.82, 'roof'); rim(2.6, H + 1.3, H + 1.9, '#6e604d', 0.85, 'roof')
    for a, b, cc, d, along in ((-hl - 1, -lc, -hw - 1, hw + 1, 'v'), (lc, hl + 1, -hw - 1, hw + 1, 'v'), (-lc, lc, -hw - 1, -wc, 'u'), (-lc, lc, wc, hw + 1, 'u')):
        B.gable(F, a, b, cc, d, H + 1.9, 3.6, FORTE_L, TILE, f=0.92, g='roof', along=along)
    B.clear_geoms = [F.rect(-hl - 3, hl + 3, -hw - 3, hw + 3)]
    return B


# ------------------------------------------------------------------ Spedale degli Innocenti (1419-1445)
@preset('firenze_innocenti')
def innocenti(ctx):
    """u = lungo il portico, +v = verso piazza Santissima Annunziata. Nove arcate su colonne sottili, tondi azzurri."""
    B, F = Builder(ctx), ctx.F
    W_ = '#efeadd'; BLUE, BABY = '#3567b0', '#f6f4ee'
    hl = 35.0; n = 9; step = 2 * hl / n
    for k, (z0, z1, o) in enumerate(((0, 0.4, 3.0), (0.4, 0.8, 2.2), (0.8, 1.2, 1.4))):
        _box(B, F, -hl - 1, hl + 1, -6.5, o, z0, z1, '#b9b2a4', 0.02 * k, 'found')
    _box(B, F, -hl, hl, -7.5, -6.0, 1.2, 11.4, W_, 0.2, 'body')
    for i in range(7): _wv(B, F, -hl + 2 * hl * (i + 0.5) / 7, -6.0, 1, 1.2, 4.6, 1.8, 0.22, 'body')
    R = step / 2 - 0.45; spring = 6.4
    for i in range(n + 1):
        u = -hl + step * i
        x, y = F.at(u, -0.6); B.cyl(x, y, 0.55, 1.2, spring, SERENA2, f=0.35, g='body', seg=10)
        _box(B, F, u - 0.75, u + 0.75, -1.3, 0.1, spring - 0.4, spring + 0.15, SERENA, 0.4, 'body')
    for i in range(n):
        uc = -hl + step * (i + 0.5)
        for j in range(7):
            za, zb = spring + R * j / 7, spring + R * (j + 1) / 7
            w = R * math.sqrt(max(0.0, 1 - ((j + 0.5) / 7) ** 2))
            for p0, p1 in ((uc - step / 2, uc - w), (uc + w, uc + step / 2)):
                if p1 - p0 > 0.05: _box(B, F, p0, p1, -1.2, 0, za, zb, W_, 0.5, 'body')
            for sg in (-1, 1): _box(B, F, *sorted((uc + sg * w, uc + sg * (w + 0.45))), 0, 0.3, za, zb + 0.15, SERENA, 0.55, 'body')
    for i in range(n + 1):                     # tondi robbiani fra un arco e l'altro
        u = -hl + step * i
        _disc(B, F, u, 0, 90, 9.1, 1.55, BLUE, 0.62, 'body', out=0.55, n=9)
        _box(B, F, u - 0.38, u + 0.38, 0.5, 0.95, 8.0, 9.9, BABY, 0.65, 'body')
    _box(B, F, -hl, hl, -7.5, 0, spring + R, 11.6, W_, 0.68, 'body')
    _box(B, F, -hl - 0.6, hl + 0.6, -7.5, 0.8, 11.6, 12.6, SERENA, 0.72, 'body')
    _box(B, F, -hl, hl, -7.5, -0.2, 12.6, 17.4, W_, 0.75, 'body')
    for i in range(n):
        uc = -hl + step * (i + 0.5)
        _wv(B, F, uc, -0.2, 1, 13.4, 16.0, 1.7, 0.8, 'body', c=DARK, out=0.3)
        for k, w in enumerate((2.4, 1.6, 0.8)): _wv(B, F, uc, -0.2, 1, 16.0 + k * 0.3, 16.3 + k * 0.3, w, 0.82, 'body', c=SERENA, out=0.45)
    B.gable(F, -hl - 1, hl + 1, -9.0, 1.2, 17.4, 3.6, W_, TILE, f=0.9, g='roof')
    for a, b, c, d, along in ((-hl, -23, -62, -7.5, 'v'), (23, hl, -62, -7.5, 'v'), (-23, 23, -62, -52, 'u'), (-5, 5, -52, -9, 'v')):   # due chiostri
        _box(B, F, a, b, c, d, 0, 12.5, W_, 0.25, 'body', top=TILE2)
        B.gable(F, a, b, c, d, 12.5, 3.0, W_, TILE, f=0.85, g='roof', along=along)
    for u in (-29.0, 29.0):
        for t in range(-54, -12, 8):
            for sg in (-1, 1): _wu(B, F, u + sg * 6.0, t, sg, 7.0, 9.6, 1.6, 0.5, 'body')
    B.clear_geoms = [F.rect(-hl - 3, hl + 3, -64.0, 12.0)]
    return B


# ------------------------------------------------------------------ San Miniato al Monte
@preset('firenze_sanminiato')
def sanminiato(ctx):
    """u = dalla facciata verso l'abside. Facciata a marmi bianchi e verdi: cinque arcate, corpo centrale a timpano."""
    B, F = Builder(ctx), ctx.F
    hw, hn = 11.5, 6.0; L = 50.0; ah, nh = 12.5, 20.5
    _box(B, F, 0, L, -hw, hw, 0, ah, '#c9b28c', 0.2, 'nave')
    for sg in (-1, 1):
        B.wedge(F.rect(1.0, L, *sorted((sg * hn, sg * (hw + 0.5)))), ah, ah + 4.5, ah, (F.v[0] * sg, F.v[1] * sg), '#c9b28c', TILE, f=0.45, g='roof')
        for u in range(8, int(L) - 4, 7): _rarch(B, F, u, sg * hw, sg * 90, 4.0, 8.5, 2.0, 0.3, 'nave')
    _box(B, F, 1.0, L, -hn, hn, ah, nh, '#c9b28c', 0.4, 'nave')
    B.gable(F, 1.0, L, -hn - 0.6, hn + 0.6, nh, 3.4, '#c9b28c', TILE, f=0.6, g='roof')
    x, y = F.at(L, 0); B.cyl(x, y, 5.0, 0, 15.0, '#c9b28c', f=0.3, g='nave', seg=12); B.cone(x, y, 5.4, 0.2, 15.0, 19.0, TILE, f=0.6, g='roof', seg=12)
    # facciata
    _box(B, F, -1.2, 0.6, -hw - 0.4, hw + 0.4, 0, ah, MARBLE, 0.5, 'facade')
    for i in range(5):
        t = -hw + (2 * hw) * (i + 0.5) / 5
        _rarch(B, F, -1.2, t, 180, 0.3, 9.6, 4.1, 0.6, 'facade', c=VERDE, out=0.35)
        _rarch(B, F, -1.2, t, 180, 0.3, 8.7, 2.8, 0.61, 'facade', c=MARBLE, out=0.55)
        if i % 2 == 0: _wu(B, F, -1.2, t, -1, 0.3, 4.4, 2.0, 0.62, 'facade', c=DARK, out=0.75)
        else: _wu(B, F, -1.2, t, -1, 1.0, 6.0, 1.6, 0.62, 'facade', c=VERDE, out=0.7)
    for i in range(6):
        t = -hw + (2 * hw) * i / 5
        x, y = F.at(-1.7, t); B.cyl(x, y, 0.42, 0, 7.6, VERDE, f=0.63, g='facade', seg=8)
    _box(B, F, -1.9, 0.6, -hw - 0.5, hw + 0.5, 10.2, 11.0, VERDE, 0.65, 'facade')
    _box(B, F, -2.0, 0.6, -hw - 0.6, hw + 0.6, ah, ah + 0.8, MARBLE, 0.66, 'facade')
    _box(B, F, -1.2, 0.6, -hn - 0.4, hn + 0.4, ah + 0.8, nh + 0.6, MARBLE, 0.7, 'facade')
    for t in (-5.6, -2.1, 2.1, 5.6): _box(B, F, -1.55, -1.2, t - 0.4, t + 0.4, ah + 0.8, nh - 0.4, VERDE, 0.72, 'facade')
    _wu(B, F, -1.2, 0, -1, ah + 2.2, ah + 6.4, 2.6, 0.74, 'facade', c=VERDE, out=0.5)
    _wu(B, F, -1.2, 0, -1, ah + 2.8, ah + 5.8, 1.4, 0.75, 'facade', c=GOLD, out=0.75)     # mosaico
    _box(B, F, -1.7, 0.6, -hn - 0.8, hn + 0.8, nh + 0.3, nh + 1.2, VERDE, 0.78, 'facade')
    for sg in (-1, 1):
        B.wedge(F.rect(-1.2, 0.4, *sorted((0, sg * (hn + 0.8)))), nh + 1.2, nh + 1.2, nh + 5.6, (-sg * F.v[0], -sg * F.v[1]), MARBLE, MARBLE, f=0.82, g='facade')
        for k in range(8):                     # semi-timpani laterali a gradini
            t0, t1 = hn + 0.4 + (hw - hn) * k / 8, hn + 0.4 + (hw - hn) * (k + 1) / 8
            _box(B, F, -1.2, 0.4, *sorted((sg * t0, sg * t1)), ah + 0.8, ah + 4.8 - 3.8 * k / 8, MARBLE, 0.76, 'facade')
            _box(B, F, -1.45, -1.2, *sorted((sg * t0, sg * t1)), ah + 4.0 - 3.8 * k / 8, ah + 4.8 - 3.8 * k / 8, VERDE, 0.77, 'facade')
    x, y = F.at(-0.6, 0); B.cyl(x, y, 0.5, nh + 5.4, nh + 7.4, GOLD, f=0.95, g='facade', seg=6)
    # campanile incompiuto e palazzo dei Vescovi
    _box(B, F, 36.0, 45.0, -hw - 11.0, -hw - 2.0, 0, 28.0, '#cdb48d', 0.3, 'tower')
    for sg in (-1, 1): _wu(B, F, 36.0 if sg < 0 else 45.0, -hw - 6.5, sg, 21.0, 26.0, 2.6, 0.7, 'tower')
    _box(B, F, 35.4, 45.6, -hw - 11.6, -hw - 1.4, 27.0, 28.6, FORTE_D, 0.9, 'tower')
    _box(B, F, 1.0, 22.0, -hw - 14.0, -hw - 0.5, 0, 13.0, '#c9b28c', 0.3, 'body')
    B.merlons(F.rect(1.0, 22.0, -hw - 14.0, -hw - 0.5), 13.0, '#c9b28c', f=0.9, g='body', mh=1.8, mw=1.6, gap=1.4)
    B.clear_geoms = [F.rect(-18.0, L + 6, -hw - 16.0, hw + 3)]   # sagrato
    return B


# ------------------------------------------------------------------ Santo Spirito (Brunelleschi, 1444-1487)
@preset('firenze_santospirito')
def santospirito(ctx):
    """u = dalla facciata (piazza) verso l'abside. Facciata liscia color crema con volute, cupola sulla crociera,
    campanile sottile."""
    B, F = Builder(ctx), ctx.F
    CR, TRIM = '#e8dcc0', '#b9a98c'
    hw, hn = 16.0, 7.5; ah, nh = 17.0, 27.0; L = 68.0
    _box(B, F, 0, L, -hw, hw, 0, ah, CR, 0.2, 'nave')
    for sg in (-1, 1):
        B.wedge(F.rect(1.5, L, *sorted((sg * hn, sg * (hw + 0.6)))), ah, ah + 4.0, ah, (F.v[0] * sg, F.v[1] * sg), CR, TILE, f=0.45, g='roof')
        for u in range(7, int(L) - 2, 7):
            x, y = F.at(u, sg * hw); B.cyl(x, y, 2.6, 0, ah - 3, CR, f=0.3, g='nave', seg=10)
            B.cone(x, y, 2.9, 0.2, ah - 3, ah - 1, TILE, f=0.4, g='nave', seg=10)
            _disc(B, F, u, sg * hn, sg * 90, nh - 3.6, 1.6, DARK, 0.55, 'nave', n=5)
    _box(B, F, 1.5, L, -hn, hn, ah, nh, CR, 0.4, 'nave')
    B.gable(F, 1.5, L, -hn - 0.7, hn + 0.7, nh, 4.2, CR, TILE, f=0.6, g='roof')
    _box(B, F, L - 2, L + 16, -28.0, 28.0, 0, 21.0, CR, 0.5, 'transept')
    B.gable(F, L - 2.5, L + 16.5, -28.6, 28.6, 21.0, 5.0, CR, TILE, f=0.65, g='transept', along='v')
    _box(B, F, L + 14, L + 30, -hn - 3, hn + 3, 0, 20.0, CR, 0.5, 'transept')
    B.hip(F.rect(L + 14, L + 30.5, -hn - 3.5, hn + 3.5), 20.0, 4.0, TILE, f=0.65, g='transept')
    uc = L + 7.0
    B.prism(_octa(F, uc, 0, 11.0), 21.0, 36.0, CR, f=0.75, g='dome', simp=0)
    for k in range(8):
        a = math.radians(45 * k); ap = 11.0 * math.cos(math.pi / 8)
        _disc(B, F, uc + ap * math.cos(a), ap * math.sin(a), 45 * k, 31.0, 2.2, DARK, 0.78, 'dome', n=5)
    B.prism(_octa(F, uc, 0, 12.0), 36.0, 37.2, TRIM, f=0.8, g='dome', simp=0)
    _frustum(B, F, uc, 0, 11.4, 8.0, 37.2, 41.5, TILE, 0.85, 'dome')
    _frustum(B, F, uc, 0, 8.0, 2.4, 41.5, 45.0, TILE, 0.9, 'dome')
    B.prism(_octa(F, uc, 0, 2.4), 45.0, 49.5, CR, f=0.95, g='dome', simp=0)
    _frustum(B, F, uc, 0, 2.8, 0.2, 49.5, 52.5, TRIM, 0.98, 'dome')
    # facciata settecentesca, liscia: tre corpi, grandi volute concave, oculo
    _box(B, F, -1.6, 1.5, -hw - 0.6, hw + 0.6, 0, ah + 1.0, CR, 0.55, 'facade')
    _box(B, F, -1.6, 1.5, -hn - 0.6, hn + 0.6, ah + 1.0, nh + 2.0, CR, 0.65, 'facade')
    for sg in (-1, 1):
        for i in range(10):
            u0, u1 = i / 10, (i + 1) / 10
            t0, t1 = hn + 0.6 + (hw - hn) * u0, hn + 0.6 + (hw - hn) * u1
            z = ah + 1.0 + 8.0 * (1 - (u0 + u1) / 2) ** 2.2
            _box(B, F, -1.6, -0.2, *sorted((sg * t0, sg * t1)), ah + 1.0, z, CR, 0.7, 'facade')
            _box(B, F, -1.9, -0.2, *sorted((sg * t0, sg * t1)), z, z + 0.6, TRIM, 0.72, 'facade')
        B.wedge(F.rect(-1.6, 0.0, *sorted((0, sg * (hn + 1.0)))), nh + 2.0, nh + 2.0, nh + 6.5, (-sg * F.v[0], -sg * F.v[1]), CR, TRIM, f=0.8, g='facade')
    for z, t in ((ah + 0.4, hw + 1.0), (nh + 1.6, hn + 1.0)): _box(B, F, -2.1, -1.2, -t, t, z, z + 0.8, TRIM, 0.82, 'facade')
    _disc(B, F, -1.6, 0, 180, ah + 6.0, 2.8, TRIM, 0.85, 'facade', out=0.4, n=11)
    _disc(B, F, -1.6, 0, 180, ah + 6.0, 2.0, DARK, 0.86, 'facade', out=0.7, n=9)
    for t, w, h in ((0, 4.4, 8.6), (-11.0, 2.8, 6.0), (11.0, 2.8, 6.0)): _wu(B, F, -1.6, t, -1, 0.1, h, w, 0.6, 'facade', out=0.3)
    # campanile
    a, b, c, d = L + 18.0, L + 25.0, 12.0, 19.0
    _box(B, F, a, b, c, d, 0, 44.0, CR, 0.4, 'tower')
    for z in (30.0, 43.0, 57.0): _box(B, F, a - 0.7, b + 0.7, c - 0.7, d + 0.7, z, z + 1.0, TRIM, 0.6, 'tower')
    _box(B, F, a + 0.4, b - 0.4, c + 0.4, d - 0.4, 44.0, 57.0, CR, 0.7, 'tower')
    um, vm = (a + b) / 2, (c + d) / 2
    for sg in (-1, 1):
        _rarch(B, F, um, vm + sg * 3.1, sg * 90, 46.0, 54.0, 2.8, 0.75, 'tower', out=0.5)
        _rarch(B, F, um + sg * 3.1, vm, 0 if sg > 0 else 180, 46.0, 54.0, 2.8, 0.75, 'tower', out=0.5)
    B.hip(F.rect(a, b, c, d), 58.0, 9.0, TRIM, f=0.95, g='tower')
    B.clear_geoms = [F.rect(-22.0, L + 32, -18.0, 18.0), F.rect(L - 4, L + 28, -30.0, 30.0)]
    return B


# ------------------------------------------------------------------ Orsanmichele (1337-1404)
@preset('firenze_orsanmichele')
def orsanmichele(ctx):
    """u = est. Alto parallelepipedo in pietra: arcate chiuse al piano terra, nicchie con statue, due piani di bifore."""
    B, F = Builder(ctx), ctx.F
    ST, TRIM = '#b5a283', '#d8cbae'
    hl, hw = 17.0, 12.0
    _box(B, F, -hl, hl, -hw, hw, 0, 13.0, ST, 0.15, 'body')
    _box(B, F, -hl, hl, -hw, hw, 13.0, 25.0, ST, 0.4, 'upper')
    _box(B, F, -hl, hl, -hw, hw, 25.0, 37.0, ST, 0.65, 'upper')
    for z, o, g, f in ((0.0, 0.7, 'body', 0.1), (12.4, 0.8, 'body', 0.35), (24.4, 0.6, 'upper', 0.6), (36.0, 1.1, 'upper', 0.85)):
        _box(B, F, -hl - o, hl + o, -hw - o, hw + o, z, z + 1.0, TRIM, f, g)
    sides = [(u, sg * hw, sg * 90) for u in (-11.0, 0.0, 11.0) for sg in (-1, 1)] + [(sg * hl, t, 0 if sg > 0 else 180) for t in (-6.0, 6.0) for sg in (-1, 1)]
    for u, v, face in sides:
        _rarch(B, F, u, v, face, 1.0, 11.6, 7.6, 0.2, 'body', c=TRIM, out=0.35)
        _rarch(B, F, u, v, face, 1.0, 10.8, 6.0, 0.21, 'body', c=DARK, out=0.55)
        _bifora(B, F, u, v, face, 15.0, 22.6, 5.6, 0.45, 'upper')
        _bifora(B, F, u, v, face, 27.0, 34.4, 5.6, 0.7, 'upper')
    for u in (-16.0, -5.5, 5.5, 16.0):        # tabernacoli con statue
        for sg in (-1, 1):
            _box(B, F, u - 0.9, u + 0.9, *sorted((sg * hw, sg * (hw + 0.5))), 2.6, 8.4, TRIM, 0.3, 'body')
            _box(B, F, u - 0.55, u + 0.55, *sorted((sg * (hw + 0.5), sg * (hw + 0.6))), 3.2, 7.4, DARK, 0.3, 'body')
            _statue(B, F, u, sg * (hw + 0.9), 3.2, 4.0, MARBLE if u < 0 else BRONZE, 0.32, 'body', k=0.8)
    B.hip(F.rect(-hl - 0.4, hl + 0.4, -hw - 0.4, hw + 0.4), 37.0, 5.0, TILE, f=0.95, g='upper')
    B.clear_geoms = [F.rect(-hl - 4, hl + 4, -hw - 4, hw + 4)]
    return B


# ------------------------------------------------------------------ Porta Romana (1327)
@preset('firenze_portaromana')
def portaromana(ctx):
    """u = verso del passaggio (+u = fuori citta'). Un solo grande fornice, blocco basso e largo in pietra, merli."""
    B, F = Builder(ctx), ctx.F
    ST, TRIM = '#b9a17a', '#d8c6a0'
    hd, hw, H = 7.0, 10.0, 23.0
    R, spring = 4.0, 9.0
    for sg in (-1, 1): _box(B, F, -hd, hd, *sorted((sg * R, sg * hw)), -3, spring, ST, 0.2, 'body')
    for i in range(7):
        za, zb = spring + R * i / 7, spring + R * (i + 1) / 7
        w = R * math.sqrt(max(0.0, 1 - ((i + 0.5) / 7) ** 2))
        for sg in (-1, 1):
            _box(B, F, -hd, hd, *sorted((sg * w, sg * hw)), za, zb, ST, 0.35, 'body')
            for s_ in (-hd, hd): _box(B, F, s_ - 0.4, s_ + 0.4, *sorted((sg * w, sg * (w + 1.0))), za, zb + 0.3, TRIM, 0.4, 'body')
    _box(B, F, -hd, hd, -hw, hw, spring + R, H, ST, 0.55, 'body')
    for u_, s_ in ((-hd, -1), (hd, 1)):
        for t in (-6.0, 0.0, 6.0): _rarch(B, F, u_, t, 0 if s_ > 0 else 180, 15.5, 19.5, 2.4, 0.6, 'body', out=0.45)
    _box(B, F, -hd - 0.9, hd + 0.9, -hw - 0.9, hw + 0.9, H, H + 1.4, TRIM, 0.75, 'roof')
    B.merlons(F.rect(-hd - 0.9, hd + 0.9, -hw - 0.9, hw + 0.9), H + 1.4, ST, f=0.9, g='roof', mh=2.4, mw=2.0, gap=1.8)
    B.hip(F.rect(-hd + 1.5, hd - 1.5, -hw + 1.5, hw - 1.5), H + 1.4, 4.0, TILE, f=0.95, g='roof')
    B.clear_geoms = [F.rect(-hd - 3, hd + 3, -hw - 2, hw + 2)]
    return B


# ------------------------------------------------------------------ stazione di Santa Maria Novella (1932-1934)
@preset('firenze_stazione')
def stazione(ctx):
    """Edificio viaggiatori basso e orizzontale in pietraforte sull'impronta OSM (footprint), tetto piano, nastro di vetro
    (la 'cascata'), pensiline sui binari. u = lungo il fronte."""
    B = Builder(ctx)
    ST, ST2, GLASS = '#9a8266', '#c2ab88', '#9fc6d6'
    fp = ctx.fp
    B.prism(fp, 0, 11.0, ST, f=0.2, g='body', simp=0, top='#cfc5b0')
    for z in (3.2, 6.4, 9.6):
        B.prism(fp.buffer(0.35, join_style=2), z, z + 0.45, ST2, f=0.4, g='body', simp=0, top='#cfc5b0')
    B.prism(fp.buffer(0.7, join_style=2), 11.0, 12.0, ST2, f=0.6, g='roof', simp=0, top='#cfc5b0')
    c = fp.exterior.coords
    def xy(p): return Frame(p[0], p[1], 0.0)
    front = [(-539, 500), (-500, 496), (-468, 506), (-432, 537), (-402, 550)]   # fronte sulla piazza (metri locali)
    for i, ((ax, ay), (bx, by)) in enumerate(zip(front, front[1:])):
        L = math.hypot(bx - ax, by - ay); G = Frame((ax + bx) / 2, (ay + by) / 2, math.degrees(math.atan2(by - ay, bx - ax)))
        for k in range(int(L / 3.2)):
            u = -L / 2 + 1.6 + 3.2 * k
            _box(B, G, u - 1.0, u + 1.0, -1.6, -0.2, 0.3, 7.6, DARK, 0.5, 'body')
        if i == 2:                                  # la cascata di vetro che scavalca il tetto
            for k in range(7):
                u = -12.0 + 4.0 * k
                _box(B, G, u - 1.5, u + 1.5, -1.9, 0.2, 2.0, 15.0, GLASS, 0.8, 'roof')
                _box(B, G, u - 1.5, u + 1.5, -1.9, 32.0, 14.2, 15.0, GLASS, 0.85, 'roof')
    for k in range(6):                              # pensiline dei binari (verso nord-ovest)
        ax, ay = -568.0 + 17.0 * k, 575.0 + 4.0 * k
        G = Frame(ax, ay, 112.0)
        _box(B, G, 4.0, 105.0, -3.6, 3.6, 5.2, 6.0, '#d7d2c6', 0.5 + 0.05 * k, 'shed')
        for u in range(10, 105, 16): _box(B, G, u - 0.5, u + 0.5, -0.5, 0.5, 0, 5.2, '#77746e', 0.45 + 0.05 * k, 'shed')
    G = Frame(-525.0, 635.0, 112.0)
    B.clear_geoms = [fp.buffer(2.0), G.rect(-62.0, 62.0, -52.0, 52.0)]
    return B
