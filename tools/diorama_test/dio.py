#!/usr/bin/env python3
"""Test diorama isometrico: 250 m attorno a Notre-Dame, dati city3d Parigi. Uso: dio.py OUTDIR"""
import gzip, json, math, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from shapely.geometry import Polygon, box, LineString
from shapely.ops import unary_union

SRC = "/home/user/city3d/data_parigi_src/"
CX, CY, HALF = 7.7, -15.3, 125.0
W, H = 1080, 1350
WIN = box(CX - HALF, CY - HALF, CX + HALF, CY + HALF)


def load(n):
    return json.load(gzip.open(SRC + n + ".json.gz"))


def near(r, m=60):
    xs = [p[0] for p in r]; ys = [p[1] for p in r]
    return not (max(xs) < CX - HALF - m or min(xs) > CX + HALF + m or max(ys) < CY - HALF - m or min(ys) > CY + HALF + m)


B = [b for b in load("buildings") if near(b["r"])]
HI = [b for b in load("hist") if near(b["r"])]
LM = [p for p in load("landmarks")["parts"] if "r" in p and near(p["r"])]
PK = [p for p in load("parks") if near(p)]
RD = [r for r in load("roads") if near(r["r"])]
LAND = load("land")


def clipc(pts):
    try:
        g = Polygon(pts)
        if not g.is_valid: g = g.buffer(0)
        g = g.intersection(WIN)
    except Exception:
        return []
    out = []
    for q in ([g] if g.geom_type == "Polygon" else [x for x in getattr(g, "geoms", []) if x.geom_type == "Polygon"]):
        if not q.is_empty and q.area > 0.5: out.append(list(q.exterior.coords)[:-1])
    return out


def hexrgb(c):
    c = c.lstrip("#"); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t): return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


# palette cartonata
SKY = (246, 238, 224); WATER = (92, 168, 190); WATER2 = (70, 140, 165); GROUND = (232, 218, 190)
PARK = (150, 190, 120); ROAD = (250, 246, 236); PLATE = (196, 160, 120); OUT = (74, 58, 50)
ROOFS = {"res": (205, 120, 96), "pub": (224, 190, 120), "anc": (214, 170, 124), "ind": (170, 160, 150)}
WALL = (240, 226, 196)


class Cam:
    def __init__(s, yaw, scale, cx=CX, cy=CY, ox=W / 2, oy=H * 0.50):
        s.c, s.s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        s.k, s.cx, s.cy, s.ox, s.oy = scale, cx, cy, ox, oy

    def p(s, x, y, z=0.0):
        dx, dy = x - s.cx, y - s.cy
        rx = dx * s.c - dy * s.s; ry = dx * s.s + dy * s.c
        return (s.ox + rx * s.k, s.oy - ry * s.k * 0.5 - z * s.k * 0.82)

    def depth(s, x, y):
        dx, dy = x - s.cx, y - s.cy
        return dx * s.s + dy * s.c   # piu' grande = piu' lontano? ry>0 sale a schermo = lontano


def present(o, Y):
    return o.get("y", 0) <= Y and (o.get("d") is None or o["d"] > Y)


