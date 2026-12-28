# Nuevo Estadio Chamartin (dal 1955 Santiago Bernabeu) com'era all'apertura del 14/12/1947: catino scoperto in cemento, gradinata
# bassa + due anfiteatri su ovest, nord e sud; il lato est senza anfiteatri (ferro di cavallo). Metri, centro campo (0,0),
# x = est, campo lungo nord-sud. Facciata, ingressi e torri scala: disegno nostro (nessuna fonte li descrive).
import math

CONC, CONC2, RISER, WALL, TRIM, GRASS, GRASS2, LINE, TRACK = '#b9b4a8', '#a7a297', '#6f6b63', '#cfc3aa', '#e4dccb', '#56703c', '#61793f', '#e8e6dc', '#8d7a62'
N = 96
PA, PB = 42.0, 61.0                      # semiassi del bordo interno delle tribune


def pt(i, off):
    t = i / N * 2 * math.pi; c, s = math.cos(t), math.sin(t); e = 2 / 3.4          # rettangolo smussato
    return ((PA + off) * math.copysign(abs(c) ** e, c), (PB + off) * math.copysign(abs(s) ** e, s))


def east(i): return math.cos((i + .5) / N * 2 * math.pi) > .80                      # lato est: solo la gradinata bassa


def parts(y0, y1):
    out = []
    year = lambda z: y0 + (y1 - y0) * min(1, z / 34)

    def prism(r, z0, z1, c, y=None, **kw): out.append(dict(t='prism', r=r, z0=z0, z1=z1, c=c, y=year(z0) if y is None else y, **kw))
    def box(x, y, hx, hy, z0, z1, c, **kw): prism([(x - hx, y - hy), (x + hx, y - hy), (x + hx, y + hy), (x - hx, y + hy)], z0, z1, c, **kw)
    def seg(i, o0, o1, z0, z1, c, j=1, **kw): prism([pt(i, o0), pt(i, o1), pt(i + j, o1), pt(i + j, o0)], z0, z1, c, **kw)

    def opening(x, y, u, hw, z0, z1, depth, yy, lit=0):
        v = (-u[1], u[0]); zs = z1 - hw * .9
        prof = [(-hw, z0), (hw, z0)] + [(hw * math.cos(k / 8 * math.pi), zs + hw * .9 * math.sin(k / 8 * math.pi)) for k in range(9)]
        ring = [(x + u[0] * s * hw + v[0] * d * depth, y + u[1] * s * hw + v[1] * d * depth) for s, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        out.append(dict(t='arch', prof=prof, u=u, v=v, m=(x, y), dp=depth, z0=z0, z1=z1, r=ring, c='#1b1714', y=yy, lit=lit))

    def along(i, off):                                                  # punto medio e direzione del segmento i
        a, b = pt(i, off), pt(i + 1, off); ln = math.dist(a, b)
        return (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln), ln

    # campo 105 x 70 a strisce, linee, porte
    prism([pt(i, .5) for i in range(N)], 0, .25, TRACK, y0, flat=True)
    for k in range(12):
        box(0, -52.5 + 8.75 * k + 4.375, 35, 4.375, .25, .4, GRASS if k % 2 else GRASS2, flat=True)
    def line(x0, y0_, x1, y1_, w=.55):
        dx, dy = x1 - x0, y1_ - y0_; ln = math.hypot(dx, dy); nx, ny = -dy / ln * w, dx / ln * w
        prism([(x0 - nx, y0_ - ny), (x1 - nx, y1_ - ny), (x1 + nx, y1_ + ny), (x0 + nx, y0_ + ny)], .4, .55, LINE, y0 + .8, flat=True)
    for x in (-34, 34): line(x, -52, x, 52)
    for y in (-52, 0, 52): line(-34, y, 34, y)
    for k in range(32):
        a, b = k / 32 * 6.2832, (k + 1) / 32 * 6.2832; line(9.15 * math.cos(a), 9.15 * math.sin(a), 9.15 * math.cos(b), 9.15 * math.sin(b))
    for s in (-1, 1):
        for hw, d in ((20.16, 16.5), (9.16, 5.5)):
            line(-hw, s * 52, -hw, s * (52 - d)); line(hw, s * 52, hw, s * (52 - d)); line(-hw, s * (52 - d), hw, s * (52 - d))
        for x in (-3.9, 3.9): box(x, s * 52.6, .3, .3, .4, 3.4, LINE, flat=True)
        box(0, s * 52.6, 4.2, .3, 3.1, 3.5, LINE, flat=True)
        for k in range(9): box(-3.6 + .9 * k, s * 55, .07, .07, .4, 2.6, '#cfcdc4', flat=True)
        box(0, s * 55, 3.9, .1, 2.5, 2.65, '#cfcdc4', flat=True)

    # gradinate: (offset iniziale, gradoni, profondita', quota iniziale, alzata)
    TIERS = ((1.0, 11, 1.7, 1.2, .75), (21.5, 9, 1.6, 12.0, 1.05), (37.0, 8, 1.6, 24.0, 1.15))
    for i in range(N):
        for k, (o0, n, d, z0, r) in enumerate(TIERS):
            if east(i) and k: continue
            for s in range(n):
                o = o0 + s * d; z = z0 + s * r
                zb = 0 if k == 0 else z - 1.6
                seg(i, o, o + d * .68, zb, z, CONC if i % 8 else CONC2)
                seg(i, o + d * .68, o + d, zb, z + r * .55, RISER, flat=True)      # alzata in ombra: i gradoni si leggono
            if i % 8 == 0:                                                        # scalette chiare tra i settori
                for s in range(n): seg(i, o0 + s * d, o0 + s * d + d, z0 + s * r + r * .5, z0 + s * r + r * .72, TRIM, j=.3, flat=True)
            zt = z0 + n * r
            if k < 2 and not east(i):                                             # parapetto e galleria sotto l'anfiteatro
                nx = TIERS[k + 1]
                seg(i, o0 + n * d, nx[0], 0, zt, RISER)
                seg(i, nx[0] - .9, nx[0], nx[3] - 1.6, nx[3] + .9, TRIM)
                if i % 4 == 2:
                    x, y, u, ln = along(i, nx[0] - 1.1); opening(x, y, u, 1.5, zt, nx[3] - 1.7, .35, year(zt), 2.5)
            if i % 12 == 6 and k == 0:                                            # vomitori nella gradinata bassa
                x, y, u, ln = along(i, o0 + 6 * d); opening(x, y, u, 1.7, z0 + 6 * r - .5, z0 + 6 * r + 2.6, d * .9, year(9))

        # muro esterno: zoccolo, ingressi ad arco, due ordini di finestre, lesene, cornici
        o = 21.5 if east(i) else 50.0; top = 11.5 if east(i) else 34.0
        seg(i, o, o + 2.2, 0, top, WALL)
        seg(i, o, o + 3.0, top, top + 1.3, TRIM)
        x, y, u, ln = along(i, o + 2.25)
        opening(x, y, u, min(2.1, ln * .34), 0, 7.2, .5, year(1), 3.2)
        seg(i, o + 2.0, o + 3.4, 0, top + 2.6, TRIM, j=.16)
        if not east(i):
            seg(i, o, o + 2.8, 9.2, 10.4, TRIM); seg(i, o, o + 2.8, 21.4, 22.4, TRIM)
            for z0, z1 in ((12, 19), (24.5, 31)):
                opening(x, y, u, min(1.4, ln * .22), z0, z1, .5, year(z0), 3.0 if (i + z0 // 12) % 4 else 0)

    # testate dei due bracci del ferro di cavallo: chiusura a gradoni
    for i in range(N):
        if not east(i) and (east((i + 1) % N) or east((i - 1) % N)):
            seg(i, 21.5, 36.0, 0, 22.5, WALL, j=.5); seg(i, 36.0, 52.0, 0, 34, WALL, j=.5)

    # torri scala con scale a vista (finestre sfalsate)
    for a in (43, 135, 180, 225, 317):
        i = a / 360 * N; x, y = pt(i, 54.0); hh = 42 if a == 180 else 39
        box(x, y, 6.5, 6.5, 0, hh, WALL)
        for z in (9.2, 21.4, hh): box(x, y, 7.3, 7.3, z, z + 1.2, TRIM)
        box(x, y, 4.2, 4.2, hh + 1.2, hh + 5, WALL); box(x, y, 5, 5, hh + 5, hh + 6, TRIM)
        for nx, ny in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            opening(x + nx * 6.6, y + ny * 6.6, (-ny, nx), 2.0, 0, 7.5, .3, year(1), 3.2)
            for k in range(5):
                z = 11.5 + 5.4 * k
                if z < hh - 4: opening(x + nx * 6.6 - ny * (2.4 if k % 2 else -2.4), y + ny * 6.6 + nx * (2.4 if k % 2 else -2.4), (-ny, nx), 1.1, z, z + 3.6, .3, year(z), 3.0)

    # palco d'onore sul lato ovest, pennoni e bandiere
    for i in range(N):
        t = (i + .5) / N * 2 * math.pi
        if i % 4 == 0 and not east(i):
            x, y = pt(i, 51.5); box(x, y, .28, .28, 35.3, 45, TRIM, flat=True)
            u = along(i, 51.5)[2]
            prism([(x, y), (x + u[0] * 4.5, y + u[1] * 4.5), (x + u[0] * 4.5 + .4, y + u[1] * 4.5 + .4), (x + .4, y + .4)], 42, 44.8,
                  '#e6e2d8', flat=True)
    return out


VIEW = dict(fill=.485, z0=.60, z1=.78, night_sun=1.5, night_sky=1.6, scaffold=False,
            lamps=[(x, y, 30, 14000, (1, .82, .6)) for x in (-25, 25) for y in (-40, 40)] +
                  [(x, y, 6, 9000, (1, .66, .36)) for x, y in ((125, -70), (125, 70), (125, 0), (0, 140), (0, -140), (-125, 0))])
