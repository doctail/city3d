"""QA di regia sullo schedule orbit di Siviglia. Uso: PYTHONPATH=. python3 cities/sevilla/orbit/qa/schedule_check.py
(a) tratti > 10 s senza scheda/sosta/zoom; (b) finestre di 8 s con camera ferma (azimut e centro) mentre corrono > 10 anni;
(c) distanza fra soggetto della scheda e centro inquadrato; (d) velocita' del centro fuori dagli zoom; (e) distanza camera."""
import json, math, runpy, sys
import numpy as np
from kit import regia_kit as RK
s = json.load(open('cities/sevilla/orbit/long/schedule_long.json')); T = s['end_plan']['recap'][0]; Y = np.array(s['years'])
yr = lambda t: float(np.interp(t, Y[:, 0], Y[:, 1]))
C = s['cam']; ct = np.array([c[0] for c in C]); pos = np.array([c[1] for c in C]); tg = np.array([c[2] for c in C])
g = np.arange(0, T, 0.25); G = np.stack([np.interp(g, ct, tg[:, i]) for i in range(3)], 1); P = np.stack([np.interp(g, ct, pos[:, i]) for i in range(3)], 1)
ev = sorted([(c['t_in'], c['t_out']) for c in s['cards']] + [(a, b) for a, b, *_ in s['soste']] + [(a, b) for a, b, *_ in s['zoom_t']])
cur = 0.0; bad = []
for a, b in ev:
    if a - cur > 10 and cur < T: bad.append((round(cur, 1), round(a, 1), round(yr(cur)), round(yr(a))))
    cur = max(cur, b)
if T - cur > 10: bad.append((round(cur, 1), T))
print('(a) tratti > 10 s senza scheda/sosta:', len(bad), bad)
az = np.unwrap(np.arctan2(P[:, 0] - G[:, 0], P[:, 1] - G[:, 1]))
nb = [round(float(g[i])) for i in range(0, len(g) - 32, 4) if np.degrees(np.ptp(az[i:i + 32])) < 3 and np.ptp(G[i:i + 32, :2], axis=0).max() < 25 and abs(yr(g[i] + 8) - yr(g[i])) > 10]
print('(b) camera ferma > 8 s con > 10 anni:', len(nb), nb[:10])
ov = [(a, b) for a, b, *_ in s['zoom_t']]
spd = np.linalg.norm(np.diff(G[:, :2], axis=0), axis=1) / 0.25; free = np.array([not any(a - 1 <= t <= b + 1 for a, b in ov) for t in g[:-1]])
print('(d) velocita\' del centro fuori dagli zoom: mediana %.0f, p99 %.0f, max %.0f m/s (a t=%.0f)' % (np.median(spd[free]), np.percentile(spd[free], 99), spd[free].max(), g[:-1][free][spd[free].argmax()]))
d = np.linalg.norm(P - G, axis=1); print('(e) distanza camera mediana %.0f m, minima %.0f m' % (np.median(d), d.min()))
r = np.abs(np.diff([yr(x) for x in np.arange(0, T, .5)])) / .5
print('anno fermo %.0f%% del tempo; schede %d, soste %d, zoom %d' % (100 * (r < .05).mean(), len(s['cards']), len(s['soste']), len(s['zoom_t'])))
back = [(round(float(Y[i, 0]), 1), round(float(Y[i, 1] - Y[i + 1, 1]), 2)) for i in range(len(Y) - 1) if Y[i, 0] > 16 and Y[i, 0] < T and Y[i + 1, 1] < Y[i, 1] - 0.05]
print('(f) anno che torna indietro:', back)
print('schede:'); [print(f"  {c['t_in']:6.1f}-{c['t_out']:6.1f} {c['y']:7.1f} {c['title']}") for c in s['cards']] if '-v' in sys.argv else None
