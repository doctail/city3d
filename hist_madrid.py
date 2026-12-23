# Generato da kit/hist_kit.py (make-stub): modulo hist di madrid per build_render e run.sh.
import os
os.environ.setdefault('CITY3D_STORY', 'cities/madrid/story.json')
from kit.hist_kit import urban_year, WALL_P

if __name__ == '__main__':
    from kit.hist_kit import main
    main()
    # Madrid (22 dic): il borgo medievale usciva a scacchiera. Case ruotate, di misura e altezza diverse, qualche corte vuota.
    import sys, json, math, random
    D = sys.argv[1] if len(sys.argv) > 1 else 'data_madrid'
    H = json.load(open(f'{D}/hist.json')); out = []; rnd = random.Random(860)
    for b in H:
        early = b.get('y', 9999) < 1320
        if not early: out.append(b); continue
        r = b['r']; cx = sum(p[0] for p in r) / len(r); cy = sum(p[1] for p in r) / len(r)
        mayrit = b.get('zone', '').startswith('Mayrit')
        if rnd.random() < (0.2 if mayrit else 0.07): continue   # corte, orto
        a = rnd.uniform(-0.4, 0.4) if mayrit else rnd.uniform(-0.15, 0.15)
        kx, ky = rnd.uniform(0.7, 1.12), rnd.uniform(0.7, 1.12); dx, dy = rnd.uniform(-2.2, 2.2), rnd.uniform(-2.2, 2.2)
        c, s = math.cos(a), math.sin(a)
        b = dict(b, r=[[round(cx + dx + c * (p[0] - cx) * kx - s * (p[1] - cy) * ky, 2), round(cy + dy + s * (p[0] - cx) * kx + c * (p[1] - cy) * ky, 2)] for p in r],
                 h=round(b.get('h', 8) * rnd.uniform(0.6, 1.35), 1))
        out.append(b)
    # 23 dic: nell'860 c'e' il forte con poche case (40), poi il borgo di Mayrit cresce a vista dal castello in fuori (tutto entro il 968).
    m = sorted((b for b in out if b.get('zone', '').startswith('Mayrit') and b.get('y', 9999) <= 861),
               key=lambda b: math.hypot(sum(p[0] for p in b['r']) / len(b['r']) + 904, sum(p[1] for p in b['r']) / len(b['r']) - 128))
    if not any(b.get('mg') for b in out):
        K, V = [0, 39, 55, 95, 135, 170, len(m) - 1], [860.0, 860.0, 864.0, 870.0, 892.0, 930.0, 968.0]
        for i, b in enumerate(m):
            j = next(j for j in range(1, len(K)) if i <= K[j])
            b['y'] = round(V[j - 1] + (V[j] - V[j - 1]) * (i - K[j - 1]) / (K[j] - K[j - 1]), 2); b['mg'] = 1
            if b['y'] > 860.0 and i > 39: b['y'] = max(b['y'], 860.05)
            if b.get('y_orig') is not None: b['y_orig'] = b['y']
    L = json.load(open(f'{D}/landmarks.json'))
    for p in L['parts']:
        if p.get('name') == 'Muslim wall of Mayrit' and p['y'] <= 861.01: p['y'] = round(863.0 + (p['y'] - 853.0) / 8.0 * 29.0, 3)
    json.dump(L, open(f'{D}/landmarks.json', 'w'))
    print('[hist_madrid] crescita di Mayrit:', sum(b['y'] > 860 for b in m), 'case dopo l\'860')
    json.dump(out, open(f'{D}/hist.json', 'w'))
    print('[hist_madrid] borgo irregolare:', len(H) - len(out), 'corti')
