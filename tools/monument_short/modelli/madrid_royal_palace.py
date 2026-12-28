# Palazzo Reale di Madrid. Solo cio' che si vede in foto/pianta/testo: vedi RIFERIMENTI_MADRID.md.
# Metri, x = est, y = nord (facciata fotografata = nord). Pianta OSM, campate contate sulla foto da nord.
import math

GRAN, GRAN2, WALL, TRIM, LEAD, PAVE, IRON, GLASS = '#c3bcae', '#aaa396', '#cbc9c2', '#eeeade', '#7c848d', '#bdb4a0', '#3b3a38', '#2b2a2c'
T = 9.5                                                                  # quota del palazzo sul terrapieno nord
# ali della Plaza de la Armeria, dalla pianta
WING_W = [(-57.7, -76), (-57.7, -228), (-88, -229), (-87, -180), (-68, -180), (-68.6, -140.5), (-89, -140), (-88.6, -73.5), (-64, -73.5), (-64, -76)]
WING_E = [(52, -81), (54, -228), (84, -227), (84, -102), (66, -102), (66, -76), (52, -76)]


def parts(y0, y1):
    out = []
    year = lambda z: y0 + (y1 - y0) * min(1, max(0, z) / 50)

    def prism(r, z0, z1, c, y=None, **kw): out.append(dict(t='prism', r=r, z0=z0, z1=z1, c=c, y=year(z0) if y is None else y, **kw))
    def rbox(x0, x1, ya, yb, z0, z1, c, **kw): prism([(x0, ya), (x1, ya), (x1, yb), (x0, yb)], z0, z1, c, **kw)
    def box(x, y, hx, hy, z0, z1, c, **kw): rbox(x - hx, x + hx, y - hy, y + hy, z0, z1, c, **kw)
    def cyl(x, y, r0, r1, z0, z1, c, seg=10): out.append(dict(t='cyl', cx=x, cy=y, r0=r0, r1=r1, z0=z0, z1=z1, c=c, y=year(z0), seg=seg))

    def panel(x, y, u, prof, depth, fill, z0, z1, lit=0, dz=0):
        v = (-u[1], u[0]); hw = max(abs(a) for a, _ in prof)
        ring = [(x + u[0] * s * hw + v[0] * d * depth, y + u[1] * s * hw + v[1] * d * depth) for s, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        out.append(dict(t='arch', prof=prof, u=u, v=v, m=(x, y), dp=depth, z0=z0, z1=z1, r=ring, c='#1b1714', fill=fill, lit=lit, y=year(z0) + dz))

    R = lambda hw, z0, z1: [(-hw, z0), (hw, z0), (hw, z1), (-hw, z1)]
    A = lambda hw, z0, z1: [(-hw, z0), (hw, z0)] + [(hw * math.cos(k / 8 * math.pi), z1 - hw + hw * math.sin(k / 8 * math.pi)) for k in range(9)]
    n_win = [0]

    def window(x, y, u, nx, ny, hw, z0, z1, off, arch=False, lit=True):    # cornice chiara + vetro
        n_win[0] += 1; f = A if arch else R
        panel(x + nx * off, y + ny * off, u, f(hw + .45, z0 - .35, z1 + .4), .22, TRIM, z0 - .35, z1 + .4)
        panel(x + nx * off, y + ny * off, u, f(hw, z0, z1), .34, GLASS, z0, z1,
              0 if (not lit or n_win[0] % 7 == 3) else 2.2 + (n_win[0] % 3) * .6, .1)

    def facade(a, b, nx, ny, n, kind, plinth=True):
        """tratto da a a b (normale esterna nx, ny) con n campate; kind: 'pav' (colonne, 3 campate), 'rec' (lesene), 'cen' (colonne)"""
        ln = math.dist(a, b); u = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln); step = ln / n
        def P(s, o): return (a[0] + u[0] * s + nx * o, a[1] + u[1] * s + ny * o)
        def slab(o0, o1, z0, z1, c, ext=0.0, **kw): prism([P(-ext, o0), P(ln + ext, o0), P(ln + ext, o1), P(-ext, o1)], T + z0, T + z1, c, **kw)
        # basamento bugnato (due ordini + ammezzati)
        for k in range(13): slab(-1, .7 if k % 2 == 0 else .35, k * 1.14, (k + 1) * 1.14, GRAN if k % 2 == 0 else GRAN2, flat=True)
        slab(-1, 1.0, 5.9, 6.4, GRAN, .3)
        slab(-1, 1.2, 14.8, 15.8, TRIM, .8)
        slab(-1, 0, 15.8, 28.4, WALL)
        slab(-1, 1.0, 28.4, 29.4, TRIM, .6); slab(-1, .6, 29.4, 30.3, WALL, .3); slab(-1, 1.6, 30.3, 31.2, TRIM, 1.2)
        slab(.5, 1.1, 31.2, 31.7, TRIM); slab(.5, 1.1, 33.5, 34.1, TRIM)
        for k in range(int(ln / 1.1)):
            x, y = P(.55 + 1.1 * k, .8); box(x, y, .2, .2, T + 31.7, T + 33.5, TRIM, flat=True)
        for i in range(n):
            s = (i + .5) * step; x, y = P(s, 0); mid = i == n // 2
            door = mid and kind != 'cen'
            if door: window(x, y, u, nx, ny, 1.3, T + .1, T + 4.6, .7)
            elif kind == 'cen' and mid: window(x, y, u, nx, ny, 1.4, T + .1, T + 5.0, .7)
            else: window(x, y, u, nx, ny, .75, T + 1.8, T + 3.9, .7)
            window(x, y, u, nx, ny, .5, T + .4, T + .9, .7, lit=False)
            if kind == 'cen' and mid: window(x, y, u, nx, ny, 1.9, T + 7.0, T + 13.4, .75, arch=True)
            else:
                window(x, y, u, nx, ny, 1.0, T + 7.3, T + 10.6, .7)
                q = P(s, 1.15); box(q[0], q[1], abs(u[0]) * 1.8 + abs(nx) * .5, abs(u[1]) * 1.8 + abs(ny) * .5, T + 11.1, T + 11.5, TRIM, flat=True)
                window(x, y, u, nx, ny, .7, T + 12.2, T + 13.5, .7)
            # piano nobile con balcone e timpani alternati
            window(x, y, u, nx, ny, .95, T + 16.3, T + 20.0, .05)
            q = P(s, .9); box(q[0], q[1], abs(u[0]) * 1.7 + abs(nx) * .12, abs(u[1]) * 1.7 + abs(ny) * .12, T + 17.1, T + 17.25, IRON, flat=True)
            for j in range(5): r = P(s - 1.5 + .75 * j, .9); box(r[0], r[1], .07, .07, T + 15.9, T + 17.2, IRON, flat=True)
            if not (kind == 'cen' and mid):
                seg_ = (i % 2 == 0) == (kind == 'rec')
                top = [(1.7 * math.cos(k / 8 * math.pi), T + 20.8 + .9 * math.sin(k / 8 * math.pi)) for k in range(9)] if seg_ else [(1.7, T + 20.8), (0, T + 21.9)]
                panel(x + nx * .2, y + ny * .2, u, [(-1.7, T + 20.8)] + ([(1.7, T + 20.8)] + top[1:-1] if seg_ else top), .45, TRIM, T + 20.8, T + 21.9)
            else: window(x, y, u, nx, ny, 1.3, T + 20.4, T + 24.4, .15)
            if not (kind == 'cen' and mid): window(x, y, u, nx, ny, .85, T + 23.0, T + 24.2, .05)
            if kind == 'cen' and i in (1, 3): panel(x + nx * .1, y + ny * .1, u, R(1.1, T + 25.2, T + 27.9), .3, TRIM, T + 25.2, T + 27.9)   # rilievi
            else: window(x, y, u, nx, ny, .85, T + 25.4, T + 27.8, .05)
        for i in range(n + 1):                                              # ordine gigante
            if kind == 'rec' and i in (0, n): continue
            s = min(max(i * step, .9), ln - .9)
            if kind == 'rec':
                x, y = P(s, .35); box(x, y, .75 if ny else .5, .75 if nx else .5, T + 15.8, T + 27.6, TRIM, flat=True)
                box(x, y, 1.0 if ny else .7, 1.0 if nx else .7, T + 27.6, T + 28.4, TRIM, flat=True)
            else:
                x, y = P(s, 1.15)
                box(x, y, 1.0, 1.0, T + 15.8, T + 16.9, TRIM)
                cyl(x, y, .75, .62, T + 16.9, T + 27.4, TRIM, 12)
                box(x, y, 1.05, 1.05, T + 27.4, T + 28.4, TRIM)
            x, y = P(s, .9); box(x, y, .55, .55, T + 31.2, T + 34.4, TRIM, flat=True)          # pilastrino della balaustra
            cyl(x, y, .42, .15, T + 34.4, T + 35.6, TRIM, 8)
        if kind != 'rec':
            for s in (.3, ln - .3):                                          # statue agli angoli sopra il basamento
                x, y = P(s, 1.6); box(x, y, .55, .55, T + 15.8, T + 16.6, TRIM, flat=True)
                cyl(x, y, .55, .35, T + 16.6, T + 18.7, TRIM, 8); cyl(x, y, .3, .28, T + 18.7, T + 19.4, TRIM, 8)
            x, y = P(ln / 2, .9)                                             # stemma sopra la balaustra
            panel(x, y, u, [(-3.0, T + 34.0), (3.0, T + 34.0), (1.8, T + 35.2), (1.3, T + 36.6), (0, T + 37.4), (-1.3, T + 36.6), (-1.8, T + 35.2)], .5, TRIM, T + 34, T + 37.4)

    # --- terrapieno: tutto il palazzo e la piazza stanno su T
    for k in range(5):
        za, zb = T * k / 5, T * (k + 1) / 5
        rbox(-72, 72, -76, 72, za, zb - .12, GRAN)
        rbox(-72.15, 72.15, -76, 72.15, zb - .12, zb, GRAN2, flat=True)
        rbox(-58, 52, -229, -76, za, zb, GRAN)
    for poly in (WING_W, WING_E):                                            # ali: volumi lisci (nessuna foto del prospetto)
        for k in range(8): prism(poly, k * 3.1, (k + 1) * 3.1, GRAN if k < 4 else WALL)
        prism(poly, 24.8, 25.8, TRIM)
    # facciata del terrapieno nord: porte ad arco, finestrelle e oculi, due scale, balaustra
    for x in (-57, 57): window(x, 72, (-1, 0), 0, 1, 2.0, .1, 6.0, .3, arch=True)
    for k in range(-9, 10):
        x = k * 6.6
        if abs(abs(x) - 57) < 4 or abs(abs(x) - 33) < 8: continue
        if k % 3 == 0: panel(x, 72.3, (-1, 0), [(1.0 * math.cos(j / 12 * 6.2832), 4.6 + 1.0 * math.sin(j / 12 * 6.2832)) for j in range(12)], .25, GLASS, 3.6, 5.6)
        else: window(x, 72, (-1, 0), 0, 1, .7, 3.9, 5.3, .3, lit=False)
    for x0 in (-33, 33):
        for d in (-1, 1):                                                    # scala a doppia rampa
            for s in range(16):
                xa, xb = x0 + d * (1.5 + s * .85), x0 + d * (2.35 + s * .85); z = T - (s + 1) * T / 17
                rbox(min(xa, xb), max(xa, xb), 72.2, 76.2, 0, z, GRAN)
                box((xa + xb) / 2, 76.0, .2, .2, z, z + 1.2, TRIM, flat=True)
                box((xa + xb) / 2, 76.0, .5, .3, z + 1.2, z + 1.55, TRIM, flat=True)
        rbox(x0 - 1.5, x0 + 1.5, 72.2, 76.2, 0, T, GRAN)
        window(x0, 76.2, (-1, 0), 0, 1, .9, .1, 4.0, .1, arch=True)
    rbox(-72, 72, 71.4, 72.3, T + 1.3, T + 1.7, TRIM)
    for k in range(-59, 60):
        box(k * 1.2, 71.85, .2, .2, T, T + 1.3, TRIM, flat=True)

    # --- nucleo del palazzo attorno al cortile (±25), e tetti di piombo
    core = [(-61, 61, 25, 56.5), (-61, 61, -71, -25), (-61, -25, -25, 25), (25, 61, -25, 25)]
    for x0, x1, ya, yb in core:
        for k in range(6): rbox(x0, x1, ya, yb, T + k * 5.2, T + (k + 1) * 5.2, WALL)
        out.append(dict(t='hip', r=[(x0 + 1, ya + 1.5), (x1 - 1, ya + 1.5), (x1 - 1, yb - 1.5), (x0 + 1, yb - 1.5)], z0=T + 31.2, rh=5.5, c=LEAD, y=year(T + 34), flat=True))
    for sx in (-1, 1):                                                       # tetti dei padiglioni d'angolo
        for yc in (49, -63):
            x = sx * 55.5
            for k in range(6): box(x, yc, 11, 11, T + k * 5.2, T + (k + 1) * 5.2 - .05, WALL)
            out.append(dict(t='hip', r=[(x - 11, yc - 11), (x + 11, yc - 11), (x + 11, yc + 11), (x - 11, yc + 11)], z0=T + 31.25, rh=6.0, c=LEAD, y=year(T + 36), flat=True))
    for k in range(22):                                                      # comignoli in fila sui tetti
        x = -55 + k * 5.24
        for y in (33, 48, -64, -32): box(x, y, .45, .45, T + 32.5, T + 36.0, TRIM, flat=True); cyl(x, y, .6, .1, T + 36.0, T + 37.0, TRIM, 6)
    for y in range(-20, 25, 6):
        for x in (-52, -34, 34, 52): box(x, y, .45, .45, T + 32.5, T + 36.0, TRIM, flat=True); cyl(x, y, .6, .1, T + 36.0, T + 37.0, TRIM, 6)

    # --- facciate. Nord (fotografata): padiglione 3 / rientranza 5 / corpo centrale 5 / rientranza 5 / padiglione 3
    for sy, yf, yr in ((1, 61.0, 57.0), (-1, -76.0, -72.0)):                 # nord e sud (sud: stesso ritmo, non fotografato)
        def F(x0, x1, y, n, kind):
            p, q = (x1, y), (x0, y)
            if sy < 0: p, q = q, p
            facade(p, q, 0, sy, n, kind)
        F(43.5, 67.5, yf, 3, 'pav'); F(17.5, 43.5, yr, 5, 'rec'); F(-17.5, 17.5, yf, 5, 'cen'); F(-43.5, -17.5, yr, 5, 'rec'); F(-67.5, -43.5, yf, 3, 'pav')
        for x in (43.5, 17.5, -17.5, -43.5):                                 # risvolti degli avancorpi
            rbox(x - .4, x + .4, min(yf, yr), max(yf, yr), T, T + 31.2, WALL)
    for sx in (-1, 1):                                                       # est e ovest: angoli sporgenti, centro rientrato
        def F(ya, yb, x, n, kind):
            p, q = (sx * x, ya), (sx * x, yb)
            if sx < 0: p, q = q, p
            facade(p, q, sx, 0, n, kind)
        F(37, 61, 67.5, 3, 'pav'); F(-52, 37, 62.5, 16, 'rec'); F(-76, -52, 67.5, 3, 'pav')
        for y in (37, -52): rbox(min(sx * 62.5, sx * 67.5), max(sx * 62.5, sx * 67.5), y - .4, y + .4, T, T + 31.2, WALL)

    # --- cortile: pareti, un ordine di finestre alte, balaustra
    rbox(-25, 25, -25, 25, T, T + .4, PAVE, flat=True)
    for nx, ny in ((0, 1), (-1, 0), (0, -1), (1, 0)):
        u = (-ny, nx)
        for i in range(9):
            s = -25 + (i + .5) * 50 / 9; x, y = -nx * 25 + u[0] * s, -ny * 25 + u[1] * s
            window(x, y, u, nx, ny, .9, T + 16.3, T + 20.0, .1); window(x, y, u, nx, ny, .8, T + 25.4, T + 27.8, .1)
        box(-nx * 24.5, -ny * 24.5, 25 if ny else .6, 25 if nx else .6, T + 31.2, T + 32.4, TRIM, flat=True)

    # --- cupola della cappella, al centro dell'ala nord
    cy_ = 42.0
    cyl(0, cy_, 9.0, 9.0, T + 31.2, T + 41.0, TRIM, 8); cyl(0, cy_, 9.8, 9.8, T + 41.0, T + 42.2, TRIM, 8)
    for k in range(8):
        a = k / 8 * 6.2832
        if k != 2: panel(8.6 * math.cos(a), cy_ + 8.6 * math.sin(a), (-math.sin(a), math.cos(a)), A(1.3, T + 35.0, T + 39.5), .35, GLASS, T + 35, T + 39.5, 2.0)
    panel(0, cy_ + 9.2, (-1, 0), [(-5, T + 39.5), (5, T + 39.5), (0, T + 43.0)], .5, TRIM, T + 39.5, T + 43)
    for k in range(10):
        a, b = k / 10 * 1.4, (k + 1) / 10 * 1.4; za, zb = T + 42.2 + 8.5 * math.sin(a), T + 42.2 + 8.5 * math.sin(b)
        cyl(0, cy_, 8.6 * math.cos(a), 8.6 * math.cos(b), za, zb, LEAD, 24)
        rm = 4.3 * (math.cos(a) + math.cos(b))
        for i in range(12): t = (i + .5) / 12 * 6.2832; cyl(rm * math.cos(t), cy_ + rm * math.sin(t), .28, .28, za, zb, TRIM, 6)
    z = T + 50.6
    cyl(0, cy_, 2.4, 2.4, z, z + .6, TRIM, 8); cyl(0, cy_, 1.3, 1.3, z + .6, z + 3.2, TRIM, 8); cyl(0, cy_, 1.8, .3, z + 3.2, z + 4.8, LEAD, 8)
    cyl(0, cy_, .7, .7, z + 4.8, z + 5.8, '#b8953f', 10)

    # --- attico sud: blocco con orologio e coronamento curvo, quattro statue (testo; visto da dietro nella foto)
    rbox(-9, 9, -76.5, -72.5, T + 31.2, T + 39.5, WALL); rbox(-9.6, 9.6, -77, -72, T + 39.5, T + 40.4, TRIM)
    for sy, y in ((1, -72.4), (-1, -76.6)):
        u = (-sy, 0)
        panel(0, y - sy * .3, u, [(9 * math.cos(k / 12 * math.pi), T + 40.4 + 3.6 * math.sin(k / 12 * math.pi)) for k in range(13)], .5, TRIM, T + 40.4, T + 44)
        C = lambda r: [(r * math.cos(k / 20 * 6.2832), T + 40.2 + r * math.sin(k / 20 * 6.2832)) for k in range(20)]
        panel(0, y + sy * .2, u, C(2.9), .2, IRON, T + 37.3, T + 43.1); panel(0, y + sy * .35, u, C(2.4), .2, '#f4efdc', T + 37.8, T + 42.6, .9, .1)
        panel(0, y + sy * .5, u, [(-.15, T + 40.0), (.15, T + 40.0), (.12, T + 42.1), (-.12, T + 42.1)], .15, IRON, T + 40, T + 42.1, 0, .2)
        panel(0, y + sy * .5, u, [(0, T + 40.05), (1.5, T + 40.9), (1.4, T + 41.15), (-.1, T + 40.35)], .15, IRON, T + 40, T + 41.2, 0, .2)
    for x in (-8, -3.6, 3.6, 8):
        h = T + (40.4 if abs(x) > 5 else 43.6)
        cyl(x, -74.5, .8, .45, h, h + 2.2, TRIM, 8); cyl(x, -74.5, .35, .3, h + 2.2, h + 3.0, TRIM, 8)

    # pavimento della Plaza de la Armeria
    rbox(-57.5, 51.8, -229, -76, T, T + .2, PAVE, flat=True)
    return out


VIEW = dict(fill=.40, z0=.27, z1=.55, night_sun=1.2, night_sky=1.5, scaffold=False,
            lamps=[(x, 69, T + 2.5, 2600, (1, .74, .47)) for x in (-56, -37, -19, 0, 19, 37, 56)] +
                  [(x, 86, 3.0, 4000, (1, .72, .44)) for x in (-45, -15, 15, 45)] +
                  [(x, y, T + 6, 6000, (1, .7, .42)) for x, y in ((0, 0), (80, -20), (-80, -20), (0, -100), (0, -190))])
