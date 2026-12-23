"""Siviglia Long 'camera alta rotante' (Timelapse Cities, regole story_first del 22/12: si parte dal 1248, niente notte, recap 20 s).
La storia (cartelli, kind, titolo) sta in cities/sevilla/story.json; soggetti delle schede e percorso del centro stanno qui. Uso (dalla radice del repo):
  python3 cities/sevilla/orbit/make_orbit.py [data_dir] [out_dir]   -> out_dir/schedule_long.json, piano*.json, orbit/regia.txt
Il centro e la quota del giro seguono nel TEMPO (orbit.t_path) il soggetto della scheda sullo schermo; fra le schede la citta' dell'anno."""
import copy, json, os, subprocess, sys
import numpy as np
from kit import regia_kit as RK
from kit.geo import load_story

DATA = sys.argv[1] if len(sys.argv) > 1 else 'data_sevilla'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'cities/sevilla/orbit/long'
DUR = int(os.environ.get('DUR', 660))
OVR = {'duration': DUR,
       'orbit': {'deg_s': 0.9, 'alt': 1200, 'el': 38, 'zoom_in': 3.0, 'zoom_out': 3.0, 'hold_min': 2.0, 'terrain_z': True}}
# citta' dell'anno: [anno, x, y, quota]  (metri, origine = city.lat0/lon0; nucleo murato a nord della Cattedrale, poi espansione a est)
CITY = [[1248, 30, 420, 760], [1500, 20, 480, 860], [1800, 60, 480, 1050], [1900, 80, 450, 1150], [1930, 150, 200, 1400],
        [1960, 300, 0, 1800], [1980, 900, 100, 2250], [2026, 1400, 200, 2500]]
PAN, PULL, VMAX = 0.8, 0.22, 260.0
# soggetto di ogni scheda (chiave = inizio del titolo): nome di monumento (= zoom) oppure (x, y) della zona; assente = citta' dell'anno
CARD = {
 'Ferdinand III takes': (-100, 150), 'The king dies': 'Real Alcázar',
 'A city on a great': (-400, -100, 1.0), 'The ships that': (-750, -100), '"It has not': (-90, 280), 'The skull over': (270, -60),
 '15,000 books': (-700, 650), 'The gardeners': (230, 1750), 'Cervantes': (-150, 350), 'Velázquez': (280, 700), 'Murillo': (250, -100),
 'Don Juan': (100, 100), 'A rich man': (-310, -190), 'Merchants from': (-200, -150), 'The Black Death': (0, 700), 'Kings on': (-60, -10), 'Yellow fever': (-100, 500), 'Two potters': 'Giralda', 'Figaro': (-60, -20), 'A poet': (-320, 1230), 'Carmen rolls': (170, -575),
 'The April Fair': (480, -650), 'Football on': (-600, -1750), 'Cruzcampo': (2450, 190), 'The bullfighter': (-1000, 0), '"Long live': (0, -700),
 'The world comes': (-1100, 3200), 'Marmalade': (-100, 200), 'Seven out': (1850, -200), 'Earthquake': 'Giralda', "Peter's palace": 'Real Alcázar',
 'A Christian crown': (-20, 0), '"They will think': (-60, -20), 'The Inquisition': (-900, -150), 'Gateway to the Americas': (-350, -300),
 'Magellan': (-500, -550), 'A new top': (-12, 0), 'The lagoon': (-110, 1330), 'The Great Plague': (100, 800),
 'Trade moves': (-500, -450), 'Royal Tobacco': (170, -575), 'Lisbon earthquake': (-180, -200), 'Torre del Oro': 'Torre del Oro',
 'The Maestranza': 'Maestranza Bullring', 'French occupation': (0, 300), 'Encarnación convent': (56, 762), 'A market square': 'Encarnación',
 'Church property': (-340, 330), 'Isabel II Bridge opens': 'Isabel II Bridge', 'Isabel II Bridge': (-880, 15), 'Plaza Nueva': (-340, 327),
 'Finishing the Maestranza': (-532, -29), 'Alfonso XIII Canal': (-150, -1400),
 'The Guadalquivir floods': (-850, -200), 'The river will move': (-1300, 300), 'Ibero-American': (488, -950),
 'Spanish Civil': (0, 300), 'Chapina is plugged': (-1250, 800), 'Los Remedios': (-750, -1100), 'Tamarguillo': (1100, 850),
 'Another flood': (-650, -600),  'Encarnación market': (56, 762), 'Expo bridges': (-200, 2100), 'The plug moves': (-500, 2800),
 'High-speed rail': 'Santa Justa station', 'Expo 92 opens': (-900, 1900),
 'Isla': (-1025, 2030), 'Metropol': 'Metropol Parasol', 'Torre Sevilla': (-1586, 552)}
