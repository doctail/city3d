"""Madrid Long 'camera alta rotante' (Timelapse Cities): genera lo schedule con regia.camera=orbit_high.
Uso (radice repo, dopo `python -m kit build madrid`): PYTHONPATH=. python cities/madrid/orbit/make_orbit.py [data_dir] [out_dir]
La storia (cities/madrid/story.json) NON viene modificata: camera, bersagli e zoom stanno qui. Origine (0,0) = Puerta del Sol."""
import json, sys, math, os
from kit import regia_kit as RK
LAT0, LON0 = 40.4169, -3.7035
KX, KY = math.cos(math.radians(LAT0)) * 111320, 110540
def xy(x, y): return [x, y]
# centro del giro (m): Mayrit -> villa cristiana -> Madrid degli Asburgo -> Ensanche -> citta' attuale (mediane misurate sugli edifici vivi)
CP = [[860, -900, 20], [1085, -880, 0], [1150, -700, -90], [1200, -550, -130], [1480, -340, -190], [1570, -300, -150], [1625, -100, -60], [1700, 30, -60],
      [1860, 40, -30], [1880, 250, 300], [1900, 500, 600], [1940, 570, 700], [1960, 650, 650], [2000, 700, 700], [2026, 800, 900]]
# quota (m) che cresce con la citta'
AP = [[860, 370], [929, 450], [1031, 540], [1085, 600], [1150, 700], [1200, 900], [1480, 1000], [1625, 1200], [1700, 1600], [1860, 1700], [1900, 2300], [1940, 2500], [1960, 2700], [2026, 2900]]
DUR = 600
OVR = {'camera': 'orbit_high', 'duration': DUR, 'orbit': {'deg_s': 0.9, 'alt': 1400, 'el': 38, 'zoom_in': 3.0, 'zoom_out': 3.0, 'hold_min': 2.0, 'c_path': CP, 'alt_path': AP,
       'alt_pull': True, 'd_keys': [[0, 1.0], [10, 1.0], [20, 0.55], [28, 1.6], [34, 0.55], [42, 1.6], [50, 0.55], [60, 1.4], [72, 1.0], [272, 1.0], [279, 0.78], [286, 1.0], [600, 1.0]], 'spin': {'until_t': 240, 'deg_s': 2.8, 'ramp': 12}, 'terrain_z': True, 'dem': True, 'early': {'until_t': DUR, 'deg_s': 0.9, 'pan': 0.8, 'pull': 0.2}}}
