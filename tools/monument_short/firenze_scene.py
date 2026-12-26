#!/usr/bin/env python3
"""Short di Firenze dentro la STESSA scena del Long (build_render.py, data_firenze, city_firenze.json).
I 3 Short stanno in un'unica regia (una sola costruzione della scena), separati da pause non renderizzate.
  python tools/monument_short/firenze_scene.py sched OUT             -> OUT/sched.json, stampa i fotogrammi (--frames 1 N --only ...)
  python tools/monument_short/firenze_scene.py sched OUT --test      -> solo 4 momenti per Short
  python tools/monument_short/firenze_scene.py finish OUT            -> scritte + OUT/mp4/*.mp4 (tutti i 192 fotogrammi obbligatori)
Luce (come tools/monument_short/short.py): apertura di notte sul monumento finito, poi giorno -> tramonto -> notte, in loop.
Si usano le passate di luce del Long (--light day|sunset|night) e si fondono qui. Impalcature: SCHED['scaffold'] (opt-in di build_render).
Ogni passata sta in OUT/<passata>/ e rende solo i fotogrammi di OUT/only_<passata>.txt.
  python tools/monument_short/firenze_scene.py sheet OUT FOGLIO.jpg  -> foglio di controllo dei fotogrammi di --test
Render: build_render.py -- data_firenze OUT/frames --res 1080 1920 --samples 8 --schedule OUT/sched.json --city city_firenze.json"""
import json, math, os, subprocess, sys

FPS, N, PAD = 24, 192, 1.0   # 8 s per Short; 1 s di pausa prima e dopo (la durata di crescita guarda +-0,25 s di regia)
STEP = 10.0
TEST_U = [0.0, 3.3, 5.7, (N - 1) / FPS]   # apertura notte, costruzione di giorno ('day_u' per Short), tramonto, notte finale
PASSES = ['day', 'sunset', 'night']
CO, STORY = 18, 360   # come short.py: 18 fotogrammi di apertura sull'ultima inquadratura; durata interna della storia
# c = centro inquadrato (metri, z gia' col rilievo), az = da che parte sta la camera (gradi da nord), el, d; years = (secondo, anno)
# Il primo e l'ultimo tratto sono il monumento finito: il video torna indietro, lo ricostruisce e chiude dove era partito.
SHORTS = [
    dict(slug='florence_cathedral', name='FLORENCE CATHEDRAL', sub='DUOMO, BELL TOWER, BAPTISTERY', c=(170, 192, 40), az=245, el=31, d=345, sway=3,
         years=[(0, 1890), (0.75, 1890), (1.3, 1295), (1.5, 1295), (2.9, 1359), (3.7, 1419), (5.0, 1440), (5.4, 1472), (5.7, 1868), (6.6, 1890), (8, 1890)]),
    dict(slug='palazzo_vecchio', name='PALAZZO VECCHIO', sub='LOGGIA DEI LANZI, DAVID, UFFIZI', day_u=3.0, c=(150, -268, 40), az=308, el=35, d=340,
         years=[(0, 1600), (0.75, 1600), (1.3, 1295), (1.5, 1297), (3.1, 1323), (3.5, 1374), (4.3, 1384), (4.7, 1501), (5.2, 1506), (5.5, 1558), (6.7, 1583), (7.0, 1600), (8, 1600)]),
    dict(slug='ponte_vecchio', name='PONTE VECCHIO', sub='AND THE VASARI CORRIDOR', day_u=4.2, c=(-72, -374, 14), az=278, el=27, d=245,
         years=[(0, 1600), (0.75, 1600), (1.3, 1325), (2.0, 1333.5), (2.7, 1335.2), (3.3, 1339), (4.4, 1348), (4.8, 1358), (5.1, 1362), (5.5, 1561), (6.5, 1568), (6.8, 1600), (8, 1600)]),
]


# i soggetti crescono dal suolo (build_render 'lm_ground'): niente parti sospese durante la costruzione
# la cupola ha il suo gruppo: nasce dal tamburo (non dalla strada), cosi' si vede salire
GROUND = [['Florence Cathedral'], ["Brunelleschi's Dome"], ["Giotto's Campanile"], ['Palazzo Vecchio', 'Torre di Arnolfo'],
          ['Loggia dei Lanzi'], ['Uffizi'], ['Ponte Vecchio'], ['Vasari Corridor']]


