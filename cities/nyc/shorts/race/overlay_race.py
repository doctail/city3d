#!/usr/bin/env python3
"""Overlay Short 2 (corsa ai grattacieli): titolo, anno che corre, scheda di ogni torre, scheda finale + musica.
uso: python overlay_race.py BASE.mp4 OUT.mp4 [MUSICA.mp3]   (scala da sola alla risoluzione di BASE; se manca la musica cerca un mp3 con 'monument' nella cartella)"""
import sys, json, subprocess, os, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HERE, 'schedule_race.json')))
DUR, FPS = S['duration'], 24
YT = np.array(S['years'], float)
FD = '/usr/share/fonts/opentype/inter/'
base, out = sys.argv[1], sys.argv[2]
music = sys.argv[3] if len(sys.argv) > 3 else None
if not music or not os.path.exists(music):
    f = [x for x in glob.glob('*.mp3') + glob.glob(os.path.join(HERE, '*.mp3')) if 'monument' in x.lower()]
    if f: music = f[0]
    else: sys.exit('ERRORE: musica non trovata. Metti l\'mp3 Monument nella stessa cartella.')
if not os.path.exists(base): sys.exit('ERRORE: video non trovato: ' + base)
print('musica:', music)
W, H = [int(x) for x in subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0:s=x',base]).decode().strip().split('x')]
k = W / 1080.0
def F(n, sz):
    bold = any(x in n for x in ('Bold', 'Black'))
    for c in [FD + n + '.otf', r'C:\Windows\Fonts\segoeuib.ttf' if bold else r'C:\Windows\Fonts\segoeui.ttf',
              r'C:\Windows\Fonts\arialbd.ttf' if bold else r'C:\Windows\Fonts\arial.ttf',
              '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
        try: return ImageFont.truetype(c, max(8, int(sz * k)))
        except OSError: pass
    return ImageFont.load_default()
fT, fS, fY, fN, fI, fE = F('Inter-ExtraBold', 88), F('Inter-Medium', 40), F('Inter-ExtraBold', 170), F('Inter-ExtraBold', 62), F('Inter-Medium', 40), F('Inter-ExtraBold', 96)
# (t0, t1, nome, anno e altezza, nota)
TOWERS = [(2.5, 8.5, 'FLATIRON BUILDING', '1902 · 285 ft', ''), (12.5, 19.0, 'WOOLWORTH BUILDING', '1913 · 792 ft', "World's tallest"),
          (24.0, 29.0, 'CHRYSLER BUILDING', '1930 · 1,046 ft', "World's tallest"), (29.0, 32.6, 'EMPIRE STATE BUILDING', '1931 · 1,250 ft', "World's tallest")]
def ramp(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a)))
def txt(d, xy, s, f, a, fill=(255,255,255), sw=3):
    d.text(xy, s, font=f, fill=fill + (int(255 * a),), anchor='ma', stroke_width=max(1, int(sw * k)), stroke_fill=(0,0,0,int(160 * a)))
def frame(i):
    t = i / FPS
    im = Image.new('RGBA', (W, H), (0,0,0,0)); g = ImageDraw.Draw(im)
    ta = min(ramp(t, 0.2, 1.0), 1 - ramp(t, 3.0, 3.8))
    for y in range(int(430 * k)): g.line([(0, y), (W, y)], fill=(0,0,0,int(120 * ta * (1 - y / (430 * k)))))
    ba = ramp(t, 0.5, 1.5) * (1 - ramp(t, 32.0, 32.7))
    for y in range(int(620 * k)): g.line([(0, H - y), (W, H - y)], fill=(0,0,0,int(125 * ba * (1 - y / (620 * k)))))
    d = ImageDraw.Draw(im)
    if ta > 0:
        txt(d, (W/2, 140*k), 'THE RACE TO THE SKY', fT, ta); txt(d, (W/2, 255*k), 'NEW YORK · 1900-1931', fS, ta * 0.9)
    if ba > 0:
        y = float(np.interp(t, YT[:, 0], YT[:, 1]))
        txt(d, (W/2, 1250*k), str(int(y)), fY, ba, (255, 214, 0), 5)
        for t0, t1, n, a, note in TOWERS:
            ca = min(ramp(t, t0, t0 + 0.6), 1 - ramp(t, t1 - 0.6, t1))
            if ca > 0:
                txt(d, (W/2, 1470*k), n, fN, ca * ba); txt(d, (W/2, 1550*k), a + ('  ·  ' + note if note else ''), fI, ca * ba * 0.95)
    ea = ramp(t, 32.8, 33.4)
    if ea > 0: txt(d, (W/2, 1250*k), 'TIMELAPSE CITIES', fE, ea)
    return im
n = int(DUR * FPS)
cmd = ['ffmpeg','-loglevel','error','-y','-i',base,'-f','rawvideo','-pix_fmt','rgba','-s','%dx%d' % (W,H),'-r',str(FPS),'-i','-','-i',music,
       '-filter_complex','[0][1]overlay=format=auto,format=yuv420p[v];[2:a]atrim=0:%g,loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=1,afade=t=out:st=%g:d=3[a]' % (DUR, DUR - 3),
       '-map','[v]','-map','[a]','-c:a','aac','-b:a','192k','-c:v','libx264','-crf','16','-preset','medium','-t',str(DUR),out]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for i in range(n): p.stdin.write(frame(i).tobytes())
p.stdin.close(); p.wait(); print('ok', out)