# soste della story: soggetto della camera per quelle senza monumento, e fasi del monumento durante la sosta (lm_year)
# y0/y1 delle soste ritoccati perche' l'anno non torni indietro (la scheda successiva ha anno minore della fine sosta)
SOSTA = {'Seville under': {'y1': 1248.5},
         'The Great Mosque': {'y0': 1402.2, 'y1': 1433.0, 'lm_y0': 1402.0, 'lm_y1': 1519.5},
         'The Casa de': {'y1': 1503.0},
         'The Giralda': {'y1': 1558.0, 'lm_y0': 1557.9, 'lm_y1': 1568.1},
         'The walls': {'y0': 1868.1},
         'Plaza de España': {'y1': 1916.0, 'lm_y0': 1914.0, 'lm_y1': 1929.2},
         'The river is moved': {'y0': 1981.3, 'y1': 1983.0, 'dur': 9.0, 'target': 'xy:[-1500,900,1.6]'},
         'Expo 92': {'y0': 1992.3, 'y1': 1992.3, 'lm_y0': 1989.0, 'lm_y1': 1992.2},
         'Torre Sevilla': {'y0': 2015.0, 'y1': 2015.0, 'lm_y0': 2008.5, 'lm_y1': 2015.2}}
CARD_HOLD = {}
CARD_SHOT = {'A market square': 'top'}   # mercato basso fra le case: si vede solo dall'alto
CARD_LM = {'Torre del Oro': {'lm_y0': 1759.0, 'lm_y1': 1760.6}, 'The Maestranza': {'lm_y0': 1761.0, 'lm_y1': 1881.0}, 'Isabel II Bridge opens': {'lm_y0': 1845.0, 'lm_y1': 1852.1},
           'High-speed rail': {'lm_y0': 1989.0, 'lm_y1': 1991.4}, 'Centenario': {'lm_y0': 1989.0, 'lm_y1': 1991.9},
           'Metropol': {'lm_y0': 2006.8, 'lm_y1': 2011.4}, 'A market': {'lm_y0': 1819.9, 'lm_y1': 1820.6}}

EARLY = {'Maestranza Bullring': 1765.5, 'Plaza de España': 1919.5, 'Santa Justa station': 1990.4, 'Alamillo Bridge': 1990.6}

LEAD = {'Tamarguillo': 4.5, 'The river is moved': 4.0}

def pick(table, title):
    k = max((k for k in table if title.startswith(k)), key=len, default=None); return table.get(k)

def story():
    st = load_story('sevilla')
    st['regia'].update(copy.deepcopy(OVR)); st['regia'].pop('drone', None); st['regia'].pop('max_duration', None)
    for c in st['montaggio']['cards']:
        c['shot'] = pick(CARD_SHOT, c['title']) or c.get('shot', 'medium')
        c['hold_s'] = pick(CARD_HOLD, c['title']) or c.get('hold_s')
        v = pick(CARD, c['title'])
        if v is not None: c['target'] = v if isinstance(v, str) else f'xy:[{v[0]},{v[1]},{v[2] if len(v) > 2 else 1}]'   # per le zone il 3o valore e' il moltiplicatore di quota
        c.update(pick(CARD_LM, c['title']) or {})
    for s in st['regia']['soste']: s.update(pick(SOSTA, s['caption']) or {})
    return st

