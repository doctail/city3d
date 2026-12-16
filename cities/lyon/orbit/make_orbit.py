"""Lione Long 'camera alta rotante' (Timelapse Cities): genera lo schedule con regia.camera=orbit_high.
Uso (radice repo, dopo `python3 -m kit build lyon`): python3 cities/lyon/orbit/make_orbit.py [data_dir] [out_dir]
La storia live (cities/lyon/story.json) NON viene modificata: gli override (camera, c_path, nuove voci con monumento) stanno qui.
Coordinate c_path in metri locali (KX=cos(lat0)*111320, KY=110540, lat0=45.7676 lon0=4.8355): x est, y nord."""
import json, sys, math, copy
from kit import regia_kit as RK
LAT0, LON0 = 45.7676, 4.8355
KX, KY = math.cos(math.radians(LAT0)) * 111320, 110540
def loc(la, lo): return [round((lo - LON0) * KX), round((la - LAT0) * KY)]
# centro del giro: segue la citta' che cresce (Fourviere/Lugdunum -> Presqu'ile -> riva sinistra -> Part-Dieu)
CP = [[-43, *loc(45.7622, 4.8226)], [1180, *loc(45.7620, 4.8290)], [1500, *loc(45.7640, 4.8330)], [1800, *loc(45.7640, 4.8350)], [1828, *loc(45.7680, 4.8335)], [1836, *loc(45.7680, 4.8335)],
      [1850, *loc(45.7635, 4.8330)], [1872, *loc(45.7625, 4.8285)], [1892, *loc(45.7625, 4.8285)], [1915, *loc(45.7620, 4.8380)], [1944, *loc(45.7612, 4.8375)], [1960, *loc(45.7610, 4.8440)], [1977, *loc(45.7610, 4.8480)], [2026, *loc(45.7590, 4.8490)]]
OVR = {'camera': 'orbit_high', 'duration': 600, 'night_t': 550, 'orbit': {'deg_s': 0.9, 'alt': 1400, 'el': 38, 'zoom_in': 3.0, 'zoom_out': 3.0, 'hold_min': 2.0, 'dem': True, 'c_path': CP}}
# 16 dic (inizio piu' veloce, ordine del proprietario): opt-in kit. Prima dei 200 anni: cartelli/soste senza monumento piu' brevi, corse x2,5; nei primi 40 s giro piu' rapido e centro che scivola sul bersaglio di ogni scheda
OVR['orbit']['early'] = {'until_t': 40.0, 'deg_s': 2.0, 'pan': 0.8, 'pull': 0.3}
st = json.load(open('cities/lyon/story.json'))
st['regia'].update(OVR); st['regia'].pop('drone', None); st['regia'].pop('max_duration', None); st['regia'].pop('lens', None); st['regia']['early'] = {'until_year': 180, 'hold_scale': 0.8, 'hold_min': 4.2, 'rate_mul': 2.0, 'creep': 2.5}; st['regia']['rmax'] = 30.0   # tetto anni/s: con 8 la corsa 177-1107 da sola dura 116 s
# --- retarget: le voci con monumento fanno zoom (3 s dentro, sosta con anno fermo, 3 s fuori); i doppioni consecutivi sullo stesso monumento perdono il bersaglio
R, C = st['regia'], st['montaggio']['cards']
def soste(y0, tgt, **kw):
    for s in R['soste']:
        if abs(s['y0'] - y0) < 0.01: s['target'] = tgt; s.update(kw)
