"""Valencia Long, formula Timelapse Cities (camera alta rotante, regia.camera=orbit_high).
Uso (radice repo): PYTHONPATH=. python3 cities/valencia/orbit/make_orbit.py [data_dir] [out_dir]
data_dir = dati scompattati da data_valencia_src dopo `python3 hist_valencia.py data_dir`. story.json NON viene modificata: gli override stanno qui.
I monumenti vengono ricostruiti in data_dir/landmarks.json (quello di data_valencia_src ha nomi vecchi: Serranos, Lonja, ...) e copiati in out_dir/landmarks.json.gz.
Origine (0,0) = lat0/lon0 della story (Cattedrale a x=57, y=25)."""
import json, sys, os, math, gzip
import numpy as np
from kit import regia_kit as RK, landmarks_kit as LK

DATA = sys.argv[1] if len(sys.argv) > 1 else 'data_valencia'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'cities/valencia/orbit/long'
STORY = 'cities/valencia/story.json'
DURATION = 660.0   # preset story_first: si parte dal 1238, niente notte, recap 20 s
LEGGI = 1.0   # s in piu' di lettura per scheda: con gli anni che corrono nessun vuoto oltre 10 s
from kit.geo import load_story
st = load_story(STORY); st['regia']['preset'] = None   # preset gia' applicato; il lock automatico del kit toglieva i monumenti dagli zoom: il gate si controlla in fondo
LK.build(STORY, DATA, montage=False, quiet=True)
R, C = st['regia'], st['montaggio']['cards']

# centro del giro: citta' islamica -> cinta 1356 -> Ensanche -> citta' d'oggi (verso il fiume spostato e il mare, senza uscire dalla citta')
CP = [[1238, 10, 0], [1356, -90, -100], [1800, -80, -130], [1865, -60, -200], [1900, 0, -350], [1950, 150, -450], [1970, 250, -550], [2026, 300, -550]]
AP = [[1238, 600], [1356, 850], [1800, 950], [1900, 1600], [1950, 2000], [2026, 2300]]
R.update({'camera': 'orbit_high', 'duration': DURATION, 'rmax': 30.0,
          'orbit': {'deg_s': 0.9, 'alt': 1400, 'el': 38, 'zoom_in': 3.0, 'zoom_out': 3.0, 'hold_min': 2.0, 'terrain_z': True, 'c_path': CP, 'alt_path': AP}})
for k in ('drone', 'max_duration', 'lens'): R.pop(k, None)


def sosta(y0, **kw):
    for s in R['soste']:
        if abs(s['y0'] - y0) < 0.01: s.update(kw); return
    raise SystemExit(f'sosta mancante: {y0}')


def card(title, **kw):
    for c in C:
        if c['title'] == title:
            c.update(kw)
            if kw.get('target', 1) is None: c.pop('target', None)
            return
    raise SystemExit('scheda mancante: ' + title)