# notte: monumenti inquadrati con luci calde (build_render 'night_glow', solo passata --light night) e notte un po' piu' chiara
GLOW = {'names': [n for g in GROUND for n in g] + ['Baptistery of San Giovanni', 'Santa Reparata', 'David', 'Medieval bridge on the Arno'],
        'strength': 5.5}
LIGHT_EXP = {'sunset': 0.7, 'night': 0.8}   # solo Short: tramonto e notte leggibili


def lerp(pts, t):
    if t <= pts[0][0]: return pts[0][1]
    for (a, ya), (b, yb) in zip(pts, pts[1:]):
        if t <= b: return ya + (yb - ya) * (t - a) / (b - a)
    return pts[-1][1]


def story_t(o):   # fotogramma del video (1..192) -> tempo interno della storia (short.py)
    if o <= CO: return float(STORY)
    t = (o - CO - 1) / (N - CO - 1)
    k = [(0, 1), (.62, 252), (.80, 290), (1, STORY)]
    for (a, fa), (b, fb) in zip(k, k[1:]):
        if t <= b: return fa + (fb - fa) * (t - a) / (b - a)
    return float(STORY)


def light(k):   # peso delle passate al fotogramma k = 0..191; chiavi di luce di short.py: 190 giorno, 265 tramonto, 360 notte
    f = story_t(k + 1)
    ease = lambda x: x * x * (3 - 2 * x)
    if f <= 190: return {'day': 1.0}
    if f <= 265: a, b, w = 'day', 'sunset', ease((f - 190) / 75)
    else: a, b, w = 'sunset', 'night', ease(min(1.0, (f - 265) / (STORY - 265)))
    return {p: v for p, v in ((a, 1 - w), (b, w)) if v > 0.004}


def moments(s): return [TEST_U[0], s.get('day_u', TEST_U[1])] + TEST_U[2:]
def t0(i): return PAD + i * STEP
def frame(i, k): return int(round(t0(i) * FPS)) + 1 + k   # k = 0..191


def cam(s, u):   # oscillazione lenta e periodica: il fotogramma 192 torna al fotogramma 1 (loop)
    w = 2 * math.pi * u / 8.0
    az, el, d = math.radians(s['az'] + s.get('sway', 5) * math.sin(w)), math.radians(s['el']), s['d'] * (1 - 0.03 * (1 - math.cos(w)))
    c = s['c']
    return [round(c[0] + d * math.cos(el) * math.sin(az), 2), round(c[1] + d * math.cos(el) * math.cos(az), 2), round(c[2] + d * math.sin(el), 2)], list(c)


def sched(out, test):
    years, keys, only, win = [], [], {p: [] for p in PASSES}, []
    for i, s in enumerate(SHORTS):
        a = t0(i)
        years += [[a - PAD, s['years'][0][1]]] + [[a + u, y] for u, y in s['years']] + [[a + 8 + PAD - 0.01, s['years'][-1][1]]]
        for k in range(N):
            p, c = cam(s, k / FPS)
            keys.append([(frame(i, k) - 1) / FPS, p, c, 35.0])
        win.append([frame(i, int(1.3 * FPS)), frame(i, N - 1), s['years'][0][1]])   # impalcature: mai nell'apertura ne' nel riavvolgimento
        us = moments(s)
        if test and os.environ.get('SHORT_U'):   # prove: momenti in piu' per Short, "0,2.2,4.2,6|...|..." (il foglio resta su TEST_U)
            us = sorted(set(us) | {float(v) for v in os.environ['SHORT_U'].split('|')[i].split(',')})
        for k in ([int(round(u * FPS)) for u in us] if test else range(N)):
            for p in light(k): only[p].append(frame(i, k))
    total = t0(len(SHORTS) - 1) + STEP
    os.makedirs(out, exist_ok=True)
    json.dump({'duration': total, 'lens': 35, 'years': years, 'cam': keys, 'lm_ground': GROUND, 'scaffold': {'groups': GROUND, 'windows': win}, 'night_glow': GLOW, 'light_exp': LIGHT_EXP}, open(os.path.join(out, 'sched.json'), 'w'))
    for p in PASSES:
        open(os.path.join(out, f'only_{p}.txt'), 'w').write(','.join(map(str, only[p])))
    print(f"--frames 1 {int(total * FPS)}")


FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def path(out, p, f): return os.path.join(out, p, f'{f:04d}.jpg')


def missing(out, i, k):   # manca qualche passata del fotogramma k
    return any(not (os.path.exists(q) and os.path.getsize(q) > 0) for q in (path(out, p, frame(i, k)) for p in light(k)))


def years_json(out):
    Y = {}
    for p in PASSES:
        q = os.path.join(out, p, 'years.json')
        if os.path.exists(q): Y.update(json.load(open(q)))
    return Y


def blue_night(im):   # notte: il buio attorno vira al blu, le parti illuminate (monumenti, finestre) restano calde
    import numpy as np
    from PIL import Image
    a = np.asarray(im, dtype=np.float32)
    lum = (a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)) / 255.0
    m = np.clip((np.maximum(lum, (a[..., 0] - a[..., 2]) / 255.0 * 0.9) - 0.16) / 0.22, 0, 1)
    m = (m * m * (3 - 2 * m))[..., None]
    blue = np.stack([lum * 110 + 9, lum * 170 + 22, lum * 270 + 52], axis=-1)
    return Image.fromarray(np.clip(a * m + blue * (1 - m), 0, 255).astype(np.uint8))


def compose(out, i, k):
    from PIL import Image
    im, tot = None, 0.0
    for p, w in light(k).items():
        x = Image.open(path(out, p, frame(i, k))).convert('RGB'); tot += w
        if p == 'night': x = blue_night(x)
        im = x if im is None else Image.blend(im, x, w / tot)
    return im


def label(im, s, year, dst):
    from PIL import ImageDraw, ImageFont
    k = im.width / 1080.0
    d = ImageDraw.Draw(im)

    def put(y, txt, size, edge):
        f = ImageFont.truetype(FONT, int(size * k))
        while f.getlength(txt) > 960 * k and size > 24:
            size -= 2; f = ImageFont.truetype(FONT, int(size * k))
        d.text((im.width / 2, y * k), txt, font=f, fill=(255, 250, 240), anchor='mm', stroke_width=max(1, int(edge * k)), stroke_fill=(20, 14, 10))
    put(200, str(year), 180, 7); put(320, 'FLORENCE', 48, 4)
    put(1540, s['name'], 68, 5); put(1614, s['sub'], 36, 3)
    im.save(dst, quality=95)


def finish(out):
    Y = years_json(out)
    os.makedirs(os.path.join(out, 'mp4'), exist_ok=True)
    bad = 0
    for i, s in enumerate(SHORTS):
        miss = sum(missing(out, i, k) for k in range(N))
        if miss:
            print(f"ERRORE: {s['slug']}: mancano {miss}/{N} fotogrammi"); bad += 1; continue
        lab = os.path.join(out, 'lab', s['slug']); os.makedirs(lab, exist_ok=True)
        for k in range(N):
            label(compose(out, i, k), s, int(round(Y[str(frame(i, k))])), os.path.join(lab, f'{k + 1:04d}.jpg'))
        mp4 = os.path.join(out, 'mp4', f"{s['slug']}_short.mp4")
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(lab, '%04d.jpg'),
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', mp4], check=True)
        print('VIDEO', mp4)
    sys.exit(1 if bad else 0)


def sheet(out, dst):
    from PIL import Image
    Y = years_json(out)
    S = Image.new('RGB', (360 * len(TEST_U), 640 * len(SHORTS)), 'white')
    tmp = os.path.join(out, '_lab.jpg')
    for i, s in enumerate(SHORTS):
        for j, u in enumerate(moments(s)):
            k = int(round(u * FPS)); f = frame(i, k)
            label(compose(out, i, k), s, int(round(Y[str(f)])), tmp)
            S.paste(Image.open(tmp).resize((360, 640)), (360 * j, 640 * i))
    S.save(dst, quality=90); os.remove(tmp)
    print('FOGLIO', dst)


if __name__ == '__main__':
    cmd, out = sys.argv[1], sys.argv[2]
    if cmd == 'sched': sched(out, '--test' in sys.argv)
    elif cmd == 'finish': finish(out)
    elif cmd == 'sheet': sheet(out, sys.argv[3])
    else: sys.exit('uso: sched | finish | sheet')
