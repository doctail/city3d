#!/usr/bin/env python3
"""Testi (e musica, se data) dei 2 Short di San Francisco (Timelapse Cities). Nessun link al Long.
Uso: python overlay_short.py CARTELLA [MUSICA.mp3]   CARTELLA contiene sanfrancisco_short1.mp4 e _short2.mp4;
scrive sanfrancisco_short1_finale.mp4 e _2_finale.mp4 (senza musica: muti). Servono Pillow e ffmpeg."""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
FPS, W, H = 24, 1080, 1920
# fasi: (inizio, fine, riga). L'anno a schermo e' quello dello schedule (stesso fotogramma del render).
# Fonti (cities/sanfrancisco/story.json): S18 (18 aprile 1906, 5:12, tre giorni, circa 25.000 edifici, circa 400.000 abitanti),
# S40 (Transamerica 1972), S43 (Salesforce Tower 2018, 1.070 piedi).
SHORTS = {
    1: {'title': ['THE WEEK', 'SAN FRANCISCO BURNED'], 'sub': 'APRIL 1906',
        'phases': [(1.5, 3.5, 'Before the fire'), (3.5, 6.0, 'April 18, 5:12 a.m.: the earthquake'), (6.0, 15.0, 'Fires burn for three days'),
                   (15.0, 19.0, 'About 25,000 buildings gone'), (19.0, 21.5, 'Then the city rebuilds')]},
    2: {'title': ['DOWNTOWN', 'GOES VERTICAL'], 'sub': 'SAN FRANCISCO, 1925 TO 2026',
        'phases': [(1.5, 10.0, 'A downtown of brick and stone'), (10.0, 13.0, '1972: the Transamerica Pyramid'),
                   (13.0, 19.0, 'Glass towers fill the blocks'), (19.0, 21.5, '2018: Salesforce Tower, 1,070 feet')]},
}


def font(bold, size):
    for c in ([r'C:\Windows\Fonts\segoeuib.ttf' if bold else r'C:\Windows\Fonts\segoeui.ttf',
               '/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if bold else '')]):
        try: return ImageFont.truetype(c, size)
        except OSError: pass
    sys.exit('ERRORE: nessun font trovato')


def ramp(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a)))


def year_at(Y, t):
    for (a, ya), (b, yb) in zip(Y, Y[1:]):
        if a <= t <= b: return ya + (yb - ya) * (t - a) / max(b - a, 1e-9)
    return Y[-1][1]


def txt(d, y, s, bold, size, a):
    f = font(bold, size)
    while d.textlength(s, font=f) > W - 110: size -= 2; f = font(bold, size)
    d.text((W / 2, y), s, font=f, fill=(255, 255, 255, int(255 * a)), anchor='ma', stroke_width=4, stroke_fill=(0, 0, 0, int(190 * a)))


def shade():
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for y in range(560):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(140 * (1 - y / 560))))
        d.line([(0, H - y), (W, H - y)], fill=(0, 0, 0, int(140 * (1 - y / 560))))
    return g


def make(n, folder, music):
    cfg = SHORTS[n]; S = json.load(open(os.path.join(ROOT, 'schedule_sanfrancisco_short%d.json' % n))); DUR = S['duration']
    base = os.path.join(folder, 'sanfrancisco_short%d.mp4' % n); out = os.path.join(folder, 'sanfrancisco_short%d_finale.mp4' % n)
    if not os.path.exists(base): sys.exit('ERRORE: manca ' + base)
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-i', base, '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-']
    fc = '[0:v]eq=saturation=0.90:contrast=1.03[b];[b][1:v]overlay=format=auto,format=yuv420p[v]'
    amap = []
    if music:
        cmd += ['-i', music]
        fc += ';[2:a]atrim=0:%g,loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=1,afade=t=out:st=%g:d=3,aresample=48000[a]' % (DUR, DUR - 3)
        amap = ['-map', '[a]', '-c:a', 'aac', '-b:a', '192k']
    cmd += ['-filter_complex', fc, '-map', '[v]', *amap, '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-t', str(DUR), out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    bg = shade()
    for i in range(int(DUR * FPS)):
        t = i / FPS
        im = bg.copy(); d = ImageDraw.Draw(im)
        ta = 1 - ramp(t, 3.4, 4.0)
        if ta > 0: txt(d, 180, cfg['title'][0], True, 92, ta); txt(d, 295, cfg['title'][1], True, 84, ta); txt(d, 415, cfg['sub'], False, 44, ta)
        end = ramp(t, DUR - 2.5, DUR - 2.0)
        cur = next((x for x in cfg['phases'] if x[0] <= t < x[1]), None) if end == 0 else None
        if cur:
            a = min(ramp(t, cur[0], cur[0] + 0.25), 1 - ramp(t, cur[1] - 0.2, cur[1]))
            txt(d, 1360, str(int(year_at(S['years'], t))), True, 150, 1.0 if cur[0] > 1.6 else a); txt(d, 1545, cur[2], False, 48, a)
        if end > 0:
            txt(d, 1360, 'TIMELAPSE CITIES', True, 92, end); txt(d, 1500, 'The full city, 1849 to today,', False, 46, end); txt(d, 1565, 'is on the channel', False, 46, end)
        p.stdin.write(im.tobytes())
    p.stdin.close()
    if p.wait(): sys.exit('ERRORE: ffmpeg sullo Short %d' % n)
    print('ok', out)


if __name__ == '__main__':
    if len(sys.argv) < 2 or (len(sys.argv) > 2 and not os.path.exists(sys.argv[2])): sys.exit('uso: python overlay_short.py CARTELLA [MUSICA.mp3] (musica non trovata)')
    for n in (1, 2): make(n, sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
