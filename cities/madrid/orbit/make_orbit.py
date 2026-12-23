"""Madrid Long 'camera alta rotante' (Timelapse Cities): genera lo schedule con regia.camera=orbit_high.
Uso (radice repo, dopo `python -m kit build madrid`): PYTHONPATH=. python cities/madrid/orbit/make_orbit.py [data_dir] [out_dir]
La storia (cities/madrid/story.json) NON viene modificata: camera, bersagli e zoom stanno qui. Origine (0,0) = Puerta del Sol."""
import json, sys, math, os
from kit import regia_kit as RK
LAT0, LON0 = 40.4169, -3.7035
KX, KY = math.cos(math.radians(LAT0)) * 111320, 110540
def xy(x, y): return [x, y]
# centro del giro (m): Mayrit -> villa cristiana -> Madrid degli Asburgo -> Ensanche -> citta' attuale (mediane misurate sugli edifici vivi)
CP = [[860, -900, 120], [890, -900, 60], [1085, -880, 0], [1150, -700, -90], [1200, -550, -130], [1480, -340, -190], [1570, -300, -150], [1625, -100, -60], [1700, 30, -60],
      [1860, 40, -30], [1880, 250, 300], [1900, 500, 600], [1940, 570, 700], [1960, 650, 650], [2000, 700, 700], [2026, 800, 900]]
# quota (m) che cresce con la citta'
AP = [[860, 370], [929, 450], [1031, 540], [1085, 600], [1150, 700], [1200, 900], [1480, 1000], [1625, 1200], [1700, 1600], [1860, 1700], [1900, 2300], [1940, 2500], [1960, 2700], [2026, 2900]]
DUR = 660
OVR = {'camera': 'orbit_high', 'duration': DUR, 'orbit': {'deg_s': 0.9, 'alt': 1400, 'el': 38, 'zoom_in': 3.0, 'zoom_out': 3.0, 'hold_min': 2.0, 'c_path': CP, 'alt_path': AP,
       'alt_pull': True, 'd_keys': [[0, 0.55], [8, 1.0], [16, 1.4], [27, 1.8], [37, 0.95], [47, 1.75], [57, 0.95], [68, 1.6], [79, 0.95], [90, 1.0], [272, 1.0], [279, 0.78], [286, 1.0], [660, 1.0]], 'spin': {'until_t': 240, 'deg_s': 3.8, 'ramp': 12}, 'terrain_z': True, 'dem': True, 'early': {'until_t': DUR, 'deg_s': 0.9, 'pan': 0.8, 'pull': 0.2}}}
st = json.load(open('cities/madrid/story.json'))
st['regia'].update(OVR)
for k in ('drone', 'max_duration', 'lens'): st['regia'].pop(k, None)
from kit.geo import apply_preset
st = apply_preset(st)
st['regia']['rmax'] = 40.0
st['regia']['early'] = {'until_year': 1520, 'hold_scale': 1.0, 'hold_min': 4.5, 'creep': 8.0}   # secoli antichi: schede piu' brevi (il borgo cambia poco)
S, C = st['regia']['soste'], st['montaggio']['cards']

def area(la, lo, r): return f'area:[{la},{lo},{r}]'
MAYRIT, VILLA, ARRAB = area(40.4170, -3.7143, 220), area(40.4152, -3.7118, 380), area(40.4150, -3.7075, 500)
ALC, PM, SOL, RET = area(40.4178, -3.7141, 250), area(40.41536, -3.70739, 160), area(40.4169, -3.7035, 250), area(40.4153, -3.6840, 800)
FRONT = area(40.4230, -3.7190, 900)

def sosta(at, **kw):
    for s in S:
        if abs(s["y0"] - at) < 0.01: s.update(kw); return
    raise SystemExit(f"sosta mancante: {at}")
def card(title, target, lm=None, **kw):
    for c in C:
        if c['title'] == title:
            c['target'] = target
            if lm: c['lm_y0'], c['lm_y1'] = lm; c.setdefault('hold_s', 11.0); c['hold_s'] = max(c['hold_s'], 11.0)
            c.update(kw); return
    raise SystemExit('scheda mancante: ' + title)

