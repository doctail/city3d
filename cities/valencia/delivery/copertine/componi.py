#!/usr/bin/env python3
"""Compone le copertine di Valencia dai fotogrammi di render_copertine.py. Uso (radice repo): python cities/valencia/delivery/copertine/componi.py DIR_FOTOGRAMMI"""
import os, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
sys.path.insert(0, '.')
from kit import thumb_kit as TK

F, OUT = sys.argv[1], 'cities/valencia/delivery/copertine'
fr = lambda n: os.path.join(F, n, '0001.jpg')
# Long: stessa formula a due meta' della serie
TK.compose(fr('long_1238'), fr('long_now'), 'VALENCIA', '1238', 'NOW', (0, 0, 1400), (0, 0, 1400), f'{OUT}/valencia_long_A_1238_now.jpg')
TK.compose(fr('river_1950'), fr('river_now'), 'RIVER MOVED', '1950', 'NOW', (0, 0, 1400), (0, 0, 1400), f'{OUT}/valencia_long_B_river.jpg')


def short(name, out, top, bottom):
    im = Image.open(fr(name)).convert('RGB').filter(ImageFilter.UnsharpMask(2, 90, 2))
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.3)).enhance(1.12)
    d = ImageDraw.Draw(im)
    for s, y, size, col in ((top, 330, 190, TK.YELLOW), (bottom, 500, 150, (255, 255, 255))):   # zona sicura: ne' in cima ne' sotto i testi di YouTube
        f = ImageFont.truetype(TK.FONT, size)
        while d.textlength(s, font=f) > 1000: size -= 4; f = ImageFont.truetype(TK.FONT, size)
        d.text((540, y), s, font=f, fill=col, anchor='mm', stroke_width=14, stroke_fill=(0, 0, 0))
    im.save(f'{OUT}/{out}', quality=93)


short('short1', 'valencia_short1_cover_1080x1920.jpg', '479 YEARS', 'ONE CATHEDRAL')
short('short2', 'valencia_short2_cover_1080x1920.jpg', 'VALENCIA MOVED', 'ITS RIVER')