def frame(Y, cam, label=True):
    img = Image.new("RGB", (W, H), SKY)
    d = ImageDraw.Draw(img, "RGBA")
    k = cam.k
    # piastra: spessore diorama
    corners = [(CX - HALF, CY - HALF), (CX + HALF, CY - HALF), (CX + HALF, CY + HALF), (CX - HALF, CY + HALF)]
    sc = [cam.p(x, y, 0) for x, y in corners]
    th = 14 * k
    for i in range(4):
        a, b = corners[i], corners[(i + 1) % 4]
        # faccia visibile se normale verso camera
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if cam.depth(mx, my) < cam.depth(CX, CY):
            pa, pb = cam.p(*a, 0), cam.p(*b, 0)
            d.polygon([pa, pb, (pb[0], pb[1] + th), (pa[0], pa[1] + th)], fill=mix(PLATE, (120, 90, 70), 0.25 + 0.25 * (i % 2)), outline=OUT)
    d.polygon(sc, fill=GROUND, outline=OUT)
    # acqua = tutto, poi terra con buchi... disegniamo terra ext e buchi acqua
    for L in LAND:
        for ring, col in ([(L["ext"], GROUND)] + [(h, WATER) for h in L.get("holes", [])]):
            for q in clipc(ring):
                d.polygon([cam.p(x, y) for x, y in q], fill=col)
    # parchi (da 1850 circa)
    if Y >= 1850:
        for r in PK:
            for q in clipc(r): d.polygon([cam.p(x, y) for x, y in q], fill=PARK)
    # strade
    for r in RD:
        if r.get("y", 0) > Y or r.get("rail"): continue
        try:
            ls = LineString(r["r"]).intersection(WIN)
        except Exception:
            continue
        for g in ([ls] if ls.geom_type == "LineString" else list(getattr(ls, "geoms", []))):
            if g.geom_type != "LineString" or g.is_empty: continue
            pts = [cam.p(x, y) for x, y in g.coords]
            d.line(pts, fill=ROAD, width=max(2, int(5 * k)), joint="curve")
    # onde sull'acqua (cartoon)
    # oggetti
    objs = []
    for b in B:
        if present(b, Y): objs.append(("b", b["r"], b["h"], ROOFS.get(b.get("k"), ROOFS["res"]), b.get("y", 0)))
    for b in HI:
        if present(b, Y): objs.append(("b", b["r"], b["h"], ROOFS["anc"], b.get("y", 0)))
    for p in LM:
        if present(p, Y) and p.get("t") == "prism":
            objs.append(("l", p["r"], p["z1"] - p.get("z0", 0), hexrgb(p["c"]), p.get("y", 0)))
    items = []
    for t, r, h, roof, y in objs:
        for q in clipc(r):
            cx_ = sum(p[0] for p in q) / len(q); cy_ = sum(p[1] for p in q) / len(q)
            items.append((cam.depth(cx_, cy_), q, h, roof, t))
    items.sort(key=lambda x: (-round(x[0]/3), x[2]))
    # ombre
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    for _, q, h, roof, t in items:
        off = h * 0.45
        sd.polygon([cam.p(x + off * 0.7, y - off * 0.7, 0) for x, y in q], fill=(60, 40, 50, 60))
    img.paste(sh, (0, 0), sh); d = ImageDraw.Draw(img, "RGBA")
    for _, q, h, roof, t in items:
        n = len(q)
        # muri
        for i in range(n):
            a, b = q[i], q[(i + 1) % n]
            ex, ey = b[0] - a[0], b[1] - a[1]
            nx, ny = ey, -ex  # normale (orientamento incerto)
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            # visibile se il punto medio e' piu' vicino alla camera del centro del poligono
            cx_ = sum(p[0] for p in q) / n; cy_ = sum(p[1] for p in q) / n
            if cam.depth(mx, my) > cam.depth(cx_, cy_) + 0.01: continue
            L = math.hypot(ex, ey) or 1
            sx = (mx - cx_); sy = (my - cy_)
            sg = 1 if (nx * sx + ny * sy) > 0 else -1
            nxx, nyy = sg * nx / L, sg * ny / L
            lum = 0.62 + 0.38 * max(0.0, nxx * -0.5 + nyy * -0.8)
            col = mix((120, 100, 100), WALL, lum) if t == "b" else mix((130, 115, 100), roof, 0.5 + 0.3 * lum)
            pa0, pb0 = cam.p(*a, 0), cam.p(*b, 0); pa1, pb1 = cam.p(*a, h), cam.p(*b, h)
            d.polygon([pa0, pb0, pb1, pa1], fill=col, outline=OUT)
        top = mix(roof, (255, 255, 255), 0.10) if t == "b" else mix(roof, (255, 255, 255), 0.25)
        d.polygon([cam.p(x, y, h) for x, y in q], fill=top, outline=OUT)
    # cornice piastra in primo piano
    return img


def font(sz, bold=True):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", sz)


def overlay(img, Y, sub=None):
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle((60, 70, W - 60, 150), 40, fill=(255, 255, 255, 240), outline=OUT, width=3)
    d.text((110, 110), "Notre-Dame, Paris", font=font(40), fill=OUT, anchor="lm")
    d.text((W - 110, 110), "200 m", font=font(32), fill=(200, 80, 60), anchor="rm")
    d.rounded_rectangle((60, H - 260, 420, H - 90), 36, fill=(255, 255, 255, 240), outline=OUT, width=3)
    d.text((240, H - 175), str(int(Y)), font=font(96), fill=OUT, anchor="mm")
    d.text((W - 60, H - 60), "Map data: OpenStreetMap contributors, ALPAGE", font=font(20, False), fill=OUT, anchor="rs")
    return img


if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    cam = Cam(35, 3.7)
    for Y in (1250, 1700, 1860, 2026):
        overlay(frame(Y, cam), Y).save(f"{out}/still_{Y}.png")
        print("ok", Y, flush=True)