# 1) soste doppione di una scheda: tolte (la scheda fa il lavoro, con lo zoom sul monumento)
DROP = [1238.0, 1923.3, 1262, 1356, 1381, 1392, 1441, 1483, 1518, 1865, 1909.38, 1986, 1995]
R['soste'] = [s for s in R['soste'] if not any(abs(s['y0'] - y) < 0.01 for y in DROP)]
# 2) soste rimaste: l'anno non va mai all'indietro (y1 = y0), il monumento cresce con le sue fasi (lm_year)
sosta(1703, y1=1703, lm_y0=1736, lm_y1=1741, dur=9)   # Puerta de los Hierros
sosta(1811.98, dur=5)
sosta(1850, y1=1850, lm_y0=1855, lm_y1=1859, dur=9)
sosta(1887, y1=1890.9, dur=6)
sosta(1891, y1=1892)
sosta(1906, y1=1906, lm_y0=1906, lm_y1=1917, dur=9)
sosta(1915, y1=1915, lm_y0=1915, lm_y1=1928, dur=9)
sosta(1931, y1=1933, target='City Hall (Casa Consistorial)', shot='medium', lm_y0=1906.5, lm_y1=1933, dur=9)
sosta(1957.78, dur=8)
sosta(1964, dur=10)
sosta(2001, y1=2001, target='Oceanografic', lm_y0=2001.5, lm_y1=2002.95, dur=9)
# 3) schede: monumento inquadrato -> zoom; schede che non parlano di quel monumento -> inquadratura d'insieme
card('The Cathedral and the water court', target='Cathedral', lm_y0=1262, lm_y1=1300, hold_s=10)
card('Torres de Serrans', target='Torres de Serrans', lm_y0=1392, lm_y1=1398, hold_s=9)
card('El Micalet', target='Micalet', lm_y0=1381, lm_y1=1429, hold_s=9)
card('Torres de Quart', target='Torres de Quart', lm_y0=1441, lm_y1=1460, hold_s=9)
card('La Llotja de la Seda', target='La Llotja de la Seda', lm_y0=1483, lm_y1=1498, hold_s=9)
card('Ciutat de les Arts i les Ciències', target='Hemisferic', lm_y0=1997.3, lm_y1=1998.3, hold_s=9)
for c in C:
    c['hold_s'] = float(c.get('hold_s', 5.0)) + LEGGI
for t in ('The Senyera coronada', 'The Senyera becomes official', 'The city rises', 'Capital of the Republic', 'The Basilica and the Falles'):   # Basilica: tetto piatto, MONUMENTI.md
    card(t, target=None)

# lato di ripresa dei monumenti (cities/valencia/orbit/MONUMENTI.md): azimut da est antiorario; elevazione solo dove la strada e' stretta
LATO = {'La Llotja de la Seda': -135, 'Mercat Central': -100, 'Hemisferic': -100, 'Cathedral': -140, 'Micalet': -140, 'Torres de Serrans': 75,
        'Torres de Quart': 178, 'Estació del Nord': 60, 'Plaza de Toros': -100, 'City Hall (Casa Consistorial)': 10, 'Oceanografic': -40}
ELEV = {'Torres de Quart': 46.0}
ROT_MAX, ROT_T = 80.0, 7.0   # correzione massima (gradi) e durata del raccordo (s): sopra, il giro diventerebbe un volo
wrap = lambda a: (a + 180.0) % 360.0 - 180.0


def residui(az0):
    """gradi fra la camera a meta' zoom (az = az0 + 0,9 t, antiorario da est = 90 - az) e il lato voluto."""
    return [wrap(LATO[n] - (90.0 - (az0 + 0.9 * (a + b) / 2))) for a, b, n in ZOOMS if n in LATO]


ZOOMS = RK.run(st, data_dir=DATA, out_dir=OUT, write=False, quiet=True)['sched']['zoom_t']
R['az'] = float(min(range(0, 360, 2), key=lambda a0: sum(max(0.0, abs(d) - 0.0) ** 2 for d in residui(a0))))
RK.run(st, data_dir=DATA, out_dir=OUT, write=True, quiet=True)

