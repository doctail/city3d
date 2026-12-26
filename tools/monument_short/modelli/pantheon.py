# Pantheon: pronao di 16 colonne con frontone (lato +y, nord), blocco intermedio, rotonda, cupola a gradoni con oculo. Metri.
import math

BRICK, TRIM, GRANITE, DOME, ROOF, DARK = '#b7a288', '#ded3bd', '#9d8f86', '#9a9890', '#77756e', '#221d18'


def parts(y0, y1):
    out, H = [], 43.0
    year = lambda z: y0 + (y1 - y0) * min(1, z / 40)

    def prism(r, z0, z1, c): out.append(dict(t='prism', r=r, z0=z0, z1=z1, c=c, y=year(z0)))
    def box(x, y, hx, hy, z0, z1, c): prism([(x - hx, y - hy), (x + hx, y - hy), (x + hx, y + hy), (x - hx, y + hy)], z0, z1, c)
    def disc(x, y, r, z0, z1, c, n=48): prism([(x + r * math.cos(i / n * 6.2832), y + r * math.sin(i / n * 6.2832)) for i in range(n)], z0, z1, c)

    disc(0, 0, 28.2, 0, 1.2, TRIM)
    disc(0, 0, 27.5, 1.2, 12, BRICK); disc(0, 0, 28.1, 12, 13, TRIM)
    disc(0, 0, 27.5, 13, 21, BRICK); disc(0, 0, 28.1, 21, 22, TRIM)
    disc(0, 0, 27.5, 22, 30, BRICK); disc(0, 0, 28.4, 30, 31.2, TRIM)
    for k, r in enumerate((26, 24.4, 22.8, 21.2, 19.6)):              # anelli a gradoni
        disc(0, 0, r, 31.2 + k * .9, 32.1 + k * .9, DOME)
    out.append(dict(t='dome', cx=0, cy=0, rad=18.6, z0=35.7, hz=7.6, c=DOME, y=year(36)))
    disc(0, 0, 4.6, 43.0, 43.6, TRIM, 24); disc(0, 0, 3.8, 43.6, 43.8, DARK, 24)   # oculo

    box(0, 30, 17, 5, 0, 31.2, BRICK); box(0, 30, 17.6, 5.6, 31.2, 32.2, TRIM)     # blocco intermedio
    box(0, 42.5, 17.5, 9, 0, 1.2, TRIM)                                            # podio del pronao
    xs = [-15 + 30 * i / 7 for i in range(8)]
    cols = [(x, 50) for x in xs] + [(xs[i], y) for i in (0, 2, 5, 7) for y in (45, 40)]
    for x, y in cols:
        box(x, y, 1.15, 1.15, 1.2, 1.9, TRIM)
        disc(x, y, .78, 1.9, 13.6, GRANITE, 12)
        box(x, y, 1.15, 1.15, 13.6, 14.8, TRIM)
    box(0, 43.2, 16.8, 8.2, 14.8, 16.4, TRIM); box(0, 43.2, 16.4, 7.8, 16.4, 18, BRICK); box(0, 43.2, 17.4, 8.8, 18, 18.8, TRIM)
    for s in (-1, 1):                                                              # tetto a due falde + frontone
        ring = [(0, 34.4), (s * 17.4, 34.4), (s * 17.4, 52), (0, 52)]
        out.append(dict(t='wedge', r=ring, ax=(-s, 0), z0=18.8, za=19.0, zb=25.6, c=ROOF, y=year(19)))
        face = [(0, 51.2), (s * 16, 51.2), (s * 16, 52.2), (0, 52.2)]
        out.append(dict(t='wedge', r=face, ax=(-s, 0), z0=18.8, za=19.1, zb=25.2, c=TRIM, y=year(25)))
    box(0, 35.2, 3.2, .3, 1.2, 12, DARK)                                           # portone
    return out
