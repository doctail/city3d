"""QA di regia sullo schedule orbit di Valencia (misurato in locale, senza render).
Uso: PYTHONPATH=. python3 cities/valencia/orbit/qa_regia.py <data_dir> [schedule.json]   (data_dir con hist.json e landmarks.json ricostruiti)
(a) vuoti > 10 s senza scheda/sosta/zoom; (b) camera ferma > 8 s con anno che avanza > 10; (c) soggetto di ogni scheda/sosta in quadro;
(d) primi 20 s: quota di terreno inquadrato su mare e su edifici; (e) anni mai all'indietro; (f) monumenti dello zoom al centro."""
import json, sys, math
import numpy as np
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely.strtree import STRtree
from kit import regia_kit as RK

D_ = sys.argv[1]; sp = sys.argv[2] if len(sys.argv) > 2 else 'cities/valencia/orbit/long/schedule_long.json'
s = json.load(open(sp)); st = json.load(open('cities/valencia/story.json')); D = RK.Data(st, D_); pr = RK.Proj.of(st)
Y = np.array(s['years']); T = s.get('night_t') or s['end_plan']['recap'][0]; yr = lambda t: float(np.interp(t, Y[:, 0], Y[:, 1]))
ct = np.array([c[0] for c in s['cam']]); P = np.array([c[1] for c in s['cam']]); G = np.array([c[2] for c in s['cam']])
at = lambda t: (np.array([np.interp(t, ct, P[:, i]) for i in range(3)]), np.array([np.interp(t, ct, G[:, i]) for i in range(3)]))
HX, HY = 18 / 35, 18 / 35 * 9 / 16   # mezzo campo (35 mm, sensore 36 mm, 16:9)


def basis(t):
    p, g = at(t); f = g - p; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); return p, f, r, np.cross(r, f)


def ndc(t, x, y, z=0.0):
    p, f, r, u = basis(t); v = np.array([x, y, z]) - p; d = v @ f
    return (v @ r / d / HX, v @ u / d / HY) if d > 0 else (9, 9)


ev = [(c['t_in'], c['t_out'], c['title']) for c in s['cards']] + [(a, b, cap) for a, b, _y, _z, cap in s['soste']]
ok = True
# (a)
cur = 0.0; gaps = []
for a, b, *_ in sorted(ev + [(3.0, 12.9, 'rewind+titolo')] + [(a, b, n) for a, b, n in s['zoom_t']]):
    if a - cur > 10 and cur < T: gaps.append(f'{cur:.1f}-{a:.1f}')
    cur = max(cur, b)
if T - cur > 10: gaps.append(f'{cur:.1f}-{T}')
srt = sorted(ev); mg = max(b[0] - a[1] for a, b in zip(srt, srt[1:]))
print(f'(a) vuoti > 10 s: {gaps or "nessuno"} (massimo fra schede/soste {mg:.1f} s)'); ok &= not gaps
# (b)
az = np.unwrap(np.arctan2(P[:, 0] - G[:, 0], P[:, 1] - G[:, 1])); bad = []
for t in np.arange(0, T - 8, 0.5):
    m = (ct >= t) & (ct <= t + 8)
    if np.degrees(np.ptp(az[m])) < 3 and np.ptp(G[m, :2], axis=0).max() < 25 and abs(yr(t + 8) - yr(t)) > 10: bad.append(t)
print(f'(b) camera ferma > 8 s con anno che avanza > 10: {len(bad) or "nessuna"}'); ok &= not bad
# (c) soggetto di ogni voce: target della story (dopo gli override) o punto dichiarato qui sotto
SUBJ = {'The baroque Iron Gate (1703-41)': 'porta', 'The Citadel goes': (39.4725, -0.3658), 'Russafa joins the city': (39.4625, -0.3725), 'The seaside towns join': (39.4690, -0.3350),
        'The Turia floods': (39.4760, -0.3730), 'THE GREAT FLOOD (14 October 1957)': (39.4760, -0.3730), 'The Plan Sur': (39.4520, -0.3870),
        'PLAN SUR: THE RIVER IS MOVED (1964-69)': (39.4520, -0.3870), 'The river is moved': (39.4520, -0.3870), 'A garden in the riverbed': (39.4720, -0.3660),
        'Calatrava arrives': (39.4720, -0.3640), "The America's Cup": (39.4590, -0.3250), 'DANA, 29 October 2024': (39.4350, -0.4000),
        'Stone bridges over the Turia': (39.4770, -0.3700), 'A hospital for the mad': (39.4702, -0.3815), 'Balansiya surrenders': (39.4757, -0.3762), 'The Cathedral and the water court': 'Cathedral',
        'Torres de Serrans': 'Torres de Serrans', 'El Micalet': 'Micalet', 'Torres de Quart': 'Torres de Quart', 'La Llotja de la Seda': 'La Llotja de la Seda',
        'Ciutat de les Arts i les Ciències': 'Hemisferic',
        'The bullring (1850-59)': 'Plaza de Toros', 'North Station (1906-17)': 'Estació del Nord',
        'Central Market (1915-28)': 'Mercat Central', 'Mestalla stadium (1923)': (39.47453, -0.35816), 'City Hall square (1931-33)': 'City Hall (Casa Consistorial)',
        'Oceanogràfic, Palau de les Arts, Àgora (2001-09)': 'Oceanografic', 'The Ensanche (1887)': (39.4680, -0.3700),
        'A convent becomes the main square (1891)': (39.4703, -0.3769), 'The Regional Exhibition': (39.4735, -0.3670),
        'Plaza Redonda (1840)': (39.47358, -0.3766), 'Siege of 1812 (1811-12)': (39.4753, -0.3758), 'Suchet takes Valencia': (39.4753, -0.3758)}
