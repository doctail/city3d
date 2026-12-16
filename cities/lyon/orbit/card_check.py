"""Controllo schede/inquadratura (Lione Long): per ogni scheda con bersaglio, il bersaglio e' nel quadro della camera dello schedule per tutta la durata?
Uso (radice repo): PYTHONPATH=. python3 cities/lyon/orbit/card_check.py [schedule] [margine=0.92]
Camera come build_render: pos/bersaglio interpolati tra le chiavi, sensore 36 mm (fit orizzontale), 16:9. Il bersaglio e' il centro (z = DEM), piu' il cerchio di raggio R (4 punti)."""
import json, sys, math, numpy as np
from kit.regia_kit import Data
SCH = sys.argv[1] if len(sys.argv) > 1 else 'cities/lyon/orbit/long/schedule_long.json'
MARG = float(sys.argv[2]) if len(sys.argv) > 2 else 0.92
S = json.load(open(SCH)); st = json.load(open('cities/lyon/story.json')); D = Data(st, 'data_lyon')
CK = [(k[0], np.array(k[1], float), np.array(k[2], float), float(k[3]) if len(k) > 3 else float(S['lens'])) for k in S['cam']]
def cam(t):
    if t <= CK[0][0]: return CK[0][1:]
    for (ta, pa, qa, la), (tb, pb, qb, lb) in zip(CK, CK[1:]):
        if t <= tb:
            u = (t - ta) / max(1e-9, tb - ta); us = u * u * (3 - 2 * u); return pa + (pb - pa) * u, qa + (qb - qa) * u, la + (lb - la) * us
    return CK[-1][1:]
def proj(P, t):
    p, q, lens = cam(t); fw = q - p; fw /= np.linalg.norm(fw); rt = np.cross(fw, [0, 0, 1.0]); rt /= np.linalg.norm(rt); up = np.cross(rt, fw)
    d = P - p; z = d @ fw
    if z < 1: return None
    return (d @ rt) / z / (18.0 / lens), (d @ up) / z / (18.0 / lens * 9 / 16)
cards = {c['title']: dict(c) for c in st['montaggio']['cards']}
CT = json.load(open('cities/lyon/orbit/long/cards_targets.json'))
for k, v in CT.items():
    if not k.startswith('S:'): cards.setdefault(k, {'title': k})['target'] = v   # target finali (override di make_orbit.py)
bad = 0
for c in S['cards']:
    sc = cards.get(c['title'])
    if not sc or not sc.get('target'): print(f"{c['t_in']:6.1f} {c['title'][:34]:34s} (senza bersaglio)"); continue
    tg = D.target(sc['target'])
    if tg is None: print(f"{c['t_in']:6.1f} {c['title'][:34]:34s} BERSAGLIO NON TROVATO {sc['target']}"); bad += 1; continue
    z = D.zdem(tg['x'], tg['y']) + (min(40.0, tg.get('h', 0) * 0.35) if tg.get('kind') == 'landmark' else 0.0); ok = 0; n = 0; mx = 0
    t0, t1 = c['t_in'], c['t_out']
    if tg.get('kind') == 'landmark':   # monumento: conta la SOSTA (fasi, camera sul monumento); lo zoom dentro/fuori e' il raccordo di 3 s
        w = [l for l in S['lm_year'] if l[2].startswith(tg['name']) and l[0] >= t0 - 12 and l[1] <= t1 + 12]
        if w: t0, t1 = w[0][0], w[0][1]
    for t in np.arange(t0, t1 + 0.01, 0.5):
        r = proj(np.array([tg['x'], tg['y'], z]), t); n += 1
        if r and abs(r[0]) <= MARG and abs(r[1]) <= MARG: ok += 1
        mx = max(mx, max(abs(r[0]), abs(r[1])) if r else 9)
    flag = 'OK ' if ok == n else ('PARZ' if ok else 'FUORI')
    if ok != n: bad += 1
    print(f"{c['t_in']:6.1f} {flag} {c['title'][:34]:34s} nel quadro {ok}/{n}  max|x,y|={mx:.2f}  {sc['target'][:40]}")
print('schede non interamente in quadro:', bad)
if '--dett' in sys.argv:
    for nm in sys.argv[sys.argv.index('--dett') + 1:]:
        c = next(c for c in S['cards'] if c['title'] == nm); tg = D.target(cards[nm]['target']); z = D.zdem(tg['x'], tg['y']); print(nm, tg['x'], tg['y'], tg['R'])
        for t in np.arange(c['t_in'], c['t_out'] + 0.01, 1.0):
            r = proj(np.array([tg['x'], tg['y'], z]), t); p, q, l = cam(t); print(f'  t {t:6.1f} xy {None if not r else (round(r[0],2), round(r[1],2))} camtgt {q.round(0)} pos {p.round(0)}')

print('--- soste con bersaglio (non monumento)')
for so in st['regia']['soste']:
    tg = D.target(CT.get('S:' + so['caption'], so.get('target')))
    if not tg or tg.get('kind') == 'landmark': continue
    w = [x for x in S['soste'] if x[4].startswith(so['caption'][:20])]
    if not w: continue
    z = D.zdem(tg['x'], tg['y']); ok = n = 0; mx = 0
    for t in np.arange(w[0][0], w[0][1] + 0.01, 0.5):
        r = proj(np.array([tg['x'], tg['y'], z]), t); n += 1
        if r and abs(r[0]) <= MARG and abs(r[1]) <= MARG: ok += 1
        mx = max(mx, max(abs(r[0]), abs(r[1])) if r else 9)
    print(f"{w[0][0]:6.1f} {'OK ' if ok == n else 'FUORI'} {so['caption'][:40]:40s} {ok}/{n} max={mx:.2f}")