# ------------------------------------------------------------------ dopo il kit
# a) pan: schede/soste d'area lontane dal centro del giro -> il giro scivola sul bersaglio (raccordi lenti) e si allarga/stringe
#    [titolo, lat, lon, quota di spostamento, scala distanza]
PAN = [['The Furs of Valencia', 39.4770, -0.3700, 0.6, 1.0],
       ['Stone bridges over the Turia', 39.4768, -0.3710, 0.9, 1.15],
       ['A hospital for the mad', 39.4702, -0.3815, 0.8, 0.8],
       ['The Citadel goes', 39.4725, -0.3658, 1.0, 0.65],
       ['Russafa joins the city', 39.4625, -0.3725, 0.85, 1.0],
       ['The seaside towns join', 39.4668, -0.3240, 1.0, 0.85],
       ['The Ensanche (1887)', 39.4680, -0.3700, 0.7, 1.0],
       ['A convent becomes the main square (1891)', 39.4703, -0.3769, 1.0, 0.6],
       ['Mestalla stadium (1923)', 39.47453, -0.35816, 0.65, 1.0],
       ['The Regional Exhibition', 39.4735, -0.3670, 1.0, 0.7],
       ['The Turia floods', 39.4760, -0.3730, 0.9, 0.95],
       ['THE GREAT FLOOD (14 October 1957)', 39.4760, -0.3730, 0.9, 0.95],
       ['The Plan Sur', 39.4520, -0.3870, 0.85, 1.7],
       ['PLAN SUR: THE RIVER IS MOVED (1964-69)', 39.4520, -0.3870, 0.85, 1.7],
       ['The river is moved', 39.4520, -0.3870, 0.85, 1.7],
       ['A garden in the riverbed', 39.4720, -0.3660, 0.9, 1.0],
       ['Calatrava arrives', 39.4720, -0.3640, 0.9, 1.0],
       ["The America's Cup", 39.4590, -0.3250, 0.75, 1.1],
       ['DANA, 29 October 2024', 39.4400, -0.3950, 0.8, 1.9]]
