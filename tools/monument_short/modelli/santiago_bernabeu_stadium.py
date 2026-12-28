# Nuevo Estadio Chamartin (dal 1955 Santiago Bernabeu) come nel 1947. Solo cio' che si vede in foto/testi: vedi RIFERIMENTI_MADRID.md.
# Metri, centro campo (0,0), x = est, campo lungo nord-sud. Lati non fotografati (esterno nord, sud, est): muri lisci.
import math

CONC, CONC2, RISER, WALL, WALL2, TRIM, GRASS, GRASS2, LINE, TRACK, IRON = ('#cbc6ba', '#bdb8ac', '#7d7970', '#d9d3c5', '#bdb6a8', '#ebe6da',
                                                                            '#56703c', '#61793f', '#eae8de', '#b3a996', '#55534f')
PA, PB, EX = 40.0, 58.5, 2 / 4.5          # bordo interno delle tribune (rettangolo dagli angoli smussati)
N = 112


def pt(t, off):
    c, s = math.cos(t), math.sin(t)
    return ((PA + off) * math.copysign(abs(c) ** EX, c), (PB + off) * math.copysign(abs(s) ** EX, s))


def ang(i): return i / N * 2 * math.pi
def east(i): return math.cos(ang(i + .5)) > .80                                   # lato est: solo la gradinata bassa