# --- soste: zoom sul monumento che cresce (anno della citta' fermo)
S[:] = [x for x in S if x['y0'] not in (860.0, 1085.0)]   # all'inizio niente soste lunghe: gancio, geografia e mura scorrono coi cartelli
sosta(1561.0, target=ALC)
sosta(1617.0, target=PM, dur=9.0, orbit_d=420.0, orbit_el=42.0)
sosta(1734.9, y0=1735.0, y1=1735.0, target=ALC, dur=11.0, orbit_d=430.0, orbit_el=34.0)   # anno dentro la finestra dell'incendio (1734.98-1735.02)
sosta(1750.0, y0=1755.3, y1=1755.3, target='Royal Palace', lm_y0=1738.0, lm_y1=1755.0, dur=14.0, orbit_d=400.0, orbit_el=36.0, orbit_az=180.0)
sosta(1817.0, y0=1820.0, y1=1820.0, target='Museo del Prado', lm_y0=1785.0, lm_y1=1819.85, dur=11.0)
sosta(1953.5, y0=1958.0, y1=1958.0, target='Torre de Madrid', lm_y0=1954.0, lm_y1=1957.79, dur=11.0)
sosta(2006.8, y0=2009.6, y1=2009.6, target='Cuatro Torres: Torre Emperador', lm_y0=2004.0, lm_y1=2009.9, dur=12.0, shot='wide', orbit_d=1150.0, orbit_el=20.0)
sosta(1871.0, target=area(40.4225, -3.6950, 1200))
# --- schede: bersaglio (e zoom con crescita per i monumenti)
card('One day, an empire', area(40.41806, -3.7142, 200)); card('Mayrit rises on the ridge', MAYRIT); card('The walls go up', MAYRIT); card("The Moor's field", area(40.4185, -3.7175, 300)); card('A wall still unfinished', VILLA); 
card('Madrid passes to Castile', MAYRIT); card('A suburb beyond the wall', VILLA); 
card('A wall for the suburbs', ARRAB); card('The Cortes meet in Madrid', VILLA); card('A foreign lord', VILLA); card('A town of 5,000', ARRAB); card('The Comuneros rise', ARRAB)
card('The court settles in Madrid', ALC); card('Puente de Segovia', 'Puente de Segovia', (1582.0, 1584.0), shot='wide', hold_s=12.0, orbit_d=330.0, orbit_el=17.0, orbit_az=262.0)
card('Nearly 100,000 people', ARRAB); card('The court leaves for Valladolid', ALC); card('Plaza Mayor is finished', PM); card("Philip IV's wall", area(40.4190, -3.7000, 1100))
card('Fire in the Plaza Mayor', PM); card('The Buen Retiro', area(40.4155, -3.6945, 500)); card('The Bourbons arrive', ALC); card('Puente de Toledo', 'Puente de Toledo', (1719.0, 1732.0), shot='wide', hold_s=12.0, orbit_d=330.0, orbit_el=17.0, orbit_az=205.0)
card('The Alcázar burns', ALC, y=1735.0); card('A new palace', ALC); card('The Royal Palace is done', ALC); card('The Esquilache riots', SOL)
card('The Puerta de Alcalá', area(40.4200, -3.6887, 250)); 
card('The Second of May', SOL); card('The French are driven out', SOL); card('The Prado opens', area(40.41382, -3.69222, 250)); 
card('The Teatro Real opens', 'Teatro Real', (1818.31, 1850.88)); card('The first railway station', 'Atocha Station', (1850.5, 1851.11), orbit_d=420.0, orbit_el=24.0, orbit_az=140.0)
card('Water from the Lozoya', area(40.4240, -3.7065, 500)); card('The Ensanche plan', area(40.4225, -3.6950, 1200)); card('Puerta del Sol rebuilt', SOL); card('Walls down, Retiro open', RET)
card("Almudena's first stone", area(40.41569, -3.71436, 200)); card('Atocha is rebuilt', 'Atocha Iron Shed', (1891.0, 1892.0), orbit_d=400.0, orbit_el=27.0, orbit_az=140.0)
card('Over half a million', area(40.4230, -3.6950, 1600)); card('The Gran Vía begins', area(40.4195, -3.7010, 420)); card('The Metropolis Building', 'Metropolis Building', (1907.0, 1911.5), shot='close')
card('Cibeles Palace opens', 'Cibeles Palace', (1907.0, 1919.2), orbit_d=330.0, orbit_el=22.0, orbit_az=262.0); card('The first Metro line', SOL); 
card('The Second Republic', SOL); card('The coup fails in Madrid', FRONT); card('The first air raid', SOL); card('The siege begins', FRONT); card('Madrid falls', SOL)
card('The Bernabéu opens', 'Santiago Bernabéu Stadium', (1945.45, 1947.95)); card('A much bigger city', area(40.4300, -3.6900, 3000)); card('Edificio España', 'Edificio España', (1948.0, 1953.8))
card('The Torre de Madrid', area(40.42447, -3.71238, 300)); card('The M-30 ring road', area(40.4230, -3.6650, 3000)); card('Franco dies', SOL); card('A new constitution', SOL)
card("Atocha's new terminal", area(40.40608, -3.6905, 300)); card('Almudena is consecrated', 'Almudena Cathedral', (1950.0, 1993.45), orbit_d=380.0, orbit_el=27.0, orbit_az=300.0); card('The Teatro Real reborn', area(40.41823, -3.71054, 250))
card('March 11, 2004', area(40.40608, -3.6905, 400)); card("Spain's tallest tower", area(40.4630, -3.6875, 500))
card('The M-30 goes underground', area(40.4000, -3.7150, 1500)); card('A city of 3.4 million', area(40.4230, -3.6950, 4000))
card('A ridge above a small river', MAYRIT); card('Named for water', MAYRIT); card('The Virgin in the wall', area(40.4155, -3.7140, 250)); card("Why locals are 'cats'", VILLA)
card('Isidore the farmer', VILLA); card('A bear for a symbol', VILLA); card('The woman on the roof', area(40.4180, -3.7022, 250)); card('Where Cervantes rests', area(40.4139, -3.6975, 250))
card('A farmer becomes a saint', PM); card('Las Meninas', ALC); card('The oldest restaurant', PM); card('Saving a masterpiece', ALC); card('The trail of the Rastro', area(40.4090, -3.7075, 350))
card("'From Madrid to heaven'", ARRAB); card('Goya paints a picnic', area(40.4110, -3.7180, 700)); card('The Third of May', SOL); card('Chotis in the meadow', area(40.4020, -3.7170, 500))
card('Churros past midnight', area(40.4169, -3.7069, 200)); card('A mouse with an address', area(40.4175, -3.7068, 200)); card('Twelve grapes at midnight', SOL)
card('Real Madrid is born', area(40.4200, -3.6800, 700)); card('And Atlético', area(40.4150, -3.6800, 900)); card("'They shall not pass'", SOL); card('La Movida', area(40.4265, -3.7040, 450)); card('Two fountains, two clubs', area(40.4173, -3.6932, 350))
# anno sempre crescente: una sosta finisce prima della voce successiva
ys = sorted([float(c['y']) for c in C] + [float(s['y0']) for s in S])
for s in S:   # la sosta viene PRIMA delle schede con lo stesso anno: y1 non supera mai l'anno della voce seguente
    nx = min([float(c['y']) for c in C if c['y'] >= s['y0'] - 1e-6] + [o['y0'] for o in S if o['y0'] > s['y0'] + 1e-6] + [2026.0])
    s['y1'] = round(max(s['y0'], min(float(s.get('y1', s['y0'])), nx - 0.001)), 3)