# b) anni che corrono durante una scheda (mura che cadono, parco): [titolo scheda, anno finale]
RAMP = {'Balansiya surrenders': 1238.8, 'The walls come down': 1868.0, 'A garden in the riverbed': 1988.5}
RAMP_T = 6.5   # s di raccordo del pan
PAN_LATO = {}   # il mare e' inquadrato dalle correzioni per tempo (c)
TIGHT = {'Hemisferic': 0.85, 'Oceanografic': 1.5}   # Oceanografic piu' largo: resta in quadro anche la citta'
# monumenti vicini che crescono nella stessa sosta (la scheda li nomina): [nome dello zoom, monumento, anno iniziale, anno finale]
VICINI = [['Hemisferic', 'Museu de les Ciencies', 1998.0, 2000.9], ['Oceanografic', 'Palau de les Arts', 2001.0, 2005.8], ['Oceanografic', 'Agora', 2008.5, 2009.5]]
pr = RK.Proj.of(st)
DD = RK.Data(st, DATA)
for fn in ('schedule_valencia.json',):
    p = os.path.join(OUT, fn); s = json.load(open(p))
    win = {c['title']: (c['t_in'], c['t_out']) for c in s['cards']}
    for a, b, _y0, _y1, cap in s['soste']: win[cap] = (a, b)
    T = np.array([k[0] for k in s['cam']]); P = np.array([k[1] for k in s['cam']]); G = np.array([k[2] for k in s['cam']])
    W = np.zeros((len(T), len(PAN)))
    for j, (name, la, lo, q, sc) in enumerate(PAN):
        if name not in win: raise SystemExit('pan senza scheda/sosta: ' + name)
        a, b = win[name]
        u = np.clip((T - (a - RAMP_T + 1.5)) / RAMP_T, 0, 1); v = np.clip((T - (b - 1.5)) / RAMP_T, 0, 1)
        W[:, j] = u * u * (3 - 2 * u) * (1 - v * v * (3 - 2 * v))
    for a, b, _n in s['zoom_t']:   # lo zoom sul monumento ha la precedenza
        u = np.clip((T - (a - 3)) / 3, 0, 1); v = np.clip((T - b) / 3, 0, 1)
        W *= (1 - u * u * (3 - 2 * u) * (1 - v * v * (3 - 2 * v)))[:, None]
    tot = np.maximum(W.sum(1), 1.0); W = W / tot[:, None]; base = 1 - W.sum(1)
    Gn = G * base[:, None]; scale = base.copy()
    for j, (name, la, lo, q, sc) in enumerate(PAN):
        x, y = pr.L(la, lo)
        tg = G + q * (np.array([x, y, 0.0]) - G) * np.array([1.0, 1.0, 0.0])
        Gn += W[:, j:j + 1] * tg; scale += W[:, j] * sc
        if math.hypot(x, y) > 2500:   # trasferimento lungo (mare): a meta' strada la camera si alza e tiene in quadro citta' e arrivo, mai solo campi
            scale += 4.0 * W[:, j] * (1 - W[:, j]) * 1.1
    Pn = Gn + (P - G) * scale[:, None]
    for a, b, n in s['zoom_t'] + [[*win[k], k] for k in PAN_LATO]:   # il giro accosta il lato buono (rotazione attorno al punto guardato, raccordi lenti)
        if n not in LATO and n not in PAN_LATO: continue
        V = Pn - Gn; mid = int(np.argmin(abs(T - (a + b) / 2)))
        d = max(-ROT_MAX, min(ROT_MAX, wrap(LATO.get(n, PAN_LATO.get(n)) - math.degrees(math.atan2(V[mid, 1], V[mid, 0])))))
        u = np.clip((T - (a + 3 - ROT_T)) / ROT_T, 0, 1); v = np.clip((T - (b - 3)) / ROT_T, 0, 1)
        w = u * u * (3 - 2 * u) * (1 - v * v * (3 - 2 * v))
        th = np.radians(d) * w; hx = V[:, 0] * np.cos(th) - V[:, 1] * np.sin(th); hy = V[:, 0] * np.sin(th) + V[:, 1] * np.cos(th)
        if n in ELEV:
            dist = np.linalg.norm(V, axis=1); h = np.maximum(np.hypot(hx, hy), 1e-6); el = np.arctan2(V[:, 2], h)
            el = el + (np.radians(ELEV[n]) - el) * w; hx, hy = hx / h * dist * np.cos(el), hy / h * dist * np.cos(el); V[:, 2] = dist * np.sin(el)
        Pn = Gn + np.stack([hx, hy, V[:, 2]], 1)
    for a, b, n in s['zoom_t']:   # Citta' delle Arti: un po' piu' stretti
        if n not in TIGHT: continue
        u = np.clip((T - (a - 1)) / 4, 0, 1); v = np.clip((T - (b - 3)) / 4, 0, 1)
        w = u * u * (3 - 2 * u) * (1 - v * v * (3 - 2 * v))
        Pn = Gn + (Pn - Gn) * (1 - (1 - TIGHT[n]) * w)[:, None]
    # c) correzioni del gate LIGHT: inquadrature scritte per tempo [t, [x, y, z], distanza, azimut, elevazione], raccordi ri/ro
    def at(t):   # inquadratura corrente all'istante t (per tenerla ferma sul soggetto)
        i = int(np.argmin(abs(T - t))); V = Pn[i] - Gn[i]; d = float(np.linalg.norm(V))
        return Gn[i].tolist(), d, math.degrees(math.atan2(V[1], V[0])), math.degrees(math.asin(V[2] / d))
    def focus(keys, ri, ro):
        global Pn, Gn
        keys = [[t, [g[0], g[1], DD.zdem(g[0], g[1]) + g[2]], d, a, e] if rel else [t, g, d, a, e] for t, g, d, a, e, rel in [(*k, True) if len(k) == 5 else k for k in keys]]
        kt = [k[0] for k in keys]; az = np.degrees(np.unwrap(np.radians([k[3] for k in keys])))
        V = Pn - Gn; d = np.linalg.norm(V, axis=1); a0 = np.degrees(np.arctan2(V[:, 1], V[:, 0])); el = np.degrees(np.arcsin(V[:, 2] / d))
        u = np.clip((T - (kt[0] - ri)) / ri, 0, 1); v = np.clip((T - kt[-1]) / ro, 0, 1)
        w = u * u * (3 - 2 * u) * (1 - v * v * (3 - 2 * v))
        tt = np.clip(T, kt[0], kt[-1]); j = np.clip(np.searchsorted(kt, tt, side='right') - 1, 0, max(len(kt) - 2, 0))
        x = np.clip((tt - np.array(kt)[j]) / np.maximum(np.array(kt)[np.minimum(j + 1, len(kt) - 1)] - np.array(kt)[j], 1e-6), 0, 1); x = x * x * (3 - 2 * x)
        K = lambda c: np.array(c)[j] * (1 - x) + np.array(c)[np.minimum(j + 1, len(kt) - 1)] * x
        G2 = np.stack([K([k[1][i] for k in keys]) for i in range(3)], 1)
        Gn = Gn + (G2 - Gn) * (1 - (1 - w) ** 2)[:, None]   # il punto guardato arriva prima, poi la camera scende
        # differenza di azimut continua nel tempo (mai salti di 360 gradi a meta' raccordo)
        df = np.degrees(np.unwrap(np.radians(K(az) - a0))); m = int(np.argmin(abs(T - (kt[0] + kt[-1]) / 2))); df -= 360.0 * np.round(df[m] / 360.0)
        d = d * (K([k[2] for k in keys]) / d) ** w; a0 = a0 + df * w; el = el + (K([k[4] for k in keys]) - el) * w
        a0, el = np.radians(a0), np.radians(el)
        Pn = Gn + d[:, None] * np.stack([np.cos(el) * np.cos(a0), np.cos(el) * np.sin(a0), np.sin(el)], 1)
    hold = lambda t0, t1, G, d, az, el, drift=-0.6: [[t0, G, d, az - drift * (t1 - t0) / 2, el], [t1, G, d, az + drift * (t1 - t0) / 2, el]]
    # Porta di Ferro di fronte (la facciata guarda a SO), Micalet di lato
    focus(hold(*win['The baroque Iron Gate (1703-41)'], [34.0, -10.0, 14.0], 125.0, -120.0, 49.0, -0.8), 5.5, 6.0)
    # Hemisferic fermo in quadro per tutta la sua scheda
    g_, d_, a_, e_ = at(win['Ciutat de les Arts i les Ciències'][0] + 4.5)
    a, b = win['Ciutat de les Arts i les Ciències']
    focus([[a - 0.4, g_, 1600.0, -84.0, 36.0, False], [a + 1.5, g_, 265.0, -77.0, 25.0, False], [b, g_, 265.0, -73.0, 25.0, False]], 3.0, 3.2)
    # mare: prima citta' e Cabanyal insieme (camera da nord), poi il villaggio; mai solo campi
    cab = [*pr.L(39.4700, -0.3285), 15.0]; mid = [(cab[0] + 0.0) / 2, (cab[1] - 350.0) / 2, 15.0]
    a, b = win['The seaside towns join']
    c0 = win['A convent becomes the main square (1891)'][0]; sq = [*pr.L(39.4703, -0.3769), 10.0]
    focus([[c0, sq, 1000.0, 68.0, 42.0], [a - 0.9, sq, 1000.0, 74.0, 42.0], [a + 1.4, mid, 6600.0, 90.0, 46.0], [a + 2.0, mid, 6600.0, 90.0, 46.0], [a + 4.4, cab, 1900.0, 80.0, 40.0], [b - 1.0, cab, 1800.0, 76.0, 40.0]], 2.0, 3.5)
    # piena tenuta ferma
    g_, d_, a_, e_ = at(win['The Turia floods'][0] + 2.0)
    focus([k + [False] for k in hold(win['The Turia floods'][0] + 2.0, win['The Plan Sur'][1] - 1.5, g_, d_, a_, e_)], 2.0, 4.0)
    # Plan Sur: citta' densa al centro, nuovo alveo a sinistra (cantiere che avanza, poi acqua), vecchio letto a destra; giro lento
    focus(hold(win['PLAN SUR: THE RIVER IS MOVED (1964-69)'][0] + 0.8, win['The river is moved'][1], [-700.0, -2100.0, 10.0], 5500.0, -45.0, 49.0, -1.2), 6.0, 3.5)
    # primi 30 s: si parte vicini e di lato, la camera gira e si apre
    V = Pn - Gn; e = np.sin(np.clip(T / 30.0, 0, 1) * math.pi / 2); th = np.radians(42.0 * (1 - e)); k_ = 0.6 + 0.4 * e
    Pn = Gn + np.stack([V[:, 0] * np.cos(th) - V[:, 1] * np.sin(th), V[:, 0] * np.sin(th) + V[:, 1] * np.cos(th), V[:, 2]], 1) * k_[:, None]
    # primi 20 s: la citta' CON il Turia (fiume in primo piano e di lato)
    focus([[0.0, [150.0, 300.0, 10.0], 1350.0, 100.0, 36.0], [10.0, [150.0, 300.0, 10.0], 1550.0, 80.0, 36.0], [20.0, [100.0, 250.0, 10.0], 1800.0, 62.0, 38.0]], 1.0, 14.0)
    s['cam'] = [[k[0], [round(float(v), 1) for v in Pn[i]], [round(float(v), 1) for v in Gn[i]], k[3]] for i, k in enumerate(s['cam'])]
    if True:
        for name, y1 in RAMP.items():
            a, b = win[name]; Y = [list(q_) for q_ in s['years']]
            y0 = float(np.interp(a + 0.1, [q_[0] for q_ in Y], [q_[1] for q_ in Y]))
            Y = [q_ for q_ in Y if not (a + 0.1 < q_[0] <= b + 0.05)]
            Y = sorted(Y + [[round(a + 0.1, 3), y0], [round(b - 0.01, 3), y1]])
            s['years'] = Y
    # margine di crescita (come Parigi): a fine finestra le ultime parti non devono essere ancora a meta'
    # il cantiere finisce al 45% della finestra: i fotogrammi centrali della sosta mostrano il monumento finito (22 dic: a meta' cantiere erano blocchi)
    s['lm_year'] = s['lm_year'] + [[a, b, m, y0, y1] for a, b, n, _p, _q in s['lm_year'] for z, m, y0, y1 in VICINI if z == n]
    s['lm_year'] = [[a, b, n, y0, round(y1 + 1.2 * (y1 - y0), 3)] for a, b, n, y0, y1 in s['lm_year']]
    for r in s['lm_year']:   # la Porta di Ferro c'e' per tutta la sua scheda; l'arena cresce gia' da inizio zoom
        for t0, t1, n in s['zoom_t']:
            if r[2] == n and t0 <= r[0] <= t1:
                if abs(t0 - win['The baroque Iron Gate (1703-41)'][0]) < 1: r[0], r[1], r[3], r[4] = t0, t1, 1741.5, 1741.6
                elif n == 'Plaza de Toros': r[0], r[1] = t0, t1
    from kit import view_gate as VG   # dopo pan e rotazioni: la citta' resta in campo
    PTS = VG.points(DATA)
    if os.environ.get('PRELOCK'): json.dump(s, open(os.environ['PRELOCK'], 'w'))
    if VG.runs(*VG.series(s, PTS)): print('view lock finale: corretti', VG.lock(s, PTS), 's')   # solo se il gate e' rosso: il lock sposta l'inquadratura dal soggetto
    json.dump(s, open(os.path.join(OUT, 'schedule_long.json'), 'w'))
    os.remove(p)
with open(os.path.join(DATA, 'landmarks.json'), 'rb') as f, gzip.GzipFile(os.path.join(OUT, 'landmarks.json.gz'), 'wb', mtime=0) as g: g.write(f.read())
print('ok ->', OUT)
