import re, sys, json
src, x0, y0, R, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
pl = re.compile(r'<gml:posList>([^<]+)</gml:posList>')
res = []; buf = []; inb = False
for line in open(src, encoding="utf-8", errors="ignore"):
    if '<core:cityObjectMember>' in line: inb = True; buf = []
    if inb: buf.append(line)
    if '</core:cityObjectMember>' in line and inb:
        inb = False; t = ''.join(buf)
        polys = []; xs = []; ys = []
        for m in pl.finditer(t):
            v = list(map(float, m.group(1).split()))
            pts = [(v[i], v[i+1], v[i+2]) for i in range(0, len(v) - 2, 3)]
            polys.append(pts)
            xs += [p[0] for p in pts]; ys += [p[1] for p in pts]
        if not xs: continue
        if max(xs) < x0 - R or min(xs) > x0 + R or max(ys) < y0 - R or min(ys) > y0 + R: continue
        bid = re.search(r'name="BIN">\s*<gen:value>(\d+)', t)
        kinds = re.findall(r'<bldg:(GroundSurface|WallSurface|RoofSurface)', t)
        res.append({"bin": bid.group(1) if bid else None, "n": len(polys), "bbox": [min(xs), min(ys), max(xs), max(ys)], "zmax": max(p[2] for q in polys for p in q), "polys": polys})
json.dump(res, open(out, "w"))
print(len(res), [ (r["bin"], r["n"], round(r["zmax"])) for r in sorted(res, key=lambda r: -r["zmax"])[:5]])