dd = sys.argv[1] if len(sys.argv) > 1 else 'data_madrid'
od = sys.argv[2] if len(sys.argv) > 2 else 'cities/madrid/orbit/long'
os.makedirs(od, exist_ok=True)
from kit import view_gate as VG
VG.fix_recap = lambda *a_, **k_: None   # Madrid: il recap parte fermo sul forte e poi si allarga con la citta' (il punto fisso del kit la lasciava fuori quadro)
RK.run(st, data_dir=dd, out_dir=od, regia_dir=od, write=True, quiet=False)
p = os.path.join(od, 'schedule_madrid.json')
s = json.load(open(p))
# margine di crescita +25% (le parti hanno una durata propria di crescita); le altre tre torri crescono insieme alla Emperador
s['lm_year'] = [[a, b, n, y0, round(y1 + 0.25 * (y1 - y0), 3)] for a, b, n, y0, y1 in s['lm_year']]
s['lm_year'] += [[a, b, m, y0, y1] for a, b, n, y0, y1 in s['lm_year'] if n == 'Cuatro Torres: Torre Emperador' for m in ('Cuatro Torres: Torre de Cristal', 'Cuatro Torres: Torre Cepsa', 'Cuatro Torres: Torre PwC')]
s['lm_wait'] = True
for c in s['cards']:
    if c['title'] == 'One day, an empire': c['t_in'] = 0.2   # il gancio e' a schermo da subito
