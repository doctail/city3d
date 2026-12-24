"""Solo Genova: anno vero per gli edifici alti moderni datati a caso (ISTAT/centro storico). Uso: python tall_dates.py DATA_DIR (dopo no_water.py, idempotente).
"y" resta quello vecchio (alberi, suolo urbano, colori identici al render originale); "y_show" e' l'anno in cui la torre compare.
Serve anche la modifica a build_render.py (2 righe, fatta qui con "--patch build_render.py")."""
import json, sys
if sys.argv[1] == '--patch':
    p = sys.argv[2]; s = open(p).read()
    for a, b in (("h = max(3.0, b['h']); y = b['y']; dd", "h = max(3.0, b['h']); y = b.get('y_show', b['y']); dd"),
                 ("y1_ = b_.get('y1', 0); y_ = b_['y']\n", "y1_ = b_.get('y1', 0); y_ = b_['y'] if orig else b_.get('y_show', b_['y'])\n")):
        if b not in s: assert s.count(a) == 1, a; s = s.replace(a, b)
    open(p, 'w').write(s); print('build_render.py: y_show attivo'); sys.exit()
# (x, y in metri = media dei vertici; anno). Fonti: Wikipedia "List of tallest buildings in Genoa", OSM start_date; [stima] = senza fonte
FIX = [(183, -172, 1939),     # Torre Dante 2 (Wikipedia 1939)
       (-3384, 849, 1970),    # Torre Sampierdarena 1 (Wikipedia 1970; OSM start_date 1962)
       (-2896, 538, 1970),    # Torre Sampierdarena 2 (Wikipedia 1970)
       (1138, -318, 1990),    # Corte Lambruschini (Wikipedia 1990)
       (862, -71, 1967),      # Torre San Vincenzo (Wikipedia 1967, OSM 1968)
       (-2664, 149, 1992),    # World Trade Center (Wikipedia 1992)
       (-2539, 48, 2014),     # Torre MSC (Wikipedia/OSM 2014)
       (-2727, 145, 1993),    # I Gemelli (Wikipedia 1993)
       (-2580, 195, 1993),    # Torre Francia (Wikipedia/OSM 1993)
       (-2894, 66, 1993),     # Torre Testero (OSM 1993)
       (-5643, 2072, 2012),   # Siemens Erzelli (parco inaugurato 2012)
       (85, -229, 1937),      # Palazzo Gaslini, Piazza Dante (anni '30) [anno: stima]
       (222, 110, 1965),      # Torre San Camillo [stima]
       (106, 86, 1965),       # torre 63 m, Piccapietra [stima]
       (-9804, 2312, 1970),   # torre residenziale 14 piani [stima]
       (1062, 1132, 1965),    # residenziale 15 piani [stima]
       (-1957, 2023, 1965),   # residenziale 15 piani [stima]
       (6740, 4477, 1970),    # residenziale 23 piani [stima]
       (-1551, 1069, 1965)]   # residenziale 14 piani [stima]
p = f'{sys.argv[1]}/buildings.json'; B = json.load(open(p)); left = {(x, y): yr for x, y, yr in FIX}; n = 0
for b in B:
    if b['h'] < 44: continue
    cx = sum(q[0] for q in b['r']) / len(b['r']); cy = sum(q[1] for q in b['r']) / len(b['r'])
    k = next((k for k in left if abs(k[0] - cx) < 1.5 and abs(k[1] - cy) < 1.5), None)
    if k is None: continue
    yr = left.pop(k)
    b.setdefault('y_orig', b['y']); b['yb_water'] = 1; b['y_show'] = yr; n += 1
    assert b.get('d', 99999) > yr, k
assert not left, f'edifici non trovati: {list(left)}'
json.dump(B, open(p, 'w'), separators=(',', ':')); print('tall_dates:', n, 'torri con anno corretto')
