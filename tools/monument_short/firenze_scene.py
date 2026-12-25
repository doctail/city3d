#!/usr/bin/env python3
"""Short di Firenze dentro la STESSA scena del Long (build_render.py, data_firenze, city_firenze.json).
I 3 Short stanno in un'unica regia (una sola costruzione della scena), separati da pause non renderizzate.
  python tools/monument_short/firenze_scene.py sched OUT             -> OUT/sched.json, stampa i fotogrammi (--frames 1 N --only ...)
  python tools/monument_short/firenze_scene.py sched OUT --test      -> solo 4 momenti per Short
  python tools/monument_short/firenze_scene.py finish OUT            -> scritte + OUT/mp4/*.mp4 (tutti i 192 fotogrammi obbligatori)
  python tools/monument_short/firenze_scene.py sheet OUT FOGLIO.jpg  -> foglio di controllo dei fotogrammi di --test
Render: build_render.py -- data_firenze OUT/frames --res 1080 1920 --samples 8 --schedule OUT/sched.json --city city_firenze.json"""
import json, math, os, subprocess, sys

FPS, N, PAD = 24, 192, 1.0   # 8 s per Short; 1 s di pausa prima e dopo (la durata di crescita guarda +-0,25 s di regia)
STEP = 10.0
TEST_U = [0.0, 2.2, 4.2, 6.0]
# c = centro inquadrato (metri, z gia' col rilievo), az = da che parte sta la camera (gradi da nord), el, d; years = (secondo, anno)
# Il primo e l'ultimo tratto sono il monumento finito: il video torna indietro, lo ricostruisce e chiude dove era partito.
SHORTS = [
    dict(slug='florence_cathedral', name='FLORENCE CATHEDRAL', sub='DUOMO, BELL TOWER, BAPTISTERY', c=(170, 192, 55), az=245, el=31, d=305, sway=3,
         years=[(0, 1890), (0.6, 1890), (1.3, 1295), (1.5, 1295), (2.9, 1359), (3.7, 1419), (5.0, 1440), (5.4, 1472), (5.7, 1868), (6.6, 1890), (8, 1890)]),
    dict(slug='palazzo_vecchio', name='PALAZZO VECCHIO', sub='LOGGIA DEI LANZI, DAVID, UFFIZI', c=(150, -268, 40), az=308, el=35, d=340,
         years=[(0, 1600), (0.6, 1600), (1.3, 1295), (1.5, 1297), (3.1, 1323), (3.5, 1374), (4.3, 1384), (4.7, 1501), (5.2, 1506), (5.5, 1558), (6.7, 1583), (7.0, 1600), (8, 1600)]),
    dict(slug='ponte_vecchio', name='PONTE VECCHIO', sub='AND THE VASARI CORRIDOR', c=(-72, -374, 14), az=278, el=27, d=245,
         years=[(0, 1600), (0.6, 1600), (1.3, 1325), (2.0, 1333.5), (2.7, 1335.2), (3.3, 1339), (4.4, 1348), (4.8, 1358), (5.1, 1362), (5.5, 1561), (6.5, 1568), (6.8, 1600), (8, 1600)]),
]


# i soggetti crescono dal suolo (build_render 'lm_ground'): niente parti sospese durante la costruzione
# la cupola ha il suo gruppo: nasce dal tamburo (non dalla strada), cosi' si vede salire
GROUND = [['Florence Cathedral'], ["Brunelleschi's Dome"], ["Giotto's Campanile"], ['Palazzo Vecchio', 'Torre di Arnolfo'],
          ['Loggia dei Lanzi'], ['Uffizi'], ['Ponte Vecchio'], ['Vasari Corridor']]


def lerp(pts, t):
    if t <= pts[0][0]: return pts[0][1]
    for (a, ya), (b, yb) in zip(pts, pts[1:]):
        if t <= b: return ya + (yb - ya) * (t - a) / (b - a)
    return pts[-1][1]


def t0(i): return PAD + i * STEP
def frame(i, k): return int(round(t0(i) * FPS)) + 1 + k   # k = 0..191


def cam(s, u):   # oscillazione lenta e periodica: il fotogramma 192 torna al fotogramma 1 (loop)
    w = 2 * math.pi * u / 8.0
    az, el, d = math.radians(s['az'] + s.get('sway', 5) * math.sin(w)), math.radians(s['el']), s['d'] * (1 - 0.03 * (1 - math.cos(w)))
    c = s['c']
    return [round(c[0] + d * math.cos(el) * math.sin(az), 2), round(c[1] + d * math.cos(el) * math.cos(az), 2), round(c[2] + d * math.sin(el), 2)], list(c)