for t0, t1, y0, y1, cap in s['soste']:   # incendio dell'Alcazar: mentre le fiamme bruciano il castello crolla dall'alto e resta rudere (le parti hanno d fra 1734.98 e 1738)
    if cap.startswith('The Alcázar burns'): s['lm_year'] += [[round(t0, 2), round(t0 + 4.0, 2), 'Alcázar of Madrid', 1734.99, 1735.0], [round(t0 + 4.01, 2), round(t0 + 6.0, 2), 'Alcázar of Madrid', 1735.0, 1737.0]]   # 4 s di fiamme, poi il crollo DENTRO le fiamme (fino a 1736.9) e il rudere
for t0, t1, n in s['zoom_t']:   # Atocha 1892 e Cibeles: crescita finita presto, per vederli completi da vicino
    for w in s['lm_year']:
        if w[2] == n and n in ('Atocha Iron Shed', 'Cibeles Palace', 'Almudena Cathedral'): w[0], w[1] = round(t0 + 1.0, 2), round(t0 + 4.5, 2)
        if w[2] == n and n == 'Atocha Station': w[0], w[1], w[4] = round(t0 + 0.5, 2), round(t0 + 3.5, 2), 1856.0
for t0, t1, n in s['zoom_t']:   # ogni monumento finisce presto: resta finito e vicino per almeno 2 s prima che lo zoom si riapra
    for w in s['lm_year']:
        if w[2].startswith(n.split(':')[0]) and w[2] not in ('Alcázar of Madrid', 'Atocha Station', 'Atocha Iron Shed') and t0 - 0.1 <= w[0] <= t1: w[0], w[1] = round(t0 + 1.0, 2), round(min(t0 + 5.5, t1 - 5.0), 2)
for t0, t1, n in s['zoom_t']:   # 1892: la stazione bassa del 1851 sparisce mentre sale la tettoia di ferro
    if n == 'Atocha Iron Shed': s['lm_year'].append([round(t0 + 1.0, 2), round(t0 + 2.0, 2), 'Atocha Station', 1892.0, 1893.0])
for c in s['cards']:   # il cartello di un monumento entra quando la camera e' arrivata (lo zoom dura 3 s), non sulla veduta larga
    for t0, t1, n in s['zoom_t']:
        if abs(c['t_in'] - t0) < 0.6: c['t_in'] = round(c['t_in'] + 2.8, 2)
r0 = s['end_plan']['recap'][0]   # recap: punto di vista fisso da subito (la camera in transito inquadrava 3 s di soli campi)
pose = min(s['cam'], key=lambda k: abs(k[0] - (r0 + 4.0)))
s['cam'] = [[k[0], pose[1], pose[2], pose[3]] if r0 <= k[0] <= r0 + 4.0 else k for k in s['cam']]
# apertura (0-80 s): il borgo murato e' il soggetto, sempre intero; la camera gira e scopre il Manzanares. [t, x, y, distanza, inclinazione]
OPEN = [[0, -925, 130, 330, 27], [3, -922, 122, 345, 25], [6, -915, 100, 410, 21], [9, -910, 75, 490, 23], [12, -905, 65, 620, 28], [16, -905, 55, 780, 32], [27, -905, 45, 820, 35], [40, -920, 35, 850, 37], [44, -1070, 90, 1180, 38], [48, -1060, 75, 1220, 38], [53, -890, -50, 1180, 38],
        [58, -800, -130, 1700, 38], [64, -720, -160, 1850, 38], [71, -520, -200, 2150, 38], [80, -450, -200, 2350, 38]]
