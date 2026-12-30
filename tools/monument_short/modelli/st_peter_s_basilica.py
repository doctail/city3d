# San Pietro: corpo a croce (1506-1580), cupola di Michelangelo (1580-1590), facciata di Maderno (1608-1612).
# Metri, facciata verso +x (est, piazza).
import math

STONE, TRIM, LEAD, RIB, ROOF, GOLD, DARK = '#cdbfa3', '#e2d8c2', '#8b949b', '#d8d2c2', '#97928a', '#b8953f', '#26211b'


def parts(y0, y1):
    out = []

    def prism(r, z0, z1, c, y): out.append(dict(t='prism', r=r, z0=z0, z1=z1, c=c, y=y))
    def box(x, y_, hx, hy, z0, z1, c, y): prism([(x - hx, y_ - hy), (x + hx, y_ - hy), (x + hx, y_ + hy), (x - hx, y_ + hy)], z0, z1, c, y)
    def cyl(x, y_, r0, r1, z0, z1, c, y, seg=40): out.append(dict(t='cyl', cx=x, cy=y_, r0=r0, r1=r1, z0=z0, z1=z1, c=c, y=y, seg=seg))

    def window(x, y_, u, hw, z0, z1, y):                                # finestra o portale ad arco, u = direzione del muro
        v = (-u[1], u[0]); zs = z1 - hw
        prof = [(-hw, z0), (hw, z0)] + [(hw * math.cos(k / 8 * math.pi), zs + hw * math.sin(k / 8 * math.pi)) for k in range(9)]
        ring = [(x + u[0] * s * hw + v[0] * d * .4, y_ + u[1] * s * hw + v[1] * d * .4) for s, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        out.append(dict(t='arch', prof=prof, u=u, v=v, m=(x, y_), dp=.4, z0=z0, z1=z1, r=ring, c=DARK, y=y))

    def yr(z): return 1506 + 74 * min(1, z / 55)

    def body(x, y_, hx, hy):                                            # braccio della croce: muro, cornici, attico, tetto
        for za, zb, c, o in ((0, 3, TRIM, .8), (3, 30, STONE, 0), (30, 33, TRIM, 1.2), (33, 45, STONE, 0), (45, 47, TRIM, .9)):
            box(x, y_, hx + o, hy + o, za, zb, c, yr(za))
        ring = [(x - hx, y_ - hy), (x + hx, y_ - hy), (x + hx, y_ + hy), (x - hx, y_ + hy)]
        out.append(dict(t='hip', r=ring, z0=47, rh=7, c=ROOF, y=yr(50)))
        for face, half, depth, u in (((0, -1), hx, hy, (1, 0)), ((0, 1), hx, hy, (-1, 0)), ((-1, 0), hy, hx, (0, -1))):
            n = max(1, int(half * 2 / 12))
            for i in range(n + 1):
                s = -half + 2 * half * i / n
                box(x + u[0] * s + face[0] * depth, y_ + u[1] * s + face[1] * depth, .9, .9, 3, 30, TRIM, yr(3))   # lesene
                if i < n:
                    m = s + half / n; wx, wy = x + u[0] * m + face[0] * (depth + .1), y_ + u[1] * m + face[1] * (depth + .1)
                    window(wx, wy, u, 2.2, 8, 18, yr(8)); window(wx, wy, u, 1.8, 21, 27, yr(21)); window(wx, wy, u, 1.5, 36, 42, yr(36))

    body(40, 0, 50, 30)                                                 # navata
    body(-28, 0, 24, 30)                                                # coro
    for s in (-1, 1): body(-6, s * 46, 27, 17)                          # transetti
    for x, y_ in ((-52, 0), (-6, 63), (-6, -63)):                       # absidi
        cyl(x, y_, 22, 22, 0, 33, STONE, yr(3)); cyl(x, y_, 23, 23, 33, 35, TRIM, yr(33))
        cyl(x, y_, 21, 6, 35, 46, ROOF, yr(36))

    def cupoletta(x, y_):                                               # le due cupole minori
        cyl(x, y_, 9, 9, 47, 62, STONE, 1582, 8); cyl(x, y_, 9.8, 9.8, 62, 64, TRIM, 1583, 8)
        for k in range(6):
            a, b = k / 6 * 1.45, (k + 1) / 6 * 1.45
            cyl(x, y_, 8.6 * math.cos(a), 8.6 * math.cos(b), 64 + 12 * math.sin(a), 64 + 12 * math.sin(b), LEAD, 1584 + k * .3, 16)
        cyl(x, y_, 1.6, 1.6, 75.5, 80, TRIM, 1586, 8); cyl(x, y_, 1.8, .1, 80, 83, GOLD, 1587, 8)
    for s in (-1, 1): cupoletta(20, s * 24)

    # tamburo con 16 coppie di colonne
    box(-6, 0, 27, 27, 47, 57, STONE, 1580)
    cyl(-6, 0, 27, 27, 57, 60, TRIM, 1581)
    cyl(-6, 0, 22, 22, 60, 76, STONE, 1582)
    for i in range(16):
        a = (i + .5) / 16 * 6.2832
        for d in (-.055, .055):
            cyl(-6 + 25 * math.cos(a + d), 25 * math.sin(a + d), .9, .9, 60, 74, TRIM, 1583, 10)
        w = i / 16 * 6.2832
        window(-6 + 22.2 * math.cos(w), 22.2 * math.sin(w), (-math.sin(w), math.cos(w)), 2.0, 63, 73, 1583)
    cyl(-6, 0, 26.4, 26.4, 74, 77, TRIM, 1584); cyl(-6, 0, 23, 23, 77, 83, STONE, 1585); cyl(-6, 0, 24, 24, 83, 84.5, TRIM, 1585)
    n, top = 14, 1.30                                                   # calotta a sesto rialzato
    prof = [(23 * math.cos(k / n * top), 84.5 + 32 * math.sin(k / n * top)) for k in range(n + 1)]
    for k in range(n):
        (r0, z0), (r1, z1) = prof[k], prof[k + 1]
        cyl(-6, 0, r0, r1, z0, z1, LEAD, 1586 + 3 * k / n)
        rm, zm = (r0 + r1) / 2, (z0 + z1) / 2
        for i in range(16):                                             # costoloni
            a = i / 16 * 6.2832
            cyl(-6 + rm * math.cos(a), rm * math.sin(a), .75, .75, z0, z1, RIB, 1586.1 + 3 * k / n, 6)
    zt = prof[-1][1]                                                    # lanterna, sfera e croce (cima a ~137 m)
    cyl(-6, 0, 7.8, 7.8, zt, zt + 2, TRIM, 1589, 16)
    for i in range(12):
        a = i / 12 * 6.2832; cyl(-6 + 5.2 * math.cos(a), 5.2 * math.sin(a), .55, .55, zt + 2, zt + 11, TRIM, 1589.2, 8)
    cyl(-6, 0, 3.6, 3.6, zt + 2, zt + 11, STONE, 1589.2, 16); cyl(-6, 0, 6, 6, zt + 11, zt + 12.5, TRIM, 1589.4, 16)
    cyl(-6, 0, 4.6, 1.2, zt + 12.5, zt + 19, LEAD, 1589.6, 16); cyl(-6, 0, 1.4, 1.4, zt + 19, zt + 21.5, GOLD, 1589.8, 12)
    box(-6, 0, .3, .3, zt + 21.5, zt + 25, GOLD, 1590); box(-6, 0, .3, 1.3, zt + 23, zt + 23.6, GOLD, 1590)

    # facciata di Maderno: 115 m, ordine gigante, frontone centrale, attico e statue
    X = 94
    box(X, 0, 5, 57, 0, 3, TRIM, 1608); box(X, 0, 3.5, 56, 3, 33, STONE, 1608.5)
    for y_ in (-51, -40, -30, -21, -13.5, -7, 7, 13.5, 21, 30, 40, 51):
        big = abs(y_) <= 22
        x = X + (5.4 if big else 4.2)
        box(x, y_, 1.9, 1.9, 3, 5, TRIM, 1609); cyl(x, y_, 1.45, 1.3, 5, 28, TRIM, 1609.3, 12); box(x, y_, 1.9, 1.9, 28, 30, TRIM, 1609.8)
    for y_, hw in ((-45.5, 3.4), (-35, 2.6), (-25.5, 2.4), (0, 4.0), (25.5, 2.4), (35, 2.6), (45.5, 3.4), (-10, 2.0), (10, 2.0)):
        window(X + 3.6, y_, (0, 1), hw, 3, 16, 1609); window(X + 3.6, y_, (0, 1), hw * .7, 20, 27, 1609.5)
    box(X + .5, 0, 5.5, 57.5, 30, 34, TRIM, 1610)
    for i in range(30):                                                 # frontone a gradini fini (21 m di semilarghezza)
        za = 34 + i * .3; box(X + 6.4, 0, 1.2, 21 * (1 - i / 30), za, za + .3, TRIM, 1610.5)
    box(X, 0, 3.5, 56, 34, 45, STONE, 1611); box(X, 0, 4.2, 57, 45, 46.5, TRIM, 1611.3)
    for y_ in (-50, -41, -32, -23, -14, 14, 23, 32, 41, 50): window(X + 3.6, y_, (0, 1), 1.7, 36, 42, 1611)
    for i, y_ in enumerate((-30, -24, -18, -12, -6, 0, 6, 12, 18, 24, 30)):   # statue
        h = 6.2 if y_ == 0 else 5.4
        cyl(X + 1, y_, .9, .5, 46.5, 46.5 + h * .75, TRIM, 1612, 8); cyl(X + 1, y_, .55, .55, 46.5 + h * .75, 46.5 + h, TRIM, 1612, 8)
    for s in (-1, 1):                                                   # orologi alle estremita'
        box(X, s * 49, 3, 6, 46.5, 53, STONE, 1612); box(X, s * 49, 3.4, 6.6, 53, 54.2, TRIM, 1612); cyl(X, s * 49, 3, .4, 54.2, 57, TRIM, 1612, 8)
    return out