def sched(out, test):
    years, keys, only = [], [], []
    for i, s in enumerate(SHORTS):
        a = t0(i)
        years += [[a - PAD, s['years'][0][1]]] + [[a + u, y] for u, y in s['years']] + [[a + 8 + PAD - 0.01, s['years'][-1][1]]]
        for k in range(N):
            p, c = cam(s, k / FPS)
            keys.append([(frame(i, k) - 1) / FPS, p, c, 35.0])
        us = TEST_U
        if test and os.environ.get('SHORT_U'):   # prove: momenti in piu' per Short, "0,2.2,4.2,6|...|..." (il foglio resta su TEST_U)
            us = sorted(set(TEST_U) | {float(v) for v in os.environ['SHORT_U'].split('|')[i].split(',')})
        only += [frame(i, int(round(u * FPS))) for u in us] if test else [frame(i, k) for k in range(N)]
    total = t0(len(SHORTS) - 1) + STEP
    os.makedirs(out, exist_ok=True)
    json.dump({'duration': total, 'lens': 35, 'years': years, 'cam': keys, 'lm_ground': GROUND}, open(os.path.join(out, 'sched.json'), 'w'))
    print(f"--frames 1 {int(total * FPS)} --only {','.join(map(str, only))}")


FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def label(src, s, year, dst):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(src).convert('RGB')
    k = im.width / 1080.0
    d = ImageDraw.Draw(im)

    def put(y, txt, size, edge):
        f = ImageFont.truetype(FONT, int(size * k))
        while f.getlength(txt) > 960 * k and size > 24:
            size -= 2; f = ImageFont.truetype(FONT, int(size * k))
        d.text((im.width / 2, y * k), txt, font=f, fill=(255, 250, 240), anchor='mm', stroke_width=max(1, int(edge * k)), stroke_fill=(20, 14, 10))
    put(230, str(year), 190, 7); put(368, 'FLORENCE', 50, 4)
    put(1490, s['name'], 68, 5); put(1566, s['sub'], 36, 3)
    im.save(dst, quality=95)


def finish(out):
    fr = os.path.join(out, 'frames')
    Y = json.load(open(os.path.join(fr, 'years.json')))
    os.makedirs(os.path.join(out, 'mp4'), exist_ok=True)
    bad = 0
    for i, s in enumerate(SHORTS):
        src = [os.path.join(fr, f'{frame(i, k):04d}.jpg') for k in range(N)]
        miss = sum(not (os.path.exists(p) and os.path.getsize(p) > 0) for p in src)
        if miss:
            print(f"ERRORE: {s['slug']}: mancano {miss}/{N} fotogrammi"); bad += 1; continue
        lab = os.path.join(out, 'lab', s['slug']); os.makedirs(lab, exist_ok=True)
        for k, p in enumerate(src):
            label(p, s, int(round(Y[str(frame(i, k))])), os.path.join(lab, f'{k + 1:04d}.jpg'))
        mp4 = os.path.join(out, 'mp4', f"{s['slug']}_short.mp4")
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(lab, '%04d.jpg'),
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', mp4], check=True)
        print('VIDEO', mp4)
    sys.exit(1 if bad else 0)


def sheet(out, dst):
    from PIL import Image
    fr = os.path.join(out, 'frames')
    Y = json.load(open(os.path.join(fr, 'years.json')))
    S = Image.new('RGB', (360 * len(TEST_U), 640 * len(SHORTS)), 'white')
    tmp = os.path.join(out, '_lab.jpg')
    for i, s in enumerate(SHORTS):
        for j, u in enumerate(TEST_U):
            f = frame(i, int(round(u * FPS)))
            label(os.path.join(fr, f'{f:04d}.jpg'), s, int(round(Y[str(f)])), tmp)
            S.paste(Image.open(tmp).resize((360, 640)), (360 * j, 640 * i))
    S.save(dst, quality=90); os.remove(tmp)
    print('FOGLIO', dst)


if __name__ == '__main__':
    cmd, out = sys.argv[1], sys.argv[2]
    if cmd == 'sched': sched(out, '--test' in sys.argv)
    elif cmd == 'finish': finish(out)
    elif cmd == 'sheet': sheet(out, sys.argv[3])
    else: sys.exit('uso: sched | finish | sheet')