def _az(k): return math.degrees(math.atan2(k[1][0] - k[2][0], k[1][1] - k[2][1]))
k80 = min(s['cam'], key=lambda k: abs(k[0] - 80.0)); E80 = _az(k80) % 360
E80 += 360 * round((450 - E80) / 360)
RATE = (E80 - 130.0) / 75.0; A0 = 130.0 - 5.0 * RATE   # a 5 s si guarda a ovest (fiume), a 80 s si riprende l'orbita
def _interp(t, i): return next((a[i] + (b[i] - a[i]) * (t - a[0]) / (b[0] - a[0]) for a, b in zip(OPEN, OPEN[1:]) if a[0] <= t <= b[0]), OPEN[-1][i])
def _open(k):
    t = k[0]
    if t >= 98.0: return k
    u = min(max((t - 80.0) / 18.0, 0.0), 1.0); u = u * u * (3 - 2 * u)   # raccordo con l'orbita
    tx, ty, d, el = (_interp(min(t, 80.0), i) for i in (1, 2, 3, 4))
    v = [a - b for a, b in zip(k[1], k[2])]; d0 = math.sqrt(sum(x * x for x in v)); el0 = math.degrees(math.asin(v[2] / d0))
    da = (_az(k) - (A0 + RATE * t) + 180) % 360 - 180
    w = min(max((t - 6.0) / 16.0, 0.0), 1.0); az = math.radians(A0 + RATE * t - 40.0 * (1.0 - w * w * (3 - 2 * w)) + u * da)   # all'inizio guarda a ovest: il fiume in alto
    tx, ty, d, el = tx + u * (k[2][0] - tx), ty + u * (k[2][1] - ty), d + u * (d0 - d), math.radians(el + u * (el0 - el))
    tg = [round(tx, 1), round(ty, 1), k[2][2]]
    return [k[0], [round(tx + d * math.cos(el) * math.sin(az), 1), round(ty + d * math.cos(el) * math.cos(az), 1), round(tg[2] + d * math.sin(el), 1)], tg, k[3]]
s['cam'] = [_open(k) for k in s['cam']]
# 238-248 s e 287-302 s: l'anno avanza e l'orbita lenta sembrava ferma: un po' di giro in piu', riassorbito durante l'avvicinamento della sosta seguente
def _ss(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def _extra(k):
    g = sum(D * (_ss((k[0] - a) / (b - a)) - _ss((k[0] - c) / (d - c))) for D, a, b, c, d in ((18.0, 235.0, 249.0, 250.0, 254.0), (22.0, 284.0, 304.0, 306.0, 310.5)))
    if abs(g) < 1e-3: return k
    r = math.radians(g); vx, vy = k[1][0] - k[2][0], k[1][1] - k[2][1]
    return [k[0], [round(k[2][0] + vx * math.cos(r) + vy * math.sin(r), 1), round(k[2][1] - vx * math.sin(r) + vy * math.cos(r), 1), k[1][2]], k[2], k[3]]
s['cam'] = [_extra(k) for k in s['cam']]
# il cartello "finito" esce a palazzo gia' cresciuto (zoom 251-265 s), non sul cantiere
for c in s['cards']:
    if c['title'] == 'The Royal Palace is done': c['t_in'], c['t_out'] = 254.6, 261.6
s['qa_targets'] = {c['title']: c.get('target') for c in C}   # per qa_regia.py
json.dump(s, open(p, 'w'))
os.replace(p, os.path.join(od, 'schedule_long.json'))
print('schedule', od, 'durata', s['duration'], 'lm_year', len(s['lm_year']))
