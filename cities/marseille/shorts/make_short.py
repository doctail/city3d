"""Short Marsiglia (Timelapse Cities): un monumento, 9:16, DUR s, 24 fps. Modello: cities/nyc/shorts/esb/make_short.py.
Citta' ferma all'anno d'inizio del monumento (years costante); il monumento cresce con le sue fasi (lm_year).
Camera: zoom esponenziale d'apertura, giro lento attorno al monumento (arco centrato sul lato della citta'), spinta finale.
Uso (radice repo): PYTHONPATH=. python3 cities/marseille/shorts/make_short.py [slug ...]
Scrive cities/marseille/shorts/<slug>/schedule_<slug>_short.json e piano_<slug>_step2.json (render rado, passo 2)."""
import json, math, os, sys
import numpy as np
from kit.regia_kit import Data, continuous_cam
DUR = 26.0
FPS = 24
# slug: (nome del monumento nella story, anno citta', parametri camera)
#   k = scala (m): max(altezza, 1.15 raggio); d_open/d_mid/d_end = multipli di k; el_* gradi; sweep = ampiezza dell'arco in gradi
SHORTS = {   # decisione del proprietario: 4 Short (CMA CGM, Stade Velodrome, MuCEM, Notre-Dame de la Garde), 26 s
    'cmacgm': dict(name='CMA CGM Tower',          k=151, hz=0.5,  d=(6.0, 3.0, 1.9), el=(28, 18, 11), sweep=100, rad=1500, flip=False),
    'stade':  dict(name='Stade Velodrome',        k=133, hz=0.5,  d=(4.8, 2.8, 1.9), el=(40, 30, 22), sweep=100, rad=4500, flip=False),
    'mucem':  dict(name='MuCEM',                  k=58,  hz=0.5,  d=(6.0, 3.3, 2.3), el=(44, 38, 30), sweep=100, rad=1500, flip=False, lmy=(2013.3, 2014.0)),   # MuCEM: il solido compare a 2013,4 (modello a un blocco): finestra stretta cosi' sale durante lo Short
    'ndg':    dict(name='Notre-Dame de la Garde', k=60,  hz=0.6,  d=(6.0, 2.8, 1.7), el=(36, 30, 22), sweep=100, rad=1500, flip=False),
}
OPEN, PUSH = 5.0, 5.0   # secondi di zoom d'apertura e di spinta finale


def build(slug, cfg, st, D):
    lm = next(l for l in st['landmarks'] if l['name'] == cfg['name']); ph = lm['phases'][0]
    t = D.target(cfg['name']); X, Y, h = t['x'], t['y'], t['h']; zg = D.zdem(X, Y)
    y0, y1 = float(ph['y']), float(ph['y1'])
    if cfg.get('lmy'): y0, y1 = cfg['lmy'][0] + 0.05, cfg['lmy'][1] - 0.05
    yc = float(math.floor(y0))   # anno della citta': fermo
    # lato citta': centroide degli edifici attivi entro rad m; la camera sta dal lato opposto e guarda verso la citta'
    m = (D.by <= y0) & (D.bd > y0) & (np.hypot(D.cx - X, D.cy - Y) < cfg["rad"])
    cx, cy = (float(D.cx[m].mean()), float(D.cy[m].mean())) if m.sum() > 30 else (X, Y + 1.0)
    dx, dy = X - cx, Y - cy
    az_c = math.degrees(math.atan2(dx, dy)) if math.hypot(dx, dy) > 60 else 200.0
    if cfg.get('flip'): az_c += 180.0
    k = cfg['k']; dO, dM, dE = [v * k for v in cfg['d']]; eO, eM, eE = cfg['el']; sw = cfg['sweep']
    az = lambda tt: az_c - sw / 2 + sw * tt / DUR
    tz = lambda f: zg + f * h
    wps = []
    for i in range(0, 9):   # apertura: zoom esponenziale
        u = i / 8; ue = u * u * (3 - 2 * u); tt = OPEN * u
        wps.append((tt, (X, Y, tz(0.35 + (cfg['hz'] - 0.35) * ue)), dO * (dM / dO) ** u, eO + (eM - eO) * ue, az(tt), 35))
    for tt in np.arange(OPEN + 3.0, DUR - PUSH + 0.1, 3.0):   # giro lento
        u = (tt - OPEN) / (DUR - PUSH - OPEN)
        wps.append((float(tt), (X, Y, tz(cfg['hz'])), dM * (1 - 0.1 * u), eM - 2 * u, az(tt), 35))
    dm2, em2 = dM * 0.9, eM - 2
    for i in range(1, 9):   # spinta finale
        u = i / 8; ue = u * u * (3 - 2 * u); tt = DUR - PUSH + PUSH * u
        wps.append((tt, (X, Y, tz(cfg['hz'] + 0.3 * ue)), dm2 * (dE / dm2) ** u, em2 + (eE - em2) * ue, az(tt), 35))
    cam = continuous_cam(wps, DUR)
    sched = {'_doc': f"Short {cfg['name']} (Marsiglia)", 'duration': DUR, 'lens': 35, 'years': [[0.0, yc], [DUR, yc]], 'cam': cam,
             'lm_year': [[0.8, DUR - 3.0, cfg['name'], y0 - 0.05, y1 + 0.05]], 'short': {'slug': slug, 'monument': cfg['name'], 'city_year': yc,
             'target': [round(X, 1), round(Y, 1), round(zg, 1)], 'h': round(h, 1), 'az_center': round(az_c, 1)}}
    return sched


def main():
    st = json.load(open('cities/marseille/story.json')); D = Data(st, 'data_marseille')
    from tools.render_sparse import plan
    slugs = sys.argv[1:] or list(SHORTS)
    for s in slugs:
        d = f'cities/marseille/shorts/{s}'; os.makedirs(d, exist_ok=True)
        sc = build(s, SHORTS[s], st, D); p = f'{d}/schedule_{s}_short.json'; json.dump(sc, open(p, 'w'))
        # piano rado passo 2: primi 3 s completi (apertura), tutto il resto 1 su 2
        plan(p, f'{d}/piano_{s}_step2.json', step=2, full=[(0.0, 3.0)], pad=0.0)
        print(s, sc['short'])


if __name__ == '__main__':
    main()
