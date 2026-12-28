# Palazzo Reale di Madrid (1738-1755): quadrato attorno al cortile, basamento di granito bugnato, piani alti in pietra bianca di
# Colmenar, ordine gigante (colonne al centro, lesene altrove), balaustra con statue, attico centrale con orologio e frontone,
# tetti d'ardesia, ali porticate della Plaza de la Armeria. Metri, facciata principale verso -y (sud), x = est. Proporzioni semplificate.
import math

GRAN, GRAN2, LIME, TRIM, SLATE, PAVE, PAVE2, IRON = '#a19d94', '#77736c', '#e3dccb', '#f2ecdd', '#5f6873', '#c9bea6', '#a89d88', '#3b3a38'
H = 68.0                                                                 # semilato


def parts(y0, y1):
    out = []
    year = lambda z: y0 + (y1 - y0) * min(1, z / 40)

    def prism(r, z0, z1, c, y=None, **kw): out.append(dict(t='prism', r=r, z0=z0, z1=z1, c=c, y=year(z0) if y is None else y, **kw))
    def box(x, y, hx, hy, z0, z1, c, **kw): prism([(x - hx, y - hy), (x + hx, y - hy), (x + hx, y + hy), (x - hx, y + hy)], z0, z1, c, **kw)
    def cyl(x, y, r0, r1, z0, z1, c, seg=10): out.append(dict(t='cyl', cx=x, cy=y, r0=r0, r1=r1, z0=z0, z1=z1, c=c, y=year(z0), seg=seg))

    def poly(x, y, u, prof, depth, fill, z0, z1, yy, lit=0):             # lastra verticale di profilo libero sul muro
        v = (-u[1], u[0]); hw = max(abs(a) for a, _ in prof)
        ring = [(x + u[0] * s * hw + v[0] * d * depth, y + u[1] * s * hw + v[1] * d * depth) for s, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        out.append(dict(t='arch', prof=prof, u=u, v=v, m=(x, y), dp=depth, z0=z0, z1=z1, r=ring, c='#1b1714', fill=fill, lit=lit, y=yy))

    def arched(hw, z0, z1, arch=True):
        if not arch: return [(-hw, z0), (hw, z0), (hw, z1), (-hw, z1)]
        zs = z1 - hw
        return [(-hw, z0), (hw, z0)] + [(hw * math.cos(k / 8 * math.pi), zs + hw * math.sin(k / 8 * math.pi)) for k in range(9)]

    n_win = [0]
    def window(x, y, u, nx, ny, hw, z0, z1, off, arch=True):             # cornice bianca + vetro (acceso la sera)
        n_win[0] += 1
        poly(x + nx * off, y + ny * off, u, arched(hw + .45, z0 - .35, z1 + .45, arch), .28, TRIM, z0 - .35, z1 + .45, year(z0))
        poly(x + nx * off, y + ny * off, u, arched(hw, z0, z1, arch), .42, '#2b2a2c', z0, z1, year(z0) + .1,
             0 if n_win[0] % 7 == 3 else 2.2 + (n_win[0] % 3) * .6)

    def facade(ax, ay, bx, by, nx, ny, giant, statues=True):
        """tratto di facciata da a a b, normale esterna (nx, ny); giant = 'col' (colonne) | 'pil' (lesene)"""
        ln = math.hypot(bx - ax, by - ay); u = ((bx - ax) / ln, (by - ay) / ln); n = max(1, round(ln / 6.4)); step = ln / n
        def slab(o0, o1, z0, z1, c, ext=0.0, **kw):
            p, q = (ax - u[0] * ext, ay - u[1] * ext), (bx + u[0] * ext, by + u[1] * ext)
            prism([(p[0] + nx * o0, p[1] + ny * o0), (q[0] + nx * o0, q[1] + ny * o0), (q[0] + nx * o1, q[1] + ny * o1), (p[0] + nx * o1, p[1] + ny * o1)], z0, z1, c, **kw)
        for k in range(8):                                                # bugnato: corsi alterni sporgenti
            slab(-1, .75 if k % 2 == 0 else .15, 1.4 * k, 1.4 * k + 1.4, GRAN if k % 2 == 0 else GRAN2, flat=True)
        slab(-1, 1.3, 11.2, 12.4, TRIM, 1.0)
        slab(-1, 0, 12.4, 27.6, LIME)
        slab(-1, 1.1, 27.6, 28.6, TRIM, .8); slab(-1, .7, 28.6, 30.0, LIME, .4); slab(-1, 1.8, 30.0, 31.0, TRIM, 1.4)
        slab(.6, 1.3, 31.0, 31.5, TRIM); slab(.6, 1.3, 33.2, 33.8, TRIM)                       # balaustra
        for k in range(int(ln / 1.6)):
            s = .8 + 1.6 * k; x, y = ax + u[0] * s + nx * .95, ay + u[1] * s + ny * .95
            box(x, y, .28, .28, 31.5, 33.2, TRIM, flat=True)
        for i in range(n):
            s = (i + .5) * step; x, y = ax + u[0] * s, ay + u[1] * s
            window(x, y, u, nx, ny, 1.25, 1.6, 6.2, .75)                   # piano terra e ammezzato
            window(x, y, u, nx, ny, .9, 7.8, 10.0, .75, False)
            window(x, y, u, nx, ny, 1.3, 13.6, 19.0, .05)                  # piano nobile, secondo piano, sottotetto
            window(x, y, u, nx, ny, 1.0, 21.0, 24.0, .05, False)
            window(x, y, u, nx, ny, .85, 25.0, 26.8, .05)
            box(x + nx * .9, y + ny * .9, abs(u[0]) * 2.0 + abs(nx) * .8, abs(u[1]) * 2.0 + abs(ny) * .8, 13.0, 13.4, TRIM, flat=True)   # balcone
            poly(x + nx * .2, y + ny * .2, u, [(-2.0, 19.8), (2.0, 19.8), (0, 20.8)], .4 if i % 2 else .3, TRIM, 19.8, 20.8, year(20))   # timpani
        for i in range(n + 1):
            s = min(max(i * step, .9), ln - .9); x, y = ax + u[0] * s, ay + u[1] * s
            if giant == 'col':
                px, py = x + nx * 1.3, y + ny * 1.3
                box(px, py, 1.15, 1.15, 11.2, 13.6, TRIM)
                cyl(px, py, .85, .72, 13.6, 26.2, TRIM, 12)
                box(px, py, 1.2, 1.2, 26.2, 27.6, TRIM)
            else:
                box(x + nx * .4, y + ny * .4, .75 if ny else .55, .75 if nx else .55, 12.4, 26.4, TRIM, flat=True)
                box(x + nx * .5, y + ny * .5, 1.05 if ny else .7, 1.05 if nx else .7, 26.4, 27.6, TRIM, flat=True)
            if statues:
                px, py = x + nx * .9, y + ny * .9
                box(px, py, .7, .7, 33.8, 34.6, TRIM, flat=True)
                cyl(px, py, .65, .4, 34.6, 36.8, TRIM, 8); cyl(px, py, .38, .3, 36.8, 37.9, TRIM, 8)

    # nucleo (sotto le facciate), cortile e tetti
    W = 27.0                                                              # spessore delle maniche
    wings = [(0, -H + W / 2, H - 1, W / 2 - .9), (0, H - W / 2, H - 1, W / 2 - .9), (-H + W / 2, 0, W / 2 - .9, H - W), (H - W / 2, 0, W / 2 - .9, H - W)]
    for x, y, hx, hy in wings:
        for k in range(5): box(x, y, hx, hy, 6.04 * k, 6.04 * (k + 1), LIME)    # il nucleo sale insieme alle facciate
        ring = [(x - hx + 2.5, y - hy + 2.5), (x + hx - 2.5, y - hy + 2.5), (x + hx - 2.5, y + hy - 2.5), (x - hx + 2.5, y + hy - 2.5)]
        out.append(dict(t='hip', r=ring, z0=30.2, rh=7.5, c=SLATE, y=year(34), flat=True))
        along_x = hx > hy
        for k in range(int((hx if along_x else hy) * 2 / 9) - 1):          # abbaini e camini
            s = -(hx if along_x else hy) + 9 + 9 * k
            for side in (-1, 1):
                px, py = (x + s, y + side * (hy - 4.6)) if along_x else (x + side * (hx - 4.6), y + s)
                box(px, py, .8, .8, 31.5, 34.2, TRIM, flat=True); box(px, py, 1.1, 1.1, 34.2, 34.9, SLATE, flat=True)
    # facciate esterne: padiglioni d'angolo sporgenti, ali con lesene, corpo centrale con colonne
    for nx, ny, south in ((0, -1, True), (1, 0, False), (0, 1, False), (-1, 0, False)):
        def P(s, o): return (-ny * s + nx * (H + o), nx * s + ny * (H + o))          # s lungo la facciata, o in fuori
        for s0, s1, o, g in ((-H - 3, -H + 19, 3, 'pil'), (-H + 19, -18, 0, 'pil'), (-18, 18, 4 if south else 2.5, 'col'), (18, H - 19, 0, 'pil'), (H - 19, H + 3, 3, 'pil')):
            a, b = P(s0, o), P(s1, o); facade(a[0], a[1], b[0], b[1], nx, ny, g)
            if o:                                                          # fianchi degli avancorpi
                for s, d in ((s0, -1), (s1, 1)):
                    if abs(s) < H:
                        p, q = P(s, 0), P(s, o); tx, ty = -ny * d, nx * d
                        e = (p, q) if d < 0 else (q, p)
                        prism([P(s - .5 * d, 0), P(s - .5 * d, o), P(s, o), P(s, 0)], 0, 31, LIME)

    # facciate del cortile (porticato ad archi su due piani)
    C = H - W
    for nx, ny in ((0, 1), (-1, 0), (0, -1), (1, 0)):
        u = (-ny, nx)
        for i in range(12):
            s = -C + (i + .5) * 2 * C / 12; x, y = -nx * C + u[0] * s, -ny * C + u[1] * s
            window(x, y, u, nx, ny, 2.2, .8, 9.0, .15); window(x, y, u, nx, ny, 2.0, 13.0, 22.0, .15); window(x, y, u, nx, ny, 1.0, 24.0, 26.6, .15)
        box(-nx * (C - .5), -ny * (C - .5), C if ny else .6, C if nx else .6, 10.6, 11.6, TRIM, flat=True)
    box(0, 0, C, C, 0, .4, PAVE, flat=True)

    # attico centrale: orologio, stemma, frontone, campanile a vela
    Y = -H - 4
    box(0, Y + 2.0, 12.5, 2.2, 31, 40.5, LIME); box(0, Y + 2.0, 13.3, 2.8, 40.5, 41.7, TRIM)
    u = (1, 0); F = Y - .4
    circle = lambda r, zc: [(r * math.cos(k / 24 * 6.2832), zc + r * math.sin(k / 24 * 6.2832)) for k in range(24)]
    poly(0, F, u, circle(3.9, 36.4), .3, TRIM, 32.5, 40.3, year(36))
    poly(0, F, u, circle(3.1, 36.4), .45, '#f7f1dc', 33.3, 39.5, year(37), .9)
    for k in range(12):
        a = k / 12 * 6.2832; x, z = 2.55 * math.sin(a), 36.4 + 2.55 * math.cos(a)
        poly(x, F, u, [(-.17, z - .2), (.17, z - .2), (.17, z + .2), (-.17, z + .2)], .55, '#1f1d1c', z - .2, z + .2, year(38))
    poly(0, F, u, [(-.22, 36.2), (.22, 36.2), (.18, 38.7), (-.18, 38.7)], .62, '#1f1d1c', 36.2, 38.7, year(38))       # lancette
    poly(0, F, u, [(-.1, 36.1), (.1, 36.7), (-1.9, 37.6), (-2.0, 37.2)], .65, '#1f1d1c', 36.1, 37.6, year(38))
    for s in (-1, 1):
        for x in (6.5, 10.8): box(s * x, Y - .2, .8, .5, 31, 40.5, TRIM, flat=True)
        box(s * 8.7, Y - .1, 1.1, .35, 33.5, 38.5, '#cfc6b0', flat=True)
        cyl(s * 12, Y + 1, .9, .5, 41.7, 45.0, TRIM, 8); cyl(s * 12, Y + 1, .45, .35, 45.0, 46.4, TRIM, 8)
    poly(0, Y + 1.0, u, [(-10, 41.7), (10, 41.7), (0, 47.6)], 1.6, TRIM, 41.7, 47.6, year(42))
    poly(0, Y - .7, u, [(-7.6, 42.3), (7.6, 42.3), (0, 46.6)], .2, '#d3cab4', 42.3, 46.6, year(43))
    for s in (-1, 1): box(s * 2.0, Y + 1.0, .5, .8, 46.5, 51.5, TRIM, flat=True)
    box(0, Y + 1.0, 2.9, 1.0, 51.5, 52.3, TRIM, flat=True)
    cyl(0, Y + 1.0, 1.4, .7, 47.8, 50.6, '#8a7b52', 12)                     # campana
    cyl(0, Y + 1.0, 2.0, .2, 52.3, 55.0, SLATE, 8)

    # Plaza de la Armeria: pavimento a riquadri, ali porticate, padiglioni, cancellata
    D = 62.0; yS = -H - D
    box(0, -H - D / 2, H - 9, D / 2, 0, .3, PAVE, flat=True)
    for k in range(-4, 5): box(k * 12, -H - D / 2, .35, D / 2, .3, .42, PAVE2, flat=True)
    for k in range(1, 6): box(0, -H - k * 11, H - 9, .35, .3, .42, PAVE2, flat=True)
    for s in (-1, 1):
        x = s * (H - 4)
        box(x, -H - D / 2 - 1.5, 5, D / 2 - 1.5, 0, 12.5, LIME)
        box(x, -H - D / 2 - 1.5, 5.6, D / 2 - 1.2, 12.5, 13.5, TRIM)
        out.append(dict(t='hip', r=[(x - 4, yS), (x + 4, yS), (x + 4, -H - 4), (x - 4, -H - 4)], z0=13.5, rh=3.6, c=SLATE, y=year(34), flat=True))
        for i in range(10):
            y = -H - 6 - i * 5.6
            for nx in (-1, 1):
                window(x + nx * 5, y, (0, -nx), nx, 0, 1.6, .5, 6.4, .05); window(x + nx * 5, y, (0, -nx), nx, 0, .9, 8.0, 11.0, .05, False)
        box(x, yS - 1, 6.5, 6.0, 0, 16, LIME); box(x, yS - 1, 7.1, 6.6, 16, 17, TRIM)
        out.append(dict(t='hip', r=[(x - 6, yS - 6.5), (x + 6, yS - 6.5), (x + 6, yS + 4.5), (x - 6, yS + 4.5)], z0=17, rh=4.5, c=SLATE, y=year(36), flat=True))
        for xx in (x - 3, x + 3): window(xx, yS - 7, (1, 0), 0, -1, 1.3, .5, 6.6, .05); window(xx, yS - 7, (1, 0), 0, -1, 1.0, 9.0, 12.6, .05)
    for k in range(-25, 26):
        if abs(k) > 2: box(k * 2.2, yS - 1, .16, .16, .3, 4.0, IRON, flat=True)
        elif abs(k) == 2: box(k * 2.6, yS - 1, .9, .9, .3, 7.0, TRIM)
    for s in (-1, 1): box(s * 31.5, yS - 1, 24.5, .14, 3.4, 3.7, IRON, flat=True)
    return out


VIEW = dict(fill=.485, z0=.34, z1=.60, night_sun=1.1, night_sky=1.5, scaffold=False,
            lamps=[(x, -H - 13, 3.0, 2600, (1, .72, .44)) for x in (-52, -35, -18, 0, 18, 35, 52)] +
                  [(x, y, 6.0, 5000, (1, .7, .42)) for x, y in ((0, 0), (85, -30), (85, 30), (-85, -30), (-85, 30), (0, 85))])