out = []; nc = 0
for a, b, n in sorted(ev):
    sj = SUBJ.get(n, (39.4753, -0.3758))   # non in elenco = scheda sulla citta': il centro storico deve essere in quadro
    if sj == 'porta': sj, pt = None, (34.0, -10.0, D.zdem(34.0, -10.0) + 14.0)   # facciata della porta, non il centro della cattedrale
    if isinstance(sj, str):
        g = D.target(sj); pt = (g["x"], g["y"], D.zdem(g["x"], g["y"]) + min(g["h"] * 0.45, 220))
    elif sj is not None: q_ = pr.L(*sj); pt = (*q_, D.zdem(*q_))
    best = min((max(abs(v) for v in ndc(t, *pt)), t) for t in np.arange(a + 0.5, b, 0.5))[0]
    nc += 1
    if best > 0.85: out.append(f'{n} ({best:.2f})')
    if isinstance(sj, str) and not any(za <= a + 0.1 and zb >= b - 0.1 for za, zb, _ in s['zoom_t']): out.append(f'{n}: monumento senza zoom')
print(f'(c) soggetto in quadro per {nc} voci: {out or "tutte"}'); ok &= not out
# (d) primi 20 s
B = json.load(open(f'{D_}/buildings.json')) + [h for h in json.load(open(f'{D_}/hist.json')) if h.get('kit') != 'block']
C = np.array([np.mean(o['r'], axis=0) for o in B]); born = np.array([o['y'] for o in B]); died = np.array([o.get('d', 9999) for o in B])
cell = {}
for (x, y), b_, d_ in zip(C, born, died): cell.setdefault((int(x // 100), int(y // 100)), []).append((b_, d_))
land = unary_union([Polygon(l['ext'], l.get('holes') or []).buffer(0) for l in json.load(open(f'{D_}/land.json'))])
from shapely.prepared import prep
L = prep(land); wm = 0.0; um = 1.0
for t in np.arange(0, 20.01, 1.0):
    p, f, r, u = basis(t); n = w = c = 0; y_ = yr(t)
    for i in np.linspace(-.95, .95, 25):
        for j in np.linspace(-.95, .95, 15):
            v = f + r * i * HX + u * j * HY
            if v[2] >= -1e-3: continue
            q = p + v * (-p[2] / v[2]); n += 1
            w += q[0] > 3000 and not L.contains(Point(q[0], q[1]))   # solo mare (a est): il Turia in primo piano e' voluto
            c += any(b_ <= y_ < d_ for k in (-1, 0, 1) for m in (-1, 0, 1) for b_, d_ in cell.get((int(q[0] // 100) + k, int(q[1] // 100) + m), []))
    wm = max(wm, w / n); um = min(um, c / n)
print(f'(d) primi 20 s: mare massimo {100 * wm:.0f}% del terreno inquadrato; terreno con edifici entro ~150 m minimo {100 * um:.0f}%'); ok &= wm < 0.1
# (e)
dy = np.diff([yr(t) for t in np.arange(13.0, T, 0.05)]); print(f'(e) anni all\'indietro (13 s -> notte): {int((dy < -0.05).sum())}'); ok &= not (dy < -0.05).any()
# (f) zoom: monumento al centro durante la sosta, camera sopra 45 m
zz = []
for a, b, n in s['zoom_t']:
    g = D.target(n); m = (a + b) / 2
    if n == 'Cathedral' and abs(a - 270.6) < 2: g = {**g, 'x': 34.0, 'y': -10.0, 'h': 33.0}   # zoom sulla Porta di Ferro: il soggetto e' la porta, non il centro della chiesa
    q = ndc(m, g["x"], g["y"], D.zdem(g["x"], g["y"]) + min(g["h"] * 0.45, 220)); p, _ = at(m)
    d = np.linalg.norm(p - np.array([g["x"], g["y"], D.zdem(g["x"], g["y"])]))
    if max(abs(q[0]), abs(q[1])) > 0.2: zz.append(n)
    print(f'    zoom {a:6.1f}-{b:6.1f} anno {yr(m):7.1f} {n[:34]:34s} distanza {d:5.0f} m, altezza {g["h"]:.0f} m')
print(f'(f) {len(s["zoom_t"])} zoom, fuori centro: {zz or "nessuno"}'); ok &= not zz
# pan: velocita' del punto guardato fuori dagli zoom
v = np.linalg.norm(np.diff(G[:, :2], axis=0), axis=1) / np.maximum(np.diff(ct), 1e-3)
dist = np.linalg.norm(P - G, axis=1); inz = np.array([any(a - .3 <= t <= b + .3 for a, b, _ in s['zoom_t']) for t in ct[:-1]]) | (ct[:-1] < 13)
rel = np.where(inz, 0, v / dist[:-1]); i = int(rel.argmax())
print(f'(g) scorrimento massimo fuori dagli zoom: {v[i]:.0f} m/s = {rel[i]:.2f} distanze/s a t={ct[i]:.0f}')
fr = sum(min(b, T) - a for a, b, _ in ev if a < T)
av = np.abs(np.diff(np.degrees(np.unwrap(np.arctan2(P[:, 1] - G[:, 1], P[:, 0] - G[:, 0]))))) / np.maximum(np.diff(ct), 1e-3)
print(f'(h) rotazione massima {av.max():.0f} gradi/s (giro normale 0,9)'); ok &= av.max() < 25
print(f'voci {len(ev)}, zoom {len(s["zoom_t"])}, durata {s["duration"]} s, notte {T}')
print('ESITO:', 'VERDE' if ok else 'ROSSO')
