"""Verifica indipendente della regia vantage di Marsiglia (kit/vantage_check.py) + grafici. Uso (dalla radice del repo):
   python cities/marseille/qa/vantage/check.py [schedule.json] [outdir]"""
import json, math, os, sys
sys.path.insert(0, os.getcwd())
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from kit import vantage_check as VC, vantage_kit as V, drone_kit as DK, regia_kit as RK, geo
sp = sys.argv[1] if len(sys.argv) > 1 else 'schedule_marseille.json'; out = sys.argv[2] if len(sys.argv) > 2 else 'cities/marseille/qa/vantage'
os.makedirs(out, exist_ok=True)
sc = json.load(open(sp)); st = geo.load_story('marseille'); DD = 'data_marseille'
r = VC.analyze(sc, DD, st)
txt = [VC.summary(r, sc)]
# ---- schede: bersaglio in quadro
Dt = RK.Data(st, DD); dem = DK.load_dem(DD); lens = float(sc['lens'])
zones = {z['name']: np.array(Dt.proj.ring(z['ring'])) for z in st['history']['zones']}
def card_xy(spec):
    if spec in zones: Pz = zones[spec]; return Pz.mean(0), 'zona'
    t = Dt.target(spec)
    return ((t['x'], t['y']), 'punto') if t else (None, None)
ts = r['ts']; ok = 0; bad = []; gen = 0
for c in sc['cards']:
    spec = next((x.get('target') for x in st['montaggio']['cards'] if x['title'] == c['title']), None)
    if not spec: gen += 1; continue
    xy, kind = card_xy(spec)
    if xy is None: bad.append((c['title'], 'bersaglio non risolto')); continue
    ii = np.nonzero((ts >= c['t_in']) & (ts <= c['t_out']))[0]
    Ev = np.array([xy[0], xy[1], float(dem(xy[0], xy[1]))]); w = []
    for i in ii:
        u, v, _z = V.project(Ev[None, :], r['P'][i], r['L'][i], lens); w.append(max(abs(u[0]), abs(v[0])))
    # il bersaglio e' costruito in quell'anno? (se non ancora, la scheda e' sul passato della citta': ok se la citta' e' in quadro)
    if np.mean(np.array(w) <= 1.0) >= 0.9: ok += 1
    else: bad.append((c['title'][:40], f"in quadro {np.mean(np.array(w) <= 1.0):.0%}, t={c['t_in']:.0f}"))
txt.append(f"schede: {len(sc['cards'])} totali, {gen} generali (nessun bersaglio, vista larga), {ok} con bersaglio in quadro (>= 90% del tempo), fuori quadro: {len(bad)} {bad[:8]}")
open(os.path.join(out, 'metriche.txt'), 'w').write('\n'.join(txt) + '\n'); print('\n'.join(txt))
# ---- grafici
P = r['P']; L = r['L']; wins = [(s[0], s[1], s[2], s[3], s[4]) for s in sc['drone']['stays'] if s[4] != 'finale']
fig = plt.figure(figsize=(15, 8.5)); ax = fig.add_axes([0.04, 0.07, 0.5, 0.88])
M = V.CityMask(DD)
for y, col in [(1700, '#2980b9'), (1850, '#16a085'), (1900, '#f39c12'), (1950, '#d35400'), (2026, '#c0392b')]:
    m = M.at(y)[0]; ax.contour(M.xc, M.xc, m.astype(float), [0.5], colors=col, linewidths=0.8); ax.plot([], [], color=col, label=f'citta\' {y}')
seg = np.stack([P[:-1, :2], P[1:, :2]], 1); from matplotlib.collections import LineCollection
lc = LineCollection(seg, cmap='viridis', norm=plt.Normalize(0, r['ts'][-1])); lc.set_array(r['ts'][:-1]); lc.set_linewidth(2); ax.add_collection(lc)
ax.plot(L[:, 0], L[:, 1], 'm:', lw=1, label='punto guardato')
for k in range(0, len(ts), 120): ax.annotate(f'{ts[k]:.0f}s', P[k, :2], fontsize=6, color='k')
for (a, b, x, y, n) in wins:
    ax.plot([x], [y], 'r*', ms=6); i = int(np.argmin(abs(ts - (a + b) / 2))); ax.plot([P[i, 0], x], [P[i, 1], y], 'r-', lw=0.4)
ax.plot([P[0, 0]], [P[0, 1]], 'gs'); ax.plot([P[-1, 0]], [P[-1, 1]], 'ks'); ax.set_aspect('equal'); ax.grid(alpha=.3); ax.legend(fontsize=7, loc='upper right')
ax.set_title('Pianta: percorso camera (colore = tempo), punto guardato, hover (stelle rosse), contorni della citta\' per anno'); ax.set_xlim(-12000, 11000); ax.set_ylim(-12000, 11000)
a2 = fig.add_axes([0.60, 0.70, 0.37, 0.25]); a2.plot(ts, r['dist'], label='distanza camera-bersaglio (m)'); a2.plot(ts, P[:, 2], label='quota (m)'); a2.set_yscale('log'); a2.legend(fontsize=7); a2.grid(alpha=.3)
a3 = fig.add_axes([0.60, 0.39, 0.37, 0.25], sharex=a2); a3.plot(ts, r['share'], label='quota quadro su citta\''); a3.plot(ts, r['sea'], label='mare'); a3.plot(ts, r['cov'], label='edifici vivi in quadro'); a3.axhline(0.35, color='r', ls='--', lw=.8); a3.legend(fontsize=7); a3.grid(alpha=.3)
a4 = fig.add_axes([0.60, 0.07, 0.37, 0.25], sharex=a2); a4.plot(ts, r['year'], label='anno'); a4.plot(ts, r['pitch'] * 40, label='inclinazione x40'); a4.legend(fontsize=7); a4.grid(alpha=.3); a4.set_xlabel('s')
for a in (a2, a3, a4):
    for (x0, x1, _x, _y, n) in wins: a.axvspan(x0, x1, color='#f39c12', alpha=0.2)
fig.savefig(os.path.join(out, 'percorso.png'), dpi=80); print('grafico ok')
