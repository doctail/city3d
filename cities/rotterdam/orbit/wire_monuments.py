"""Collega i 14 modelli profile_stack (tools/rotterdam_profiles.py) alla story di Rotterdam. Idempotente.
Uso (radice repo): python3 cities/rotterdam/orbit/wire_monuments.py
at/phases/conf/water_ok dal JSON del modello; sosta (y0,y1,lm_y0,lm_y1) allineate alle fasi del modello."""
import json
P = 'cities/rotterdam/story.json'; st = json.load(open(P))
W = {'Stadhuis': 'stadhuis', 'Laurenskerk': 'laurenskerk', 'Witte Huis': 'witte_huis', 'Hotel New York': 'hotelnewyork', 'Van Nelle': 'vannelle',
     'De Hef': 'hef', 'Euromast': 'euromast', 'Cube Houses': 'kubuswoningen', 'Erasmus Bridge': 'erasmusbrug', 'Rotterdam Centraal': 'centraal',
     'Maastoren': 'maastoren', 'De Rotterdam': 'derotterdam', 'Markthal': 'markthal', 'Delfshaven Old Church': 'delfshaven'}
COL = {'stadhuis': '#d8d0bc', 'laurenskerk': '#b9a98c', 'witte_huis': '#ece8dc', 'hotelnewyork': '#b88a6a', 'vannelle': '#e6e6e0', 'hef': '#6b7078',
       'euromast': '#e9e9e4', 'kubuswoningen': '#d6b84a', 'erasmusbrug': '#e8e8ea', 'centraal': '#c9ced2', 'maastoren': '#7d94ab',
       'derotterdam': '#9aa4ae', 'markthal': '#8f9a8a', 'delfshaven': '#a88f70'}
FAC = {'stadhuis': 'stone', 'laurenskerk': 'stone', 'witte_huis': 'stone', 'hotelnewyork': 'stone', 'delfshaven': 'stone', 'hef': 'deco'}
by = {l['name']: l for l in st['landmarks']}
if 'Delfshaven Old Church' not in by:
    st['landmarks'].append({'name': 'Delfshaven Old Church', 'kind': 'profile_stack', 'footprint': 'auto', 'label': True, 'src': ['W16'], 'conf': 'low', 'tag': '[Guessing]'})
    by = {l['name']: l for l in st['landmarks']}
for name, f in W.items():
    d = json.load(open(f'cities/rotterdam/models/{f}.json')); l = by[name]
    note = (l.get('params') or {}).get('note')
    l['kind'] = 'profile_stack'; l['at'] = d['at']; l['phases'] = d['phases']; l['conf'] = d['conf']
    l['footprint'] = 'none' if d.get('water_ok') else 'auto'
    if d.get('water_ok'): l['water_ok'] = True; l['clear'] = False
    pr = {'c': COL[f], 'facade': FAC.get(f, 'glass'), 'cornice': False, 'crown_z': 999.0, 'steel_z': 999.0, 'file': f'cities/rotterdam/models/{f}.json'}
    if note: pr['note'] = note
    l['params'] = pr
    l['note'] = (l.get('note') or '').split(' | v2:')[0] + ' | v2: modello profile_stack tools/rotterdam_profiles.py'
# soste con monumento: finestra = fasi del modello (lm_y0/lm_y1 = fasi), y1 non oltre la sosta successiva
SO = {'Laurenskerk': (1449, 1525), 'Stadhuis': (1914, 1920.5), 'De Hef': (1925, 1927.6), 'Van Nelle': (1927.6, 1931), 'Euromast': (1958.5, 1960.4),
      'Cube Houses': (1982, 1984.8), 'Erasmus Bridge': (1990, 1996.5), 'Maastoren': (2006.8, 2009.4), 'Markthal': (2009.5, 2014.5)}
LM = {'Van Nelle': (1926, 1931), 'Maastoren': (2006.8, 2009.8)}
for s in st['regia']['soste']:
    t = s['target']
    if t in SO:
        s['y0'], s['y1'] = SO[t]
        s['lm_y0'], s['lm_y1'] = LM.get(t, SO[t])
