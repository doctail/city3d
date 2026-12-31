#!/usr/bin/env python3
"""Short di Chicago (Willis, 875 North Michigan, Marina City) dentro la STESSA scena del Long.
Stessa logica di firenze_scene.py (passate di luce, scritte, mp4): qui solo i soggetti di Chicago.
  python tools/monument_short/chicago_scene.py sched|finish|sheet OUT [...]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import firenze_scene as S

def _years(a, b): return [(0, b), (0.75, b), (1.3, a), (1.8, a), (6.2, b), (8, b)]

S.SHORTS = [
    dict(slug='willis_tower', name='WILLIS TOWER', sub='NINE TUBES, ONE GIANT', day_u=3.6, c=(-671, -336, 230), az=160, el=24, d=930, sway=4, years=_years(1971.0, 1974.0)),
    dict(slug='hancock_center', name='875 NORTH MICHIGAN', sub='THE JOHN HANCOCK CENTER', day_u=3.6, c=(390, 1870, 200), az=222, el=17, d=800, sway=4, years=_years(1966.0, 1969.0)),
    dict(slug='marina_city', name='MARINA CITY', sub='THE TWIN CORNCOBS', day_u=3.6, c=(-84, 683, 80), az=170, el=24, d=390, sway=5, years=_years(1961.5, 1964.0)),
]
S.GROUND = [['Willis Tower'], ['875 North Michigan'], ['Marina City', 'Marina City II']]
S.GLOW = {'names': [n for g in S.GROUND for n in g], 'strength': 4.0}


def label(im, s, year, dst):
    from PIL import ImageDraw, ImageFont
    k = im.width / 1080.0; d = ImageDraw.Draw(im)
    def put(y, txt, size, edge):
        f = ImageFont.truetype(S.FONT, int(size * k))
        while f.getlength(txt) > 960 * k and size > 24:
            size -= 2; f = ImageFont.truetype(S.FONT, int(size * k))
        d.text((im.width / 2, y * k), txt, font=f, fill=(255, 250, 240), anchor='mm', stroke_width=max(1, int(edge * k)), stroke_fill=(20, 14, 10))
    put(200, str(year), 180, 7); put(320, 'CHICAGO', 48, 4)
    put(1540, s['name'], 68, 5); put(1614, s['sub'], 36, 3)
    im.save(dst, quality=95)


S.label = label
if __name__ == '__main__':
    cmd, out = sys.argv[1], sys.argv[2]
    if cmd == 'sched': S.sched(out, '--test' in sys.argv)
    elif cmd == 'finish': S.finish(out)
    elif cmd == 'sheet': S.sheet(out, sys.argv[3])
    else: sys.exit('uso: sched | finish | sheet')
