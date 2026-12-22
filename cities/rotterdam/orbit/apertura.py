"""Rotterdam Long: regia dell'apertura (22/12, dopo il render ba02976) e whip vuoti. Parte dai file base_ba02976/ (render fatto) e scrive long/schedule_long*.json.
Cambia SOLO cam: (a) 9-T s (T=36): camera bassa e vicina sul borgo che si sposta lungo la Rotte, spline che a T=36 coincide con la vecchia camera; (b) i 4 whip di 1 s sopra terra vuota (68, 73, 93, 100 s) passano per il centro citta'.
Anni, schede, soste, zoom, lm_year invariati. Uso (radice repo): PYTHONPATH=. python3 cities/rotterdam/orbit/apertura.py"""
import json, math, os, numpy as np
from scipy.interpolate import CubicSpline
B = 'cities/rotterdam/orbit/base_ba02976/'; O = 'cities/rotterdam/orbit/long/'
T = 36.0      # fine dell'intervallo rifatto (t > T identico al vecchio)
# keyframe: t, bersaglio x, y, distanza m, elevazione gradi, azimut gradi (posizione = bersaglio + d*(cos el cos az, cos el sin az, sin el)); bersaglio z=0
# (x, y) = punto approssimato: viene portato sul baricentro dei vivi entro RS m (snap), cosi' il nucleo sta al centro del quadro
KF = [(12.0, 610, -200, 330, 33, 222),   # diga sulla Rotte, blocco denso a est (scheda 10,3 s)
      (16.0, 380, 30, 270, 29, 200),     # canale verso Delft: la crescita a nord-ovest (scheda 14,7 s)
      (20.0, 480, -80, 250, 29, 185),    # mercati lungo la Rotte, di nuovo il centro (scheda 19,7 s)
      (24.5, 200, 10, 290, 30, 168),     # il borgo cresce a ovest
      (28.0, 100, 25, 380, 32, 158),
      (31.0, 250, 5, 450, 32, 150),      # ritorno verso la Laurenskerk
      (33.5, 370, -30, 290, 27, 140)]
RS = 140.0
def params(P, L):
    P, L = np.array(P, float), np.array(L, float); v = P - L; d = np.linalg.norm(v)
    return [L[0], L[1], d, math.degrees(math.asin(v[2] / d)), math.degrees(math.atan2(v[1], v[0])), L[2]]
def pose(x, y, d, el, az, lz=0.0):
    e, a = math.radians(el), math.radians(az)
    return [x + d * math.cos(e) * math.cos(a), y + d * math.cos(e) * math.sin(a), lz + d * math.sin(e)], [x, y, lz]
def smooth(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
_H = {}
def snap(x, y, yr):
    if not _H:
        h = json.load(open('data_rotterdam/hist.json')) + json.load(open('data_rotterdam/buildings.json'))
        _H['C'] = np.array([np.mean(b['r'], axis=0) for b in h]); _H['Y'] = np.array([b['y'] for b in h]); _H['D'] = np.array([b.get('d', 9999) for b in h])
    C, Y0, D = _H['C'], _H['Y'], _H['D']; live = (Y0 <= yr) & (D > yr); Cl = C[live]
    best = (-1, x, y)   # picco di densita' (vivi entro RS m) nell'intorno del punto approssimato, poi baricentro locale
    for gx in range(-60, 61, 20):
        for gy in range(-60, 61, 20):
            n = int((np.hypot(Cl[:, 0] - (x + gx), Cl[:, 1] - (y + gy)) < RS).sum())
            if n > best[0] + 0.5: best = (n, x + gx, y + gy)
    x, y = best[1], best[2]
    for _ in range(1):
        m = np.hypot(Cl[:, 0] - x, Cl[:, 1] - y) < RS
        if m.sum() < 5: break
        x, y = float(Cl[m, 0].mean()), float(Cl[m, 1].mean())
    return x, y
def build(cam, sc):
    ts = [c[0] for c in cam]; by = {round(c[0], 2): c for c in cam}
    k0 = [by[8.5], by[9.0]]   # i primi due punti = vecchia camera (rewind, continuita' di velocita')
    ya = years_of(sc); kf = []
    for t, x, y, d, el, az in KF: x, y = snap(x, y, ya(t)); kf.append((t, x, y, d, el, az, 0.0))
    k1 = [by[36.0], by[37.0]]   # la spline arriva a T esattamente sulla posa vecchia (36 s = inizio zoom Laurenskerk) e prosegue come la vecchia (37 s): niente salto
    rows = [(c[0], *params(c[1], c[2])) for c in k0] + kf + [(c[0], *params(c[1], c[2])) for c in k1]
    az = np.unwrap(np.radians([r[5] for r in rows]))
    ts_k = [r[0] for r in rows]
    S = [CubicSpline(ts_k, [r[i] for r in rows], bc_type='natural') for i in (1, 2, 3, 4)] + [CubicSpline(ts_k, np.degrees(az), bc_type='natural'), CubicSpline(ts_k, [r[6] for r in rows], bc_type='natural')]
    out = []
    for c in cam:
        t = c[0]
        if t <= 9.0 or t > T: out.append(c); continue
        x, y, d, el, a, lz = [float(s(t)) for s in S]
        pn, ln = pose(x, y, d, el, a, lz)
        out.append([t, [round(v, 1) for v in pn], [round(v, 1) for v in ln], c[3]])
    return out
def years_of(sc):
    Y = sc['years']; return lambda t: float(np.interp(t, [a for a, _ in Y], [b for _, b in Y]))
def live_center(yr):
    h = json.load(open('data_rotterdam/hist.json')) + json.load(open('data_rotterdam/buildings.json'))
    C = np.array([np.mean(b['r'], axis=0) for b in h]); Y0 = np.array([b['y'] for b in h]); D = np.array([b.get('d', 9999) for b in h])
    m = (Y0 <= yr) & (D > yr) & (abs(C[:, 0] - 100) < 1500) & (abs(C[:, 1] + 100) < 1500)
    return np.median(C[m], axis=0)
WH = 3500.0
WHIPS = [(68.0, 69.0), (73.0, 74.0), (93.0, 94.0), (100.0, 101.0)]
def bend(cam, sc):
    ya = years_of(sc); by = {round(c[0], 2): i for i, c in enumerate(cam)}
    for ta, tb in WHIPS:
        ia, ib = by[ta], by[tb]; A, Bc = cam[ia], cam[ib]
        # il whip si alza (quota + WH * sin(pi u)): a meta' strada la camera e' a ~3,4 km e in quadro stanno sia la citta' sia la meta' (prima: 1 s di sola terra vuota, 0 edifici)
        for i in range(ia + 1, ib):
            pa, pb = np.array(A[1]), np.array(Bc[1]); u = float(np.dot(np.array(cam[i][1]) - pa, pb - pa) / np.dot(pb - pa, pb - pa))   # stesso profilo temporale di prima
            cam[i][1][2] = round(cam[i][1][2] + WH * math.sin(math.pi * u), 1)
    return cam
if __name__ == '__main__':
    for fn in ('schedule_long.json', 'schedule_long_night.json'):
        sc = json.load(open(B + fn)); cam = json.loads(json.dumps(sc['cam']))
        cam = bend(build(cam, sc), sc); sc['cam'] = cam
        json.dump(sc, open(O + fn, 'w'))
        print(fn, 'scritto')