json.dump(st, open(P, 'w'), ensure_ascii=False, indent=1)
print('ok', sum(1 for l in st['landmarks'] if l['kind'] == 'profile_stack'))
# schede (montaggio.cards) con monumento: finestra di crescita = fasi del modello; anno scheda = fine costruzione
CD = {'The White House': (1898.6, 1897, 1898.6), 'Hotel New York': (1903.5, 1901, 1903.5), 'De Rotterdam': (2013.9, 2009.5, 2013.4), 'A new Centraal': (2014.9, 2006.5, 2014.2)}
for c in st['montaggio']['cards']:
    if c['title'] in CD: c['y'], c['lm_y0'], c['lm_y1'] = CD[c['title']]
json.dump(st, open(P, 'w'), ensure_ascii=False, indent=1)
# bersagli area delle schede/soste antiche riportati dove i DATI hanno edifici (nucleo hist a 51.9215,4.4878; misurato 18/12/2026)
RT = {(51.9215, 4.4770): (51.9215, 4.4878), (51.9212, 4.4785): (51.9214, 4.4880), (51.92, 4.478): (51.9214, 4.4872), (51.925, 4.464): (51.9222, 4.4847),
      (51.917, 4.485): (51.9205, 4.4830), (51.915, 4.486): (51.9195, 4.4880), (51.904, 4.504): (51.9100, 4.4950)}
for c in st['montaggio']['cards'] + st['regia']['soste']:
    t_ = c.get('target') or ''
    if t_.startswith('area:'):
        a = json.loads(t_[5:])
        if (a[0], a[1]) in RT: c['target'] = 'area:[%s,%s,%s]' % (*RT[(a[0], a[1])], a[2])
json.dump(st, open(P, 'w'), ensure_ascii=False, indent=1)
for c in st['montaggio']['cards']:
    if c['title'] == 'A busy river port': c['target'] = 'area:[51.9195,4.488,500]'
json.dump(st, open(P, 'w'), ensure_ascii=False, indent=1)
# APERTURA (18/12/2026, priorita' proprietario: niente momenti vuoti/lenti all'inizio): si parte dal 1340 (118 edifici in quadro, 295 vivi) invece del 1300 (6 edifici):
# tolte sosta diga 1300-1340 e schede 1300.4/1307; il capitolo e il titolo partono dal 1340 come il vecchio video.
st['regia']['open']['rewind_to'] = 1340
st['regia']['soste'] = [s for s in st['regia']['soste'] if not (s['y0'] == 1300 and s['y1'] > 1340)]
st['montaggio']['cards'] = [c for c in st['montaggio']['cards'] if c['title'] not in ('A dam on the Rotte', 'A small harbor town')]
for c in st['montaggio']['cards']:
    if c['title'] == 'City rights': c['title'] = 'A dam on the Rotte: city rights'; c['lines'] = ['Count William IV grants city rights in 1340.']
    if c['title'] == 'Delfshaven harbor': c['y'] = 1425.0; c['lines'] = ['A harbor dug in 1389 on the Maas serves Delft.']
for ch in st['montaggio']['chapters']:
    if ch['y'] == 1300: ch['y'] = 1340
st['city']['title'] = st['city']['title'].replace('1300-NOW', '1340-NOW')
st['montaggio']['title'] = ['ROTTERDAM', '1340 TO NOW']
st['montaggio']['open'] = [x.replace('726 YEARS', '686 YEARS') for x in st['montaggio']['open']]
json.dump(st, open(P, 'w'), ensure_ascii=False, indent=1)
st['regia']['open']['story_lead'] = 0.8   # la prima scheda (1340) entra appena finito il rewind: nessun anno fermo a vuoto
for c in st['montaggio']['cards']:
    if 1340 <= c['y'] < 1440 and c.get('hold_s', 0) < 6.0: c['hold_s'] = 6.0
json.dump(st, open(P, 'w'), ensure_ascii=False, indent=1)
for s in st['regia']['soste']:   # Laurenskerk: la sosta non deve coprire le schede 1466-1500 (anno che tornava indietro): finestra citta' stretta, crescita lunga in lm_y0/lm_y1
    if s['target'] == 'Laurenskerk': s['y0'], s['y1'] = 1449, 1450
json.dump(st, open(P, 'w'), ensure_ascii=False, indent=1)
for c in st['montaggio']['cards']:
    if c['title'] == 'Kop van Zuid' and c['y'] == 1990.0: c['y'] = 1989.5
    if c['title'].startswith('A city of 651'): c['y'] = 2019.8
