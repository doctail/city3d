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
    json.dump(out, open(f'{D}/hist.json', 'w'))
    print('[hist_madrid] borgo irregolare:', len(H) - len(out), 'corti')