def parts(y0, y1):
    out = []
    year = lambda z: y0 + (y1 - y0) * min(1, z / 28)

    def prism(r, z0, z1, c, y=None, **kw):                                      # intonaco/cemento liscio, senza conci
        kw.setdefault('flat', True); out.append(dict(t='prism', r=r, z0=z0, z1=z1, c=c, y=year(z0) if y is None else y, **kw))
    def box(x, y, hx, hy, z0, z1, c, **kw): prism([(x - hx, y - hy), (x + hx, y - hy), (x + hx, y + hy), (x - hx, y + hy)], z0, z1, c, **kw)
    def seg(i, o0, o1, z0, z1, c, j=1, **kw): prism([pt(ang(i), o0), pt(ang(i), o1), pt(ang(i + j), o1), pt(ang(i + j), o0)], z0, z1, c, **kw)

    def panel(x, y, u, prof, depth, fill, z0, z1, yy, lit=0):
        v = (-u[1], u[0]); hw = max(abs(a) for a, _ in prof)
        ring = [(x + u[0] * s * hw + v[0] * d * depth, y + u[1] * s * hw + v[1] * d * depth) for s, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        out.append(dict(t='arch', prof=prof, u=u, v=v, m=(x, y), dp=depth, z0=z0, z1=z1, r=ring, c='#1b1714', fill=fill, y=yy, lit=lit))

    def rect(x, y, u, hw, z0, z1, depth, fill='#23211f', lit=0):
        panel(x, y, u, [(-hw, z0), (hw, z0), (hw, z1), (-hw, z1)], depth, fill, z0, z1, year(z0) + .05, lit)

    # campo a strisce nel senso della lunghezza, linee, porte, corridoio chiaro attorno
    prism([pt(ang(i), 1.0) for i in range(N)], 0, .25, TRACK, y0, flat=True)
    for k in range(10): box(-34 + 6.8 * k + 3.4, 0, 3.4, 52.5, .25, .4, GRASS if k % 2 else GRASS2, flat=True)

    def line(x0, y0_, x1, y1_, w=.5):
        dx, dy = x1 - x0, y1_ - y0_; ln = math.hypot(dx, dy); nx, ny = -dy / ln * w, dx / ln * w
        prism([(x0 - nx, y0_ - ny), (x1 - nx, y1_ - ny), (x1 + nx, y1_ + ny), (x0 + nx, y0_ + ny)], .4, .55, LINE, y0 + .6, flat=True)
    for x in (-33, 33): line(x, -51, x, 51)
    for y in (-51, 0, 51): line(-33, y, 33, y)
    for k in range(32):
        a, b = k / 32 * 6.2832, (k + 1) / 32 * 6.2832; line(9.15 * math.cos(a), 9.15 * math.sin(a), 9.15 * math.cos(b), 9.15 * math.sin(b))
    for s in (-1, 1):
        for hw, d in ((20.16, 16.5), (9.16, 5.5)):
            line(-hw, s * 51, -hw, s * (51 - d)); line(hw, s * 51, hw, s * (51 - d)); line(-hw, s * (51 - d), hw, s * (51 - d))
        for x in (-3.66, 3.66): box(x, s * 51.4, .25, .25, .4, 3.0, LINE, flat=True)
        box(0, s * 51.4, 3.9, .25, 2.75, 3.1, LINE, flat=True)

    def steps(i, o0, n, d, z0, r, under=0):                                       # gradoni: pedata chiara, alzata in ombra
        for s in range(n):
            o = o0 + s * d; z = z0 + s * r; zb = 0 if not under else z - under
            seg(i, o, o + d * .62, zb, z, CONC)
            seg(i, o + d * .62, o + d, zb, z + r * .5, RISER, flat=True)

    for i in range(N):
        steps(i, 4.0, 18, 1.25, 1.0, .58)                                         # gradinata bassa, tutto il giro (cima z ~11.4)
        for s in (6, 12): seg(i, 4.0 + s * 1.25, 4.0 + s * 1.25 + .5, 1.0 + s * .58, 1.3 + s * .58, TRIM, flat=True)   # corsie
        if east(i):
            seg(i, 26.5, 28.0, 0, 12.6, WALL2)                                    # muro est liscio
            continue
        seg(i, 26.5, 28.0, 0, 13.4, '#4a4742', flat=True)                         # fondo in ombra sotto l'anfiteatro
        if i % 7 == 3:                                                            # aperture in cima alla gradinata bassa
            a, b = pt(ang(i), 26.3), pt(ang(i + 1), 26.3); ln = math.dist(a, b)
            rect((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln), min(2.0, ln / 2), 10.6, 12.9, .3, lit=2.0)
        seg(i, 21.0, 22.0, 13.2, 14.6, TRIM)                                      # fronte del primo anfiteatro
        steps(i, 22.0, 8, 1.25, 14.4, .48, under=1.2)                             # primo anfiteatro (cima ~17.8)
        seg(i, 32.0, 33.0, 13.4, 21.2, WALL)                                      # parete con finestre fra i due anfiteatri
        a, b = pt(ang(i), 31.8), pt(ang(i + 1), 31.8); ln = math.dist(a, b)
        u = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln); mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if i % 8 in (1, 2, 3): rect(mx, my, u, ln * .42, 18.6, 20.3, .25, lit=2.2)
        elif i % 8 == 5: rect(mx, my, u, .8, 18.6, 20.3, .25, lit=2.2)
        steps(i, 32.0, 9, 1.0, 21.0, .48, under=1.4)                              # secondo anfiteatro (cima ~25)
        seg(i, 41.0, 42.0, 21.0, 25.6, WALL)
        seg(i, 41.2, 41.5, 26.4, 26.6, TRIM, flat=True)                           # ringhiera in cima
        x, y = pt(ang(i), 41.35); box(x, y, .15, .15, 25.6, 26.6, TRIM, flat=True)
        if i % 9 == 4:                                                            # scalette radiali
            for s in range(8): seg(i, 22 + s * 1.25, 23.25 + s * 1.25, 14.4 + s * .48, 14.75 + s * .48, WALL2, j=.2, flat=True)
            for s in range(9): seg(i, 32 + s, 33 + s, 21.0 + s * .48, 21.35 + s * .48, WALL2, j=.2, flat=True)

    for i in range(N):                                                            # testate degli anfiteatri verso est
        if not east(i) and (east((i + 1) % N) or east((i - 1) % N)):
            j = i if east((i + 1) % N) else i
            seg(j, 26.5, 33.0, 0, 18.0, WALL, j=.4); seg(j, 32.0, 42.0, 0, 25.6, WALL, j=.4)

    # --- muri esterni nord e sud (non fotografati): lisci
    west = lambda t: math.cos(t) < 0
    for i in range(N):
        if not east(i): seg(i, 42.0, 43.2, 0, 24.0, WALL2)

    # --- facciata ovest (foto 1951): griglia di campate rettangolari, 4 livelli, corpo centrale a lesene doppie
    pts = [pt(math.pi - .9 + 1.8 * k / 1800, 43.4) for k in range(1801)]          # da nord-ovest (k=0) a sud-ovest
    if pts[0][1] < pts[-1][1]: pts = pts[::-1]
    acc = [0]
    for a, b in zip(pts, pts[1:]): acc.append(acc[-1] + math.dist(a, b))
    mid = min(range(len(pts)), key=lambda k: abs(pts[k][1]) + (0 if pts[k][0] < 0 else 999))

    def at(s):
        d = acc[mid] + s
        k = max(0, min(len(pts) - 2, next((k for k in range(len(pts) - 1) if acc[k + 1] >= d), len(pts) - 2)))
        a, b = pts[k], pts[k + 1]; f = (d - acc[k]) / max(1e-6, acc[k + 1] - acc[k]); ln = math.dist(a, b)
        u = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln)                              # u verso sud
        p = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
        n = (u[1], -u[0])
        if n[0] > 0: n = (-n[0], -n[1])
        return p, u, n

    BW = 6.6
    edges = [(-12.5 + k) * BW for k in range(26)]                                 # 25 campate: 10 + 5 + 10
    def slab(s0, s1, o0, o1, z0, z1, c, **kw):
        (p, u, n), (q, u2, n2) = at(s0), at(s1)
        prism([(p[0] + n[0] * o0, p[1] + n[1] * o0), (q[0] + n2[0] * o0, q[1] + n2[1] * o0),
               (q[0] + n2[0] * o1, q[1] + n2[1] * o1), (p[0] + n[0] * o1, p[1] + n[1] * o1)], z0, z1, c, **kw)
    for k in range(25):
        s0, s1 = edges[k], edges[k + 1]; central = 10 <= k < 15; off = .6 if central else 0
        slab(s0, s1, -.8, off, 0, 24.0, WALL)
        p, u, n = at((s0 + s1) / 2); x, y = p[0] + n[0] * (off + .05), p[1] + n[1] * (off + .05)
        slab(s0 + .9, s1 - .9, off, off + .12, .2, 6.2, WALL2, flat=True)         # piano terra: fondi piu' scuri
        rect(x + n[0] * .15, y + n[1] * .15, u, 1.5, .1, 3.3, .2)                 # porte
        if k % 2: rect(x + n[0] * .15, y + n[1] * .15, u, .7, 4.3, 5.4, .2, lit=2.0)
        for z0, z1 in ((8.0, 10.7), (11.9, 15.6), (17.3, 22.3)):                  # tre ordini di aperture
            rect(x, y, u, BW / 2 - .75, z0, z1, .2, lit=1.6 if (k + int(z0)) % 3 else .7)
        slab(s0, s1, off + .25, off + .45, 12.9, 13.05, IRON, flat=True)          # ringhiera del secondo ordine
        for j in range(6): p2, _, n2 = at(s0 + 1 + j * (BW - 2) / 5); box(p2[0] + n2[0] * (off + .35), p2[1] + n2[1] * (off + .35), .08, .08, 11.9, 12.95, IRON, flat=True)
        for z in (6.6, 11.2, 16.2): slab(s0, s1, off, off + .7, z, z + .55, TRIM)
        slab(s0, s1, off - .8, off + 1.0, 23.4, 24.2, TRIM)                       # cornicione
        slab(s0, s1, off + .35, off + .65, 24.2, 25.2, WALL)                      # parapetto della terrazza
        if k in (4, 6, 18, 20, 22):                                               # scale viste nelle campate
            z0, z1 = (17.3, 22.3)
            a, _, na = at(s0 + 1); b, _, nb = at(s1 - 1)
            out.append(dict(t='beam', p0=(a[0] + na[0] * .35, a[1] + na[1] * .35, z1 - .3), p1=(b[0] + nb[0] * .35, b[1] + nb[1] * .35, z0 + .3), w=.3, h=1.0, c=TRIM, y=year(z0) + .1))
        if k % 2 == 0 and not central:                                            # pennoni con bandierine
            p2, u2, n2 = at(s0); x2, y2 = p2[0] + n2[0] * .4, p2[1] + n2[1] * .4
            box(x2, y2, .12, .12, 25.2, 29.0, IRON, flat=True); panel(x2 + u2[0] * 1.0, y2 + u2[1] * 1.0, u2, [(-1.0, 27.8), (1.0, 27.8), (1.0, 29.0), (-1.0, 29.0)], .08, TRIM, 27.8, 29.0, year(28))
    for k in range(26):                                                           # lesene (doppie nel corpo centrale)
        s = edges[k]; central = 10 <= k <= 15; off = .6 if central else 0
        for d in ((-.55, .55) if central else (0,)):
            slab(s + d - (.35 if central else .55), s + d + (.35 if central else .55), off, off + .75, 0, 23.4, TRIM)
    # padiglione in terrazza sul corpo centrale, con cupolino all'estremita' sud
    for k in range(10, 16):
        p, u, n = at(edges[k]); box(p[0] - n[0] * 1.0, p[1] - n[1] * 1.0, .7, .7, 24.2, 28.2, TRIM)
    for k in range(10, 15): slab(edges[k] - .4, edges[k + 1] + .4, -2.8, .9, 28.2, 28.8, TRIM)
    p, u, n = at(edges[14]); cx_, cy_ = p[0] - n[0] * 2.0, p[1] - n[1] * 2.0
    out.append(dict(t='cyl', cx=cx_, cy=cy_, r0=2.6, r1=2.6, z0=28.8, z1=30.2, c=TRIM, y=year(27), seg=8))
    for j in range(5):
        a, b = j / 5 * 1.45, (j + 1) / 5 * 1.45
        out.append(dict(t='cyl', cx=cx_, cy=cy_, r0=2.5 * math.cos(a), r1=2.5 * math.cos(b), z0=30.2 + 2.6 * math.sin(a), z1=30.2 + 2.6 * math.sin(b), c='#6d6c68', y=year(28), seg=16))
    out.append(dict(t='cyl', cx=cx_, cy=cy_, r0=.55, r1=.55, z0=32.7, z1=34.4, c=TRIM, y=year(28), seg=8))
    for k in range(10, 16):                                                       # sei grandi bandiere
        p, u, n = at(edges[k] - 1.5); x, y = p[0] - n[0] * .3, p[1] - n[1] * .3
        box(x, y, .13, .13, 28.8, 36.0, IRON, flat=True)
        panel(x + u[0] * 1.5, y + u[1] * 1.5, u, [(-1.5, 33.9), (1.5, 33.9), (1.5, 36.0), (-1.5, 36.0)], .1, '#d8d2c6', 33.9, 36.0, year(28))
    return out


VIEW = dict(fill=.485, z0=.56, z1=.76, night_sun=1.6, night_sky=1.6, scaffold=False,
            lamps=[(x, y, 34, 16000, (1, .84, .62)) for x in (-20, 20) for y in (-35, 35)] +
                  [(x, y, 4.0, 3500, (1, .68, .4)) for x, y in ((-97, -70), (-98, -35), (-99, 0), (-98, 35), (-97, 70), (0, 118), (0, -118), (90, 0))])