# anno monotono: nessuna sosta copre le schede/soste che la seguono (altrimenti l'anno torna indietro dopo la sosta, es. porto 1962-2004 poi scheda 1962.5)
ys = sorted([c['y'] for c in st['montaggio']['cards']] + [s['y0'] for s in st['regia']['soste']])
for s in st['regia']['soste']:
    nxt = min([y for y in ys if y > s['y0'] + 0.05] or [9999])
    if s['y1'] > nxt - 0.1: s['y1'] = round(max(s['y0'] + 0.3, nxt - 0.1), 2)
json.dump(st, open(P, 'w'), ensure_ascii=False, indent=1)
for c in st['montaggio']['cards']:   # schede generiche [Guessing] (nessun anno nel testo): spostate per chiudere buchi >10 s
    if c['title'] == 'Moats and gates': c['y'] = 1395.0
    if c['title'] == 'Shipyards': c['y'] = 1762.0
    if c['title'] == 'Wine and grain': c['y'] = 1700.0
    if c['title'] == 'The Maas keeps silting': c['y'] = 1730.0
json.dump(st, open(P, 'w'), ensure_ascii=False, indent=1)
st['city']['start_year'] = 1340   # l'apertura parte dal 1340 (vedi sopra); i dati restano completi dal 1299
json.dump(st, open(P, 'w'), ensure_ascii=False, indent=1)
# REGIA APERTURA v2 (22/12/2026, ordine del proprietario: nessun momento vuoto o lento, primi 30-60 s veloci): schede 1340-1500 da 3.5-4 s, anno che scorre piu' veloce
# fra le schede (early.rate_mul) e piano fra una scheda e l'altra (early.creep), Laurenskerk 9.5 s; scheda [Guessing] 'Moats and gates' tolta (nessuna fonte datata);
# 'Delfshaven harbor' spostata al 1560: nel 1425 Delfshaven ha 19 edifici nei dati (<60 in quadro), nel 1560 507 entro 500 m (il testo resta "dug in 1389").
st['montaggio']['cards'] = [c for c in st['montaggio']['cards'] if c['title'] != 'Moats and gates']
for c in st['montaggio']['cards']:
    if c['title'] == 'Delfshaven harbor': c['y'] = 1560.0; c.pop('hold_s', None)
    elif 1340 <= c['y'] < 1500.5: c['hold_s'] = 4.0 if c['y'] < 1400 else 3.5
    elif 1500.5 <= c['y'] < 1700: c['hold_s'] = 4.0
for s in st['regia']['soste']:
    if s['target'] == 'Laurenskerk': s['dur'] = 9.5
st['regia']['early'] = {'until_year': 1700, 'rate_mul': 3.0, 'creep': 1.5}
json.dump(st, open(P, 'w'), ensure_ascii=False, indent=1)
# bersagli delle schede 1351-1500 portati sul centro di dove nascono gli edifici (misurato su hist.json, centro e raggio del 4-96 percentile), cosi' il pan della camera
# (early.pan 0.85) non sposta il borgo fuori quadro con la quota stretta dell'apertura (orbit.alt_path)
import math as _m
_KX = _m.cos(_m.radians(51.9221)) * 111320
_ll = lambda x, y: (round(51.9221 + y / 110540, 4), round(4.4795 + x / _KX, 4))
RETG = {'A canal to Delft': (480, -45, 400), 'Markets by the Rotte': (420, -35, 350), 'Burgundian rule': (296, 0, 450), 'Erasmus is born': (265, 20, 400),
        'Habsburg Netherlands': (241, 33, 450)}
for c in st['montaggio']['cards']:
    if c['title'] in RETG:
        x_, y_, r_ = RETG[c['title']]; la_, lo_ = _ll(x_, y_); c['target'] = 'area:[%s,%s,%s]' % (la_, lo_, r_)
json.dump(st, open(P, 'w'), ensure_ascii=False, indent=1)
for s in st['regia']['soste']:   # anno mai indietro: la sosta del 14 maggio 1940 finiva a 1940.5, la scheda 'Homes and churches lost' e' a 1940.45
    if s['caption'].startswith('May 14, 1940'): s['y1'] = 1940.4
json.dump(st, open(P, 'w'), ensure_ascii=False, indent=1)
