#!/usr/bin/env python3
"""Copertina (un solo fotogramma a tutto schermo, modello athens-properties/thumb_sevilla): "1849 -> 2026" in alto,
bandiera USA e nome in basso. Uso: python thumb.py fotogramma.png copertina.jpg   (16:9 -> 1280x720, verticale -> 1080x1920)"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

FONTS = ['/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
         r'C:\Windows\Fonts\arialbd.ttf']


def font(size):
    for f in FONTS:
        try: return ImageFont.truetype(f, size)
        except OSError: pass
    sys.exit('ERRORE: nessun font trovato')


def flag(w, h):
    g = Image.new('RGB', (w, h), '#f2efe8'); d = ImageDraw.Draw(g)
    for i in range(0, 13, 2): d.rectangle([0, round(h * i / 13), w, round(h * (i + 1) / 13) - 1], fill='#a92e3c')
    cw, ch = int(w * 0.42), round(h * 7 / 13); d.rectangle([0, 0, cw, ch], fill='#33386b')
    for r in range(4):
        for c in range(5):
            x, y = cw * (c + 0.5 + 0.0) / 5, ch * (r + 0.5) / 4; d.ellipse([x - 2, y - 2, x + 2, y + 2], fill='#f2efe8')
    return g


def main(src, out, y0='1849', l1='SAN', l2='FRANCISCO'):
    im = Image.open(src).convert('RGB')
    vert = im.height > im.width
    W, H = (1080, 1920) if vert else (1280, 720)
    im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS).crop((0, 0, W, H))
    im = ImageEnhance.Contrast(im).enhance(1.05)
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    band = int(H * 0.28)
    for y in range(band):
        a = int(150 * (1 - y / band)); d.line([(0, y), (W, y)], fill=(0, 0, 0, a)); d.line([(0, H - 1 - y), (W, H - 1 - y)], fill=(0, 0, 0, a))
    im = Image.alpha_composite(im.convert('RGBA'), g); d = ImageDraw.Draw(im)

    def txt(x, y, s, size, anchor='mm'):
        d.text((x, y), s, font=font(size), fill=(250, 248, 242), anchor=anchor, stroke_width=max(5, size // 16), stroke_fill=(20, 18, 16))
    top = 190 if vert else 85
    ys = 112 if vert else 92
    gap = 190 if vert else 215
    txt(W / 2 - gap - (60 if vert else 0), top, y0, ys); txt(W / 2 + gap + (60 if vert else 0), top, '2026', ys)
    a0, a1 = W / 2 - gap * 0.45, W / 2 + gap * 0.45
    d.line([(a0, top), (a1 - 24, top)], fill=(240, 180, 70), width=12)
    d.polygon([(a1, top), (a1 - 34, top - 20), (a1 - 34, top + 20)], fill=(240, 180, 70))
    if vert:
        for yy, s_, sz in ((H - 390, l1, 190), (H - 210, l2, 150)):
            while d.textlength(s_, font=font(sz)) > W - 110: sz -= 4
            txt(W / 2, yy, s_, sz)
        fl = flag(150, 82); im.paste(fl, (W // 2 - 75, H - 110))
    else:
        name, size = 'SAN FRANCISCO', 118
        while d.textlength(name, font=font(size)) > W - 250: size -= 2
        tw = d.textlength(name, font=font(size)); fw, fh = 112, 66
        x0 = (W - (fw + 28 + tw)) / 2
        im.paste(flag(fw, fh), (int(x0), H - 100 - fh // 2)); d = ImageDraw.Draw(im); txt(x0 + fw + 28, H - 100, name, size, 'lm')
    im.convert('RGB').save(out, quality=94)
    print('ok', out)


if __name__ == '__main__':
    main(*sys.argv[1:])