soste(1180, 'Saint-Jean Cathedral', lm_y0=1180, lm_y1=1476)
soste(1872, 'Basilica of Fourvière', shot='close'); soste(1972, 'Tour Part-Dieu'); soste(1856.41, 'area:[45.7655,4.8430,1000]')
R['soste'] = [s_ for s_ in R['soste'] if abs(s_['y0'] - 2014.4) > 0.01]   # 16 dic: la sosta Confluences e' ora la scheda stessa (zoom sul museo), niente scheda fuori quadro dopo lo zoom
for c in C:
    if c['title'] in ('Saint-Jean rises',): c['target'] = None
    if c['title'] in ('A council in Lyon', 'The basilica stands', 'A vow in stone'): c['target'] = 'area:[45.7620,4.8260,300]'
    if c['title'] in ('Under Fourvière',): c['target'] = 'area:[45.7600,4.8260,400]'   # tunnel ferroviario sotto la collina (era 2 km a sud, fuori inquadratura)
    if c['title'] in ('Where two rivers meet',): c.update(target='Musée des Confluences', lm_y0=2014.4, lm_y1=2014.97, shot='medium')
    if c['title'] in ('The emperor speaks',): c['target'] = 'area:[45.7622,4.8226,600]'   # Lugdunum/Fourviere: il centro del giro a 53 s (Croix-Rousse era al bordo)
    if c['title'] in ('The Rhône breaks out', 'The emperor visits'): c['target'] = 'area:[45.7655,4.8430,1000]'   # riva sinistra (Brotteaux ovest), non il bordo est
    if c['title'] in ('Lyon today',): c['target'] = None; c['hold_s'] = 9   # scheda sulla citta' intera: la camera la inquadra gia' (il bersaglio area 3,5 km era fuori quadro)
    if c['title'] in ('Lafayette reopens',): c['hold_s'] = 7; c['lines'] = ['The Pont Lafayette, its central arch destroyed in 1944, reopens in 1946.', 'Pont Pasteur, farther south, follows in 1952.']
C[:] = [c for c in C if c['title'] != 'Pont Pasteur reopens']   # 16 dic: il ponte (OSM way 173017494, 45.7334 N 4.8205 E, Confluence) e' vero ma a 3,8 km dal giro: mai in quadro. Il fatto passa nella scheda Lafayette (S6)
def card(y, title, lines, target, shot='medium', src=('S16',), conf='medium', hold_s=5, **kw):
    d = {'y': y, 'title': title, 'lines': list(lines), 'hold_s': hold_s, 'src': list(src), 'conf': conf, 'shot': shot, 'target': target}; d.update(kw); C.append(d)
