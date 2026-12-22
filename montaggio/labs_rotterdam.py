# Finestre delle etichette sui monumenti, Rotterdam Long 600 s (22 dic 2026): una per ogni zoom_t dello schedule (3 s dentro + sosta + 3 s fuori)
# piu' la panoramica dopo l'inizio della notte. Un monumento entra solo se e' nel quadro (label_area) per piu' del 40% della finestra (le soste: della sola sosta, senza i 3 s di zoom).
# Uso (da city3d/): python3 montaggio/labs_rotterdam.py  -> montaggio/labs_rotterdam.json. Richiede labels_rotterdam.json (labels_cam.py su landmarks_rotterdam_lab.json: ancora a meta altezza per le torri, altrimenti la cima esce dal quadro durante la sosta)
import json, sys, numpy as np
S = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'cities/rotterdam/orbit/long/schedule_long.json'))
LB = json.load(open('montaggio/labels_rotterdam.json')); lm = LB['lm']; F0 = LB['F0']; FPS = 24
NAME = {}   # nomi inglesi uguali a quelli di landmarks_rotterdam.json
Y = np.array(S['years']); yr = lambda t: float(np.interp(t, Y[:, 0], Y[:, 1]))
def vis(n, t):
    x, y, z = lm[n]['p'][int(t * FPS) + 1 - F0]
    return z > 0 and 70 < x < 1850 and 230 < y < 900   # niente controllo dell'anno: la finestra e' quella dello zoom (anno gia' fermo sul monumento)
wins = []
for a, b, nm in S['zoom_t']:
    wins.append([a, b, [NAME.get(nm, nm)]])
night = S['night_t']
wins.append([night + 2.0, night + 13.5, ['Maastoren', 'De Rotterdam', 'Erasmus Bridge', 'Markthal', 'Rotterdam Centraal']])
ok = []
for a, b, ns in sorted(wins):
    a2, b2 = (a + 3, b - 3) if b - a < 10 else (a, b)
    ns2 = [n for n in ns if np.mean([vis(n, t) for t in np.arange(a2, b2, 0.5)]) > 0.4]
    if ns2: ok.append([round(a, 2), round(b, 2), ns2])
    else: print('SCARTATA (monumento fuori quadro):', a, b, ns)
json.dump({'labs': ok, 'end': {}}, open('montaggio/labs_rotterdam.json', 'w'), ensure_ascii=False)
for w in ok: print(f'{int(w[0] // 60)}:{w[0] % 60:04.1f}  {round(yr(w[0]))}  {w[2]}')
