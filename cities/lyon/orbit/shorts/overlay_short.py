#!/usr/bin/env python3
"""Overlay Short Lione (Timelapse Cities): titolo, anno/data di costruzione, barra, scheda finale.
uso: python3 overlay_short.py SLUG BASE.mp4 OUT.mp4 [MUSICA.mp3]   (SLUG: partdieu | saintjean | lyon2000; scala da sola alla risoluzione di BASE)"""
import sys, json, subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = sys.argv[1]; sys.argv = [sys.argv[0]] + sys.argv[2:]
S = json.load(open(os.path.join(HERE, 'schedule_%s.json' % SLUG)))
TXT = {   # titolo, sottotitolo, riga sotto la data, prossimo Short, mostra il mese (None = anno che corre con lo schedule)
    'partdieu': ('TOUR PART-DIEU', 'LYON', 'BUILT 1974-1977', 'Next: 2,000 years of Lyon', False),
    'saintjean': ('SAINT-JEAN CATHEDRAL', 'LYON', 'BUILT 1180-1476', 'Next: 2,000 years of Lyon', False),
    'lyon2000': ('2,000 YEARS OF LYON', 'FROM LUGDUNUM TO NOW', 'EVERY BUILDING IN ITS REAL YEAR', 'Next: Tour Part-Dieu', 'city'),
}[SLUG]
T0, T1, NAME, Y0, Y1 = S['lm_year'][0] if S['lm_year'] else (0.0, S['duration'], '', 0, 0)
import numpy as np
YR = np.array(S['years'])
DUR, FPS = S['duration'], 24
FD = '/usr/share/fonts/opentype/inter/'
MON = ['JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV','DEC']
base, out = sys.argv[1], sys.argv[2]
import glob
music = sys.argv[3] if len(sys.argv) > 3 else None
if not music or not os.path.exists(music):   # cerca da solo il file Waking nella cartella
    f = [x for x in glob.glob('*.mp3') + glob.glob(os.path.join(HERE, '*.mp3')) if 'waking' in x.lower()]
    if f: music = f[0]
    else: sys.exit('ERRORE: musica non trovata. Metti il file mp3 Waking... nella stessa cartella (C:\\Users\\farig\\Downloads).')
print('musica:', music)
if not os.path.exists(base): sys.exit('ERRORE: video non trovato: ' + base)
W, H = [int(x) for x in subprocess.check_output(
    ['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0:s=x',base]).decode().strip().split('x')]
k = W / 1080.0
def F(n, sz):
    bold = any(x in n for x in ('Bold', 'Black'))
    cand = [FD + n + '.otf',
            r'C:\Windows\Fonts\segoeuib.ttf' if bold else r'C:\Windows\Fonts\segoeui.ttf',
            r'C:\Windows\Fonts\arialbd.ttf' if bold else r'C:\Windows\Fonts\arial.ttf',
            '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']
    for c in cand:
        try: return ImageFont.truetype(c, max(8, int(sz * k)))
        except OSError: pass
    return ImageFont.load_default()
fT, fS, fD, fY, fE, fE2 = F('Inter-ExtraBold', 82), F('Inter-Medium', 40), F('Inter-Bold', 120), F('Inter-Medium', 44), F('Inter-ExtraBold', 96), F('Inter-Medium', 42)
def ramp(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a)))
def txt(d, xy, s, f, a, fill=(255,255,255)):
    d.text(xy, s, font=f, fill=fill + (int(255 * a),), anchor='ma', stroke_width=max(1, int(3 * k)), stroke_fill=(0,0,0,int(150 * a)))
def frame(i):
    t = i / FPS
    im = Image.new('RGBA', (W, H), (0,0,0,0)); d = ImageDraw.Draw(im)
    # sfumatura alta e bassa per leggibilita'
    g = Image.new('RGBA', (W, H), (0,0,0,0)); gd = ImageDraw.Draw(g)
    ta = min(ramp(t, 0.3, 1.2), 1 - ramp(t, 5.0, 6.0))
    for y in range(int(430 * k)):
        gd.line([(0, y), (W, y)], fill=(0,0,0,int(120 * ta * (1 - y / (430 * k)))))
    da = ramp(t, 1.0, 2.0) * (1 - ramp(t, DUR - 3.4, DUR - 2.6))
    for y in range(int(520 * k)):
        gd.line([(0, H - y), (W, H - y)], fill=(0,0,0,int(110 * da * (1 - y / (520 * k)))))
    im = Image.alpha_composite(im, g); d = ImageDraw.Draw(im)
    if ta > 0:
        txt(d, (W/2, 150*k + (1-ta)*-20*k), TXT[0], fT, ta)
        txt(d, (W/2, 255*k), TXT[1], fS, ta * 0.9)
    if da > 0:
        if TXT[4] == 'city':
            y = float(np.interp(t, YR[:, 0], YR[:, 1])); yi = int(round(y)); lab = ('%d BC' % -yi) if yi < 0 else ('AD %d' % yi if yi < 1000 else str(yi))
            txt(d, (W/2, 1330*k), lab, fD, da); txt(d, (W/2, 1480*k), TXT[2], fY, da * 0.85)
        else:
            p = ramp(t, T0, T1); y = Y0 + (Y1 - Y0) * p
            txt(d, (W/2, 1330*k), str(int(y)), fD, da); txt(d, (W/2, 1480*k), TXT[2], fY, da * 0.85)
            bx0, bx1, by = 150*k, W - 150*k, 1570*k
            d.rounded_rectangle([bx0, by, bx1, by + 10*k], radius=5*k, fill=(255,255,255,int(70*da)))
            d.rounded_rectangle([bx0, by, bx0 + (bx1-bx0)*p, by + 10*k], radius=5*k, fill=(255,196,87,int(255*da)))
    ea = ramp(t, DUR - 2.8, DUR - 1.8)
    if ea > 0:
        txt(d, (W/2, 1330*k), 'TIMELAPSE CITIES', fE, ea)
        txt(d, (W/2, 1470*k), TXT[3], fE2, ea * 0.9)
    return im
dur_n = int(DUR * FPS)
cmd = ['ffmpeg','-loglevel','error','-y','-i',base,'-f','rawvideo','-pix_fmt','rgba','-s','%dx%d' % (W,H),'-r',str(FPS),'-i','-']
if music:
    cmd += ['-i', music]
cmd += ['-filter_complex', '[0][1]overlay=format=auto,format=yuv420p[v]' + (
        ';[2:a]atrim=0:%g,loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=1,afade=t=out:st=%g:d=3[a]' % (DUR, DUR - 3) if music else ''),
        '-map', '[v]'] + (['-map', '[a]', '-c:a', 'aac', '-b:a', '192k'] if music else []) + \
       ['-c:v','libx264','-crf','16','-preset','medium','-t',str(DUR),out]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for i in range(dur_n):
    p.stdin.write(frame(i).tobytes())
p.stdin.close(); p.wait(); print('ok', out)
