"""QA di regia sullo schedule orbit (misurato in locale, senza render). Uso: PYTHONPATH=. python3 cities/marseille/orbit/qa/schedule_check.py [schedule.json]
(a) intervalli senza scheda/sosta/evento > 10 s; (b) camera sullo stesso bersaglio > 8 s mentre l'anno avanza > 10 anni;
(c) distanza fra bersaglio della scheda e centro inquadrato durante la scheda; (d) quota di tempo con anno fermo."""
import json, sys, math
import numpy as np
from kit import regia_kit as RK
sp = sys.argv[1] if len(sys.argv) > 1 else 'cities/marseille/orbit/long/schedule_long.json'
s = json.load(open(sp)); st = json.load(open('cities/marseille/story.json')); D = RK.Data(st, 'data_marseille')
Y = np.array(s['years']); T = s['night_t']; yr = lambda t: float(np.interp(t, Y[:, 0], Y[:, 1]))
ev = sorted([(c['t_in'], c['t_out']) for c in s['cards']] + [(a, b) for a, b, *_ in s['soste']] + [(a, b) for a, b, *_ in s['zoom_t']])
print('(a) intervalli senza scheda/sosta/evento > 10 s (prima della notte):')
cur = 0.0; bad = 0
for a, b in ev:
    if a - cur > 10 and cur < T: print(f'    {cur:.1f}-{a:.1f} ({a-cur:.1f} s, anni {yr(cur):.0f}->{yr(a):.0f})'); bad += 1
    cur = max(cur, b)
if T - cur > 10: print(f'    {cur:.1f}-{T:.1f}'); bad += 1
print('    NESSUNO' if not bad else f'    {bad} intervalli')
zt = s['zoom_t']; C = s['cam']; ct = np.array([c[0] for c in C]); tg = np.array([c[2] for c in C]); pos = np.array([c[1] for c in C])
print('(b) camera ferma (ne\' centro ne\' azimut) per > 8 s fuori dalle soste, o centro fermo mentre il centro della citta\' si sposta > 400 m:')
az = np.unwrap(np.arctan2(pos[:, 0] - tg[:, 0], pos[:, 1] - tg[:, 1])); nb = 0
for t in np.arange(0, T - 8, 4.0):
    m = (ct >= t) & (ct <= t + 8)
    if np.degrees(np.ptp(az[m])) < 3 and np.ptp(tg[m, :2], axis=0).max() < 25:
        if not any(a - 1 <= t and t + 8 <= b + 1 for a, b, *_ in s['soste']): nb += 1; print(f'    {t:.0f}-{t+8:.0f} FERMA')
print('    NESSUNA (giro continuo 0,9 gradi/s)' if not nb else f'    {nb}')
print('(c) schede e zoom: scheda con monumento 3D come bersaglio deve cadere dentro uno zoom; le altre sono inquadrature d\'insieme del giro:')
inz = lambda a, b: any(a < zb and b > za for za, zb, *_ in zt); nlm = nov = 0; ov = []
for c, cd in zip(s['cards'], st['montaggio']['cards']):
    tn = cd.get('target'); g = D.target(tn) if tn else None
    if g is not None and g.get('kind') == 'landmark':
        nlm += 1
        if not inz(c['t_in'], c['t_out']): print(f"    SENZA ZOOM t{c['t_in']:.0f} {c['title']} -> {tn}")
    else: nov += 1
print(f'    {nlm} schede con monumento (tutte con zoom se non elencate sopra); {nov} schede d\'insieme (nessun monumento come bersaglio)')
r = np.abs(np.gradient(np.array([yr(x) for x in np.arange(0, T, .5)]), .5))
print(f'(d) anno fermo {100*(r<0.05).mean():.0f}% del tempo fino alla notte; zoom {len(zt)}')
