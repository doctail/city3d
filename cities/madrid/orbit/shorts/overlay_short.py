#!/usr/bin/env python3
"""Testi + musica dei 3 Short di Madrid. Legge madrid_shortall.mp4 (84 s, i tre in fila) nella cartella, scrive madrid_short1/2/3_finale.mp4.
Uso: python overlay_short.py CARTELLA MUSICA.mp3 [1 2 3]    (servono Pillow e ffmpeg)"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

FPS, W, H, DUR = 24, 1080, 1920, 28.0
# didascalie: (inizio s, fine s, anno grande, riga). Tempi = cities/madrid/orbit/shorts/make_shorts.py.
# Fonti: STORIE_FONTI.md (S11 incendio e nuovo palazzo, S57 Las Meninas, S35 Bernabeu) e story.json (corte 1561, popolazione, mura 1625).
SHORTS = {
    1: (["REAL MADRID'S STADIUM", 'WAS BUILT AMONG EMPTY FIELDS'], 'SANTIAGO BERNABÉU, MADRID',
        [(2.0, 8.5, '1944', 'Work starts on open ground'), (8.5, 10.5, '1947', 'The stadium opens'),
         (10.5, 22.0, '', 'Then Madrid grows around it'), (22.0, 25.0, '', 'Today it is deep inside the city')]),
    2: (['THE FIRE THAT GAVE', 'MADRID A NEW PALACE'], 'THE ROYAL ALCÁZAR',
        [(2.0, 6.0, '1734', 'Christmas Eve: the Alcázar burns'), (6.0, 10.0, '1734', 'Las Meninas is saved, damaged but alive'),
         (10.0, 13.0, '', 'The old fortress is lost'), (13.0, 20.0, '1738', 'A new Royal Palace begins'), (20.0, 25.0, '1755', 'The new palace is finished')]),
    3: (['ONE KING TURNED THIS', 'TOWN INTO A CAPITAL'], 'MADRID, SPAIN',
        [(2.0, 7.0, '1561', 'Philip II moves the court here'), (7.0, 11.0, '1561', 'About 20,000 people'),
         (11.0, 18.0, '1590', 'Nearly 100,000 people'), (18.0, 25.0, '1625', 'A new wall encircles the city')]),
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


def frame(n, t):
    """livello trasparente con i testi dello Short n al tempo t."""
    title, sub, ph = SHORTS[n]
    ta = 1 - ramp(t, 3.6, 4.2)                    # titolo dal primo fotogramma
    end = ramp(t, DUR - 3.0, DUR - 2.4)
    cur = next((x for x in ph if x[0] <= t < x[1]), None) if end == 0 else None
    im = shade(ta, 1.0 if (cur or end) else 0.0); d = ImageDraw.Draw(im)
    if ta > 0:
        txt(d, 190, title[0], True, 84, ta); txt(d, 295, title[1], True, 76, ta); txt(d, 410, sub, False, 40, ta)
    if cur:
        t0, t1, year, line = cur
        a = min(ramp(t, t0, t0 + 0.25), 1 - ramp(t, t1 - 0.2, t1))
        if year: txt(d, 1340, year, True, 140, a)
        txt(d, 1510, line, False, 48, a)
    if end > 0:
        txt(d, 1340, 'TIMELAPSE CITIES', True, 92, end); txt(d, 1470, 'The full Madrid video is on the channel', False, 44, end)
    return im


def make(n, folder, music):
    base = os.path.join(folder, 'madrid_shortall.mp4'); out = os.path.join(folder, 'madrid_short%d_finale.mp4' % n)
    if not os.path.exists(base): sys.exit('ERRORE: manca ' + base)
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-ss', '%.4f' % ((n - 1) * DUR), '-t', str(DUR), '-i', base,
           '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-', '-i', music, '-filter_complex',
           '[0:v]scale=%d:%d,eq=saturation=0.80:contrast=1.03,colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07[b];[b][1:v]overlay=format=auto,format=yuv420p[v];'
           '[2:a]atrim=%g:%g,asetpts=PTS-STARTPTS,loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=1,afade=t=out:st=%g:d=3,aresample=48000[a]'
           % (W, H, (n - 1) * DUR, n * DUR, DUR - 3),
           '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-t', str(DUR), out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): p.stdin.write(frame(n, i / FPS).tobytes())
    p.stdin.close()
    if p.wait(): sys.exit('ERRORE: ffmpeg sullo Short %d' % n)
    print('ok', out)


if __name__ == '__main__':
    if len(sys.argv) < 3 or not os.path.exists(sys.argv[2]): sys.exit('uso: python overlay_short.py CARTELLA MUSICA.mp3 (musica non trovata)')
    for n in [int(x) for x in sys.argv[3:]] or [1, 2, 3]: make(n, sys.argv[1], sys.argv[2])
