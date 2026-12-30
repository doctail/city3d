#!/usr/bin/env python3
"""Testi + musica dei 2 Short di Valencia (Timelapse Cities). Legge valencia_short1.mp4 e valencia_short2.mp4 nella cartella,
scrive valencia_short1_finale.mp4 e _2_finale.mp4. La durata viene da schedule_valencia_short*.json.
Uso: python overlay_short.py CARTELLA MUSICA.mp3    (servono Pillow, numpy, ffmpeg)"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
FPS, W, H = 24, 1080, 1920
# fasi: (inizio, fine, anno da, anno a, riga 1, fonte). I tempi seguono schedule_valencia_short*.json (controllo in check()).
# Fonti (cities/valencia/story.json "sources"): S5 Ajuntament (Cattedrale 1262, Porta di Ferro 1703-1741), S7 Wikipedia Miguelete (1381-1429),
# S29 El Debate (Plan Sur finito il 22/12/1969), S17 Wikipedia City of Arts and Sciences (1998, 2000, 2002 = 12/12/2002, 2005, 2009).
SHORTS = {
    1: {'title': ['ALMOST 480 YEARS', 'TO BUILD ONE CATHEDRAL'], 'sub': 'VALENCIA, SPAIN',
        'phases': [(1.5, 10.0, 1262, 1300, 'On the site of the Great Mosque'), (10.0, 15.0, 1381, 1429, 'The Micalet bell tower rises'),
                   (15.0, 23.0, 1703, 1741, 'The baroque Iron Gate')]},
    2: {'title': ['VALENCIA MOVED', 'ITS RIVER'], 'sub': 'AND BUILT THIS IN THE OLD RIVERBED',
        'phases': [(1.5, 3.6, 1969, 1969, 'The Turia now runs south of the city'), (3.6, 10.5, 1998, 1998, "L'Hemisfèric opens"),
                   (10.5, 13.5, 2000, 2000, 'Museu de les Ciències, science museum'), (13.5, 17.0, 2002, 2002, "L'Oceanogràfic aquarium"),
                   (17.0, 20.5, 2005, 2005, 'Palau de les Arts opera house'), (20.5, 23.0, 2009, 2009, "L'Àgora")]},
}


def font(bold, size):
    for c in ([r'C:\Windows\Fonts\segoeuib.ttf' if bold else r'C:\Windows\Fonts\segoeui.ttf',
               r'C:\Windows\Fonts\arialbd.ttf' if bold else r'C:\Windows\Fonts\arial.ttf',
               '/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if bold else '')]):
        try: return ImageFont.truetype(c, size)
        except OSError: pass
    sys.exit('ERRORE: nessun font trovato')


def ramp(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a)))


def txt(d, y, s, bold, size, a, fill=(255, 255, 255)):
    f = font(bold, size)
    while d.textlength(s, font=f) > W - 110: size -= 2; f = font(bold, size)
    d.text((W / 2, y), s, font=f, fill=fill + (int(255 * a),), anchor='ma', stroke_width=4, stroke_fill=(0, 0, 0, int(170 * a)))


def shade(top, bottom):
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for y in range(520):
        if top > 0: d.line([(0, y), (W, y)], fill=(0, 0, 0, int(150 * top * (1 - y / 520))))
        if bottom > 0: d.line([(0, H - y), (W, H - y)], fill=(0, 0, 0, int(130 * bottom * (1 - y / 520))))
    return g


def make(n, folder, music):
    cfg = SHORTS[n]; S = json.load(open(os.path.join(ROOT, 'schedule_valencia_short%d.json' % n))); DUR = S['duration']
    ph = cfg['phases']
    base = os.path.join(folder, 'valencia_short%d.mp4' % n); out = os.path.join(folder, 'valencia_short%d_finale.mp4' % n)
    if not os.path.exists(base): sys.exit('ERRORE: manca ' + base)
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-i', base, '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
           '-i', music, '-filter_complex',
           '[0:v]scale=%d:%d,eq=saturation=0.80:contrast=1.03,colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07[b];[b][1:v]overlay=format=auto,format=yuv420p[v];[2:a]atrim=0:%g,loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=1,'
           'afade=t=out:st=%g:d=3,aresample=48000[a]' % (W, H, DUR, DUR - 3),
           '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-t', str(DUR), out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    shades = {}
    for i in range(int(DUR * FPS)):
        t = i / FPS
        ta = 1 - ramp(t, 3.6, 4.2)                                       # titolo subito, dal primo fotogramma
        end = ramp(t, DUR - 3.0, DUR - 2.4)
        cur = next((x for x in ph if x[0] <= t < x[1]), None) if end == 0 else None
        key = (round(ta, 1), 1.0 if (cur or end) else 0.0)
        if key not in shades: shades[key] = shade(*key)
        im = shades[key].copy(); d = ImageDraw.Draw(im)
        if ta > 0:
            txt(d, 190, cfg['title'][0], True, 84, ta); txt(d, 295, cfg['title'][1], True, 76, ta); txt(d, 410, cfg['sub'], False, 40, ta)
        if cur:
            t0, t1, y0, y1, line = cur
            a = min(ramp(t, t0, t0 + 0.25), 1 - ramp(t, t1 - 0.2, t1))
            q = ramp(t, t0, t1 - 0.5)
            txt(d, 1340, str(int(y0 + (y1 - y0) * q + 1e-6)), True, 140, a); txt(d, 1510, line, False, 46, a)
            d.rounded_rectangle([190, 1590, W - 190, 1600], radius=5, fill=(255, 255, 255, int(80 * a)))
            d.rounded_rectangle([190, 1590, 190 + max(10, (W - 380) * q), 1600], radius=5, fill=(255, 196, 87, int(255 * a)))
        if end > 0:
            txt(d, 1340, 'TIMELAPSE CITIES', True, 92, end); txt(d, 1470, 'Watch the full city: 1238 to today', False, 44, end)
        p.stdin.write(im.tobytes())
    p.stdin.close()
    if p.wait(): sys.exit('ERRORE: ffmpeg sullo Short %d' % n)
    print('ok', out)


if __name__ == '__main__':
    if len(sys.argv) < 3 or not os.path.exists(sys.argv[2]): sys.exit('uso: python overlay_short.py CARTELLA MUSICA.mp3 (musica non trovata)')
    for n in [int(x) for x in sys.argv[3:]] or [1, 2]: make(n, sys.argv[1], sys.argv[2])