card(1107, 'A Romanesque abbey', ['The abbey church of Saint-Martin d\'Ainay is consecrated in 1107.', 'It is one of the oldest churches still standing in Lyon.'], 'Ainay Basilica', src=('S50', 'S16'), conf='low', lm_y0=1090, lm_y1=1107)
card(1303, 'The church of the merchants', ['Saint-Nizier is rebuilt in the Gothic style between about 1303 and 1480.', 'Its twin spires, here approximated, belong to the 19th century.'], 'Saint-Nizier Church', shot='close', src=('S49', 'S16'), conf='low', lm_y0=1303, lm_y1=1480)
card(1646, 'A town hall for the merchants', ['The Hôtel de Ville is built between 1646 and 1672.', 'It faces Place de la Comédie, beside the later opera house.'], 'Hôtel de Ville', shot='close', src=('S40', 'S16'), conf='medium', lm_y0=1646, lm_y1=1672)
card(1741, 'Soufflot on the Rhône', ['The great hospital gets its 375-meter facade by Soufflot (1741-61).', 'It is a hospital again as the Grand Hôtel-Dieu, hotel and shops since 2018.'], 'Grand Hôtel-Dieu', src=('S43', 'S46'), conf='low', lm_y0=1741, lm_y1=1761)
card(1827, 'An opera house', ['The Opéra is built in 1827-31; the glass vault is Jean Nouvel\'s, from 1993.', 'The shape shown is today\'s.'], 'Opéra de Lyon', src=('S42', 'S16'), conf='medium', lm_y0=1827, lm_y1=1831)
card(1835, 'Twenty-four columns', ['The Palais de Justice rises on the Saône in 1835-42.', 'Its peristyle has 24 Corinthian columns.'], 'Palais de Justice', shot='close', src=('S44', 'S46'), conf='medium', lm_y0=1835, lm_y1=1842)
card(1892, 'A tower on the hill', ['A metal tower, 86 m high, goes up on Fourvière in 1892-94.', 'The shape shown is a solid approximation.'], 'Fourvière Metal Tower', shot='close', src=('S41', 'S16'), conf='low', lm_y0=1892, lm_y1=1894.3)
card(2008, 'A tower named Oxygen', ['The 115 m Tour Oxygène joins the Part-Dieu skyline around 2010.'], 'Tour Oxygène', src=('S48', 'S16'), conf='medium', lm_y0=2008, lm_y1=2010.5)
card(2013.5, 'The tallest in Lyon', ['The Incity tower rises to 202 m with its tip, built 2013-15.'], 'Incity Tower', src=('S45', 'S16'), conf='medium', lm_y0=2013, lm_y1=2015.4)
# riempire il vuoto 177-1107 (74 s senza scheda): tre voci senza monumento [date da S2, non riverificate: conf medium]
card(197, 'Rome fights over Gaul', ['In AD 197 Septimius Severus defeats Clodius Albinus near Lugdunum.', 'The city is sacked in the aftermath.'], 'area:[45.7640,4.8330,800]', src=('S2',), conf='medium', hold_s=6.5)
card(534, 'Burgundians and Franks', ['Lyon, a Burgundian royal city, falls to the Franks in 534.', 'The old hill town shrinks toward the Saône.'], 'area:[45.7600,4.8270,600]', src=('S2',), conf='low', hold_s=6.5)
card(843, 'A kingdom in the middle', ['The Treaty of Verdun in 843 places Lyon in the realm of Lothair.', 'It is not yet French.'], 'area:[45.7620,4.8300,700]', src=('S2',), conf='medium')
card(-12, 'The Altar of the Three Gauls', ['In 12 BC the sixty Gallic tribes dedicate an altar to Rome and Augustus.', 'Lugdunum becomes the capital of the Gauls.'], 'area:[45.7707,4.8305,600]', src=('S2',), conf='medium')
card(48, 'The emperor speaks', ['In AD 48 Claudius, born in Lugdunum, asks the Senate to admit Gallic nobles.', 'The speech survives on a bronze tablet found in Lyon.'], 'area:[45.7622,4.8226,600]', src=('S2',), conf='medium')
card(443, 'Burgundians in Sapaudia', ['In 443 Rome settles the Burgundians in the region of Lyon.', 'Lyon later becomes one of their royal cities.'], 'area:[45.7620,4.8300,700]', src=('S2',), conf='low')
card(1032, 'An empire\'s western edge', ['In 1032 Lyon passes with the Kingdom of Burgundy to the Holy Roman Empire.', 'The archbishops rule the city.'], 'area:[45.7610,4.8280,600]', src=('S2',), conf='medium')
card(1274, 'A second council', ['The Second Council of Lyon (1274) tries to reunite the Eastern and Western churches.', 'It meets in Saint-Jean.'], 'area:[45.7620,4.8260,300]', src=('S2',), conf='medium')
card(1312, 'Lyon joins France', ['Lyon is annexed to the French crown in 1312.', 'The royal city is born on the Saône and the Rhône.'], 'area:[45.7640,4.8330,700]', src=('S2',), conf='medium')
card(1473, 'The first printers', ['The first book printed in Lyon appears in 1473.', 'Within decades the city is a capital of European printing.'], 'area:[45.7660,4.8330,500]', src=('S2',), conf='medium')
card(1562, 'The Protestants take Lyon', ['In 1562 the Baron des Adrets seizes Lyon for the Protestants.', 'The city is retaken the next year.'], 'area:[45.7640,4.8330,800]', src=('S2',), conf='low')
card(798, 'Charlemagne\'s archbishop', ['Archbishop Leidrade, from 798, restores churches and schools in Lyon.'], 'area:[45.7615,4.8270,500]', src=('S2',), conf='low')
C.sort(key=lambda c: c['y'])
json.dump({**{c['title']: c.get('target') for c in C}, **{'S:' + x['caption']: x.get('target') for x in R['soste']}}, open('cities/lyon/orbit/long/cards_targets.json', 'w'), ensure_ascii=False, indent=0)   # per card_check.py
RK.run(st, data_dir=sys.argv[1] if len(sys.argv) > 1 else 'data_lyon', out_dir=sys.argv[2] if len(sys.argv) > 2 else 'cities/lyon/orbit/out', write=True, quiet=True)