def t_path(res, D):
    """[[t, x, y, quota]] ogni 0,5 s: citta' dell'anno, spostata sul soggetto della scheda/sosta; lisciata (media mobile 7 s)."""
    sc = res['sched']; Y = np.array(sc['years'], float)
    win = []   # (inizio con anticipo LEAD, fine, bersaglio): la media mobile ritarda il centro di ~5 s
    for t0, t1, s in res['soste_t']:
        c = s.get('_c') or {}; spec = s.get('target') or c.get('target')
        win.append((t0 - (pick(LEAD, s.get('caption') or c.get('title') or '') or 2.0), t1, D.target(spec) if spec else None))
    ts = np.arange(0, DUR + 0.01, 0.5); P = []
    for t in ts:
        y = float(np.interp(t, Y[:, 0], Y[:, 1]))
        x, yy, alt = (float(np.interp(y, [c[0] for c in CITY], [c[i] for c in CITY])) for i in (1, 2, 3))
        act = [g for a, b, g in win if a <= t <= b - 0.5]
        g = act[-1] if act else None
        if g is not None:
            x += (g['x'] - x) * PAN; yy += (g['y'] - yy) * PAN; alt *= (1 - PULL) * (g['R'] if g.get('kind') == 'area' and g['R'] < 10 else 1.0)
        P.append([x, yy, alt])
    P = np.array(P)
    for _ in range(2):   # tetto di velocita' del centro (VMAX m/s), avanti e indietro
        for rng in (range(1, len(P)), range(len(P) - 2, -1, -1)):
            for i in rng:
                j = i - 1 if rng.step > 0 else i + 1; v = P[i, :2] - P[j, :2]; L = float(np.hypot(*v))
                if L > VMAX * 0.5: P[i, :2] = P[j, :2] + v * (VMAX * 0.5 / L)
    for n in (13, 9):   # due medie mobili: niente scatti
        pad = np.pad(P, ((n // 2, n // 2), (0, 0)), 'edge'); P = np.stack([np.convolve(pad[:, i], np.ones(n) / n, 'valid') for i in range(3)], 1)
    return [[round(float(t), 2), round(float(p[0]), 1), round(float(p[1]), 1), round(float(p[2]), 1)] for t, p in zip(ts, P)]

st = story(); D = RK.Data(st, DATA)
r1 = RK.run(copy.deepcopy(st), data_dir=DATA, out_dir=OUT, write=False, quiet=True)
st['regia']['orbit']['t_path'] = t_path(r1, D)
os.makedirs(OUT, exist_ok=True)
r = RK.run(st, data_dir=DATA, out_dir=OUT, regia_dir='cities/sevilla/orbit', write=True, quiet=True)
RM = json.load(open('cities/sevilla/models/real_models.json'))   # modelli Sketchfab CC BY (cities/sevilla/MODELLI_SKETCHFAB.md)
s_ = json.load(open(f'{OUT}/schedule_sevilla.json')); s_['real_models'] = RM
s_['lm_recap'] = True   # nel recap i monumenti rinascono con la citta'
s_['duration_auto'] = True   # sfx_kit: playlist A>B>A (la musica e' piu' corta del video)
# monumento visibile gia' durante l'avvicinamento (niente campo vuoto): la sua fase parte con lo zoom, da uno stato gia' riconoscibile
for l in s_['lm_year']:
    if l[2] in EARLY:
        l[0] = round(l[0] - 2.6, 2); l[3] = EARLY[l[2]]
# la moschea scompare insieme alla crescita della Cattedrale (l'anno della citta' e' fermo): stesse fasi lm_year
s_['lm_year'] += [[l[0], l[1], 'Great Mosque', l[3], l[4]] for l in s_['lm_year'] if l[2] == 'Cathedral']
json.dump(s_, open(f'{OUT}/schedule_long.json', 'w')); os.remove(f'{OUT}/schedule_sevilla.json')
R0 = s_['end_plan']['recap'][0]   # il recap rifa' tutti gli anni in 20 s: sempre fotogrammi veri
for step, name in ((4, 'piano'), (6, 'piano_step6')):
    subprocess.run([sys.executable, 'tools/render_sparse.py', 'plan', f'{OUT}/schedule_long.json', f'{OUT}/{name}.json', '--step', str(step), '--full', '0:20', f'{int(R0) - 1}:{DUR}'], check=True)
print('avvisi:', r['warnings']); print('zoom', len(r['sched']['zoom_t']), 'lm_year', [l[2] for l in r['sched']['lm_year']])