st = json.load(open('cities/madrid/story.json'))
st['regia'].update(OVR)
for k in ('drone', 'max_duration', 'lens'): st['regia'].pop(k, None)
st['regia']['rmax'] = 40.0
st['regia']['early'] = {'until_year': 1520, 'hold_scale': 0.75, 'hold_min': 3.8}   # secoli antichi: schede piu' brevi (il borgo cambia poco)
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
sosta(860.0, target=MAYRIT, dur=6.0)
sosta(1561.0, target=ALC)
sosta(1085.0, target=MAYRIT)
sosta(1617.0, target=PM, dur=9.0, orbit_d=420.0, orbit_el=42.0)
sosta(1734.9, target=ALC, dur=9.0, orbit_d=520.0, orbit_el=34.0)
sosta(1750.0, y0=1755.3, y1=1755.3, target='Royal Palace', lm_y0=1738.0, lm_y1=1755.0, dur=14.0, orbit_d=400.0, orbit_el=36.0, orbit_az=180.0)
sosta(1817.0, y0=1820.0, y1=1820.0, target='Museo del Prado', lm_y0=1785.0, lm_y1=1819.85, dur=11.0)
sosta(1953.5, y0=1958.0, y1=1958.0, target='Torre de Madrid', lm_y0=1954.0, lm_y1=1957.79, dur=11.0)
sosta(2006.8, y0=2009.6, y1=2009.6, target='Cuatro Torres: Torre Emperador', lm_y0=2004.0, lm_y1=2009.9, dur=12.0, shot='wide')
sosta(1871.0, target=area(40.4225, -3.6950, 1200))
# --- schede: bersaglio (e zoom con crescita per i monumenti)
card('Mayrit rises on the ridge', MAYRIT); card('The Caliphate of Córdoba', MAYRIT); card('The caliphate breaks apart', MAYRIT)
card('Madrid passes to Castile', MAYRIT); card('A suburb beyond the wall', VILLA); card('A wall still unfinished', VILLA)
card('A wall for the suburbs', ARRAB); card('The Cortes meet in Madrid', VILLA); card('A foreign lord', VILLA); card('A royal mint', ARRAB); card('A town of 5,000', ARRAB); card('The Comuneros rise', ARRAB)
card('The court settles in Madrid', ALC); card('A wall for taxes and health', ARRAB); card('Puente de Segovia', 'Puente de Segovia', (1582.0, 1584.0), shot='wide', hold_s=12.0, orbit_d=330.0, orbit_el=17.0, orbit_az=262.0)
card('Nearly 100,000 people', ARRAB); card('The court leaves for Valladolid', ALC); card('Plaza Mayor is finished', PM); card("Philip IV's wall", area(40.4190, -3.7000, 1100))
card('Fire in the Plaza Mayor', PM); card('The Buen Retiro', area(40.4155, -3.6945, 500)); card('The Bourbons arrive', ALC); card('Puente de Toledo', 'Puente de Toledo', (1719.0, 1732.0), shot='wide', hold_s=12.0, orbit_d=330.0, orbit_el=17.0, orbit_az=205.0)
card('The Alcázar burns', ALC); card('A new palace', ALC); card('The Royal Palace is done', ALC); card('The Esquilache riots', SOL)
card('The Puerta de Alcalá', area(40.4200, -3.6887, 250)); card('A building by Villanueva', area(40.41382, -3.69222, 250)); card('The Plaza Mayor burns again', PM)
card('The Second of May', SOL); card('The French are driven out', SOL); card('The Prado opens', area(40.41382, -3.69222, 250)); card('Convents are confiscated', area(40.4160, -3.7040, 700))
card('The Teatro Real opens', 'Teatro Real', (1818.31, 1850.88)); card('The first railway station', 'Atocha Station', (1850.5, 1851.11), orbit_d=420.0, orbit_el=24.0, orbit_az=140.0)
card('Water from the Lozoya', area(40.4240, -3.7065, 500)); card('The Ensanche plan', area(40.4225, -3.6950, 1200)); card('Puerta del Sol rebuilt', SOL); card('Walls down, Retiro open', RET)
card('The first trams', SOL); card("Almudena's first stone", area(40.41569, -3.71436, 200)); card('Atocha is rebuilt', area(40.40608, -3.6905, 300))
card('Over half a million', area(40.4230, -3.6950, 1600)); card('The Gran Vía begins', area(40.4195, -3.7010, 420)); card('The Metropolis Building', 'Metropolis Building', (1907.0, 1911.5), shot='close')
card('Cibeles Palace opens', 'Cibeles Palace', (1907.0, 1919.2)); card('The first Metro line', SOL); card('The Gran Vía is complete', area(40.4205, -3.7060, 420))
card('The Second Republic', SOL); card('The coup fails in Madrid', FRONT); card('The first air raid', SOL); card('The siege begins', FRONT); card('Madrid falls', SOL)
card('The Bernabéu opens', 'Santiago Bernabéu Stadium', (1945.45, 1947.95)); card('A much bigger city', area(40.4300, -3.6900, 3000)); card('Edificio España', 'Edificio España', (1948.0, 1953.8))
card('The Torre de Madrid', area(40.42447, -3.71238, 300)); card('The M-30 ring road', area(40.4230, -3.6650, 3000)); card('Franco dies', SOL); card('A new constitution', SOL)
card("Atocha's new terminal", area(40.40608, -3.6905, 300)); card('Almudena is consecrated', 'Almudena Cathedral', (1950.0, 1993.45), orbit_d=380.0, orbit_el=27.0, orbit_az=300.0); card('The Teatro Real reborn', area(40.41823, -3.71054, 250))
card('March 11, 2004', area(40.40608, -3.6905, 400)); card('The towers rise', area(40.4745, -3.6875, 500)); card("Spain's tallest tower", area(40.4745, -3.6875, 500))
card('A hub under Sol', SOL); card('The M-30 goes underground', area(40.4000, -3.7150, 1500)); card('A city of 3.4 million', area(40.4230, -3.6950, 4000))
# anno sempre crescente: una sosta finisce prima della voce successiva
ys = sorted([float(c['y']) for c in C] + [float(s['y0']) for s in S])
for s in S:   # la sosta viene PRIMA delle schede con lo stesso anno: y1 non supera mai l'anno della voce seguente
    nx = min([float(c['y']) for c in C if c['y'] >= s['y0'] - 1e-6] + [o['y0'] for o in S if o['y0'] > s['y0'] + 1e-6] + [2026.0])
    s['y1'] = round(max(s['y0'], min(float(s.get('y1', s['y0'])), nx - 0.001)), 3)

dd = sys.argv[1] if len(sys.argv) > 1 else 'data_madrid'
od = sys.argv[2] if len(sys.argv) > 2 else 'cities/madrid/orbit/long'
os.makedirs(od, exist_ok=True)
RK.run(st, data_dir=dd, out_dir=od, regia_dir=od, write=True, quiet=True)
p = os.path.join(od, 'schedule_madrid.json')
s = json.load(open(p))
# margine di crescita +25% (le parti hanno una durata propria di crescita); le altre tre torri crescono insieme alla Emperador
s['lm_year'] = [[a, b, n, y0, round(y1 + 0.25 * (y1 - y0), 3)] for a, b, n, y0, y1 in s['lm_year']]
s['lm_year'] += [[a, b, m, y0, y1] for a, b, n, y0, y1 in s['lm_year'] if n == 'Cuatro Torres: Torre Emperador' for m in ('Cuatro Torres: Torre de Cristal', 'Cuatro Torres: Torre Cepsa', 'Cuatro Torres: Torre PwC')]
s['lm_wait'] = True
s['qa_targets'] = {c['title']: c.get('target') for c in C}   # per qa_regia.py
json.dump(s, open(p, 'w'))
os.replace(p, os.path.join(od, 'schedule_long.json'))
print('schedule', od, 'durata', s['duration'], 'lm_year', len(s['lm_year']))
