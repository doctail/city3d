# Capitole di Tolosa, facciata ovest di Cammas (1750-1760). Solo cio' che si vede nella foto (RIFERIMENTI_TOLOSA.md);
# il retro e il cortile restano lisci. Metri, x = est, y = nord; la facciata guarda a ovest (x = 0).
import math

BRICK, BRICK2, STONE, STONE2, MARBLE = '#b5654a', '#a95a42', '#ddcfb6', '#cfc0a6', '#b7867d'
ROOF, GLASS, IRON, BLUE, WHITE, RED, DOOR = '#a2563d', '#2b2a2c', '#3b3a38', '#2f4a8a', '#eeeade', '#b3302c', '#1b1714'


def parts(y0, y1):
    out = []
    year = lambda z: y0 + (y1 - y0) * min(1, max(0, z) / 24)

    def prism(r, z0, z1, c, **kw): out.append(dict(t='prism', r=r, z0=z0, z1=z1, c=c, y=year(z0), **kw))
    def box(x0, x1, ya, yb, z0, z1, c, **kw): prism([(x0, ya), (x1, ya), (x1, yb), (x0, yb)], z0, z1, c, **kw)
    def cyl(x, y, r0, r1, z0, z1, c, seg=12): out.append(dict(t='cyl', cx=x, cy=y, r0=r0, r1=r1, z0=z0, z1=z1, c=c, y=year(z0), seg=seg))

    u = (0.0, 1.0)

    def panel(x, y, prof, depth, fill, lit=0, dz=0):   # sagoma verticale sul piano della facciata (a = lungo y)
        v = (-1.0, 0.0); hw = max(abs(a) for a, _ in prof); z0 = min(z for _, z in prof); z1 = max(z for _, z in prof)
        ring = [(x - depth, y - hw), (x + depth, y - hw), (x + depth, y + hw), (x - depth, y + hw)]
        out.append(dict(t='arch', prof=prof, u=u, v=v, m=(x, y), dp=depth, z0=z0, z1=z1, r=ring, c=DOOR, fill=fill, lit=lit, y=year(z0) + dz))

    R = lambda hw, z0, z1: [(-hw, z0), (hw, z0), (hw, z1), (-hw, z1)]
    def A(hw, z0, z1, rise):   # arco ribassato
        return [(-hw, z0), (hw, z0)] + [(hw * math.cos(k / 8 * math.pi), z1 - rise + rise * math.sin(k / 8 * math.pi)) for k in range(9)]

    n_win = [0]

    def window(x, y, hw, z0, z1, rise=.35, lit=True):
        n_win[0] += 1
        panel(x, y, A(hw + .32, z0 - .25, z1 + .32, rise + .15), .16, STONE)
        panel(x - .06, y, A(hw, z0, z1, rise), .18, GLASS, 0 if (not lit or n_win[0] % 6 == 2) else 2.0 + (n_win[0] % 3) * .5, .1)

    # 21 campate: padiglione (3), ala (6), avancorpo centrale (3), ala (6), padiglione (3)
    BAY = 5.0
    groups = [('pav', 3), ('ala', 6), ('cen', 3), ('ala', 6), ('pav', 3)]
    L = BAY * sum(n for _, n in groups) + 2.0
    y = -L / 2 + 1.0
    for kind, n in groups:
        ya, yb = y, y + n * BAY; y = yb
        x = {'pav': -1.0, 'ala': 0.0, 'cen': -1.4}[kind]          # aggetto degli avancorpi
        # basamento: filari alterni di mattone e pietra
        for k in range(12):
            box(x - (.25 if k % 2 else .15), 8, ya, yb, k * .55, (k + 1) * .55, STONE2 if k % 2 else BRICK2, flat=True)
        box(x - .7, 8, ya, yb, 6.6, 7.05, STONE)                    # fascia del piano nobile (balcone)
        box(x, 8, ya, yb, 7.05, 15.6, BRICK)
        box(x - .35, 8, ya, yb, 15.6, 16.0, STONE); box(x - .25, 8, ya, yb, 16.0, 16.7, BRICK); box(x - .8, 8, ya, yb, 16.7, 17.2, STONE)
        box(x + .2, 8, ya, yb, 17.2, 17.5, STONE2)
        box(x - .4, x + .1, ya, yb, 18.6, 18.9, STONE)             # corrimano della balaustra
        for j in range(int(n * BAY / .75)):
            yy = ya + .4 + .75 * j
            box(x - .3, x, yy - .13, yy + .13, 17.5, 18.6, STONE, flat=True)
        for i in range(n):
            yc = ya + (i + .5) * BAY
            mid = kind == 'cen' and i == 1
            if mid:                                                  # portale
                panel(x - .3, yc, A(2.1, 0, 5.6, 1.6), .2, STONE); panel(x - .4, yc, A(1.6, 0, 5.1, 1.4), .2, DOOR)
            elif kind == 'ala' and i in (2, 3) and ya > 0:           # due fornici aperti nell'ala destra (foto)
                panel(x - .3, yc, A(1.5, 0, 4.6, 1.4), .2, DOOR)
            else:
                window(x - .3, yc, .95, 1.5, 4.5, .55)
            # piano nobile: porta-finestra con balcone in ferro e bandiere; secondo piano: finestra piccola
            window(x - .05, yc, 1.05, 7.3, 11.5 if not mid else 12.0, .5 if not mid else 1.05)
            box(x - .75, x - .62, yc - 1.6, yc + 1.6, 8.1, 8.25, IRON, flat=True)
            for j in range(7): box(x - .74, x - .64, yc - 1.55 + .5 * j, yc - 1.47 + .5 * j, 7.05, 8.1, IRON, flat=True)
            if not mid:
                window(x - .05, yc, .9, 12.7, 14.9, .35)
                for s_, col in ((-.55, BLUE), (-.2, WHITE), (.15, RED)):
                    box(x - .95, x - .85, yc + s_, yc + s_ + .35, 7.5, 8.6, col, flat=True)
            else:                                                     # orologio
                panel(x - .2, yc, [(0.95 * math.cos(k / 16 * 6.2832), 13.8 + .95 * math.sin(k / 16 * 6.2832)) for k in range(16)], .2, IRON)
                panel(x - .3, yc, [(0.75 * math.cos(k / 16 * 6.2832), 13.8 + .75 * math.sin(k / 16 * 6.2832)) for k in range(16)], .2, WHITE)
        if kind == 'cen':                                             # otto colonne di marmo rosa, a coppie
            for off in (0.45, 1.75, BAY - 1.3, BAY + .55, 2 * BAY - .55, 2 * BAY + 1.3, 3 * BAY - 1.75, 3 * BAY - .45):
                yc = ya + off
                box(x - 1.15, x - .05, yc - .55, yc + .55, 7.05, 8.0, STONE)
                cyl(x - .6, yc, .42, .36, 8.0, 14.9, MARBLE)
                box(x - 1.15, x - .05, yc - .55, yc + .55, 14.9, 15.6, STONE)
        else:                                                         # lesene di pietra sui due piani
            for i in range(n + 1):
                yy = [ya + i * BAY]
                if kind == 'pav' and i in (0, n): yy = [ya + i * BAY + (.45 if i == 0 else -.45), ya + i * BAY + (1.5 if i == 0 else -1.5)]
                for yc in yy:
                    box(x - .35, x, yc - .42, yc + .42, 7.05, 7.9, STONE)
                    box(x - .25, x, yc - .32, yc + .32, 7.9, 15.0, STONE, flat=True)
                    box(x - .4, x, yc - .45, yc + .45, 15.0, 15.6, STONE)
        if kind in ('cen', 'pav'):                                    # frontone triangolare con rilievo
            yc, hw, h = (ya + yb) / 2, (yb - ya) / 2 + .1, 4.6 if kind == 'cen' else 3.4
            panel(x - .45, yc, [(-hw, 17.2), (hw, 17.2), (0, 17.2 + h)], .35, STONE)
            panel(x - .85, yc, [(-hw * .72, 17.65), (hw * .72, 17.65), (0, 17.65 + h * .66)], .15, STONE2)
            for yy, z in ((yc, 17.2 + h), (ya + .8, 17.5), (yb - .8, 17.5)):   # gruppi scolpiti in cima e agli angoli
                base = z if yy == yc else 18.9
                box(x - .9, x + .1, yy - .55, yy + .55, base, base + .7, STONE2)
                cyl(x - .4, yy, .5, .18, base + .7, base + 2.3, STONE2, 8)
        else:                                                         # vasi e statue sulla balaustra
            for i in range(0, n + 1, 3):
                yc = ya + i * BAY
                box(x - .5, x + .2, yc - .4, yc + .4, 17.5, 19.2, STONE, flat=True)
                cyl(x - .15, yc, .3, .1, 19.2, 20.4, STONE2, 8)
        box(x + .6, 12, ya, yb, 17.2, 18.4, ROOF, flat=True)         # tetto basso in coppi dietro la balaustra
    # retro e cortile: volumi lisci (non si vedono nella foto)
    for x0, x1, ya, yb in ((12, 46, -L / 2, -L / 2 + 14), (12, 46, L / 2 - 14, L / 2), (34, 46, -L / 2 + 14, L / 2 - 14)):
        box(x0, x1, ya, yb, 0, 15.6, BRICK); box(x0, x1, ya, yb, 15.6, 17.0, ROOF, flat=True)
    return out


# facciata da un lato solo: la camera resta davanti, il retro (non fotografato) non si inquadra
VIEW = dict(sweep=80, z0=.34, z1=.46)
