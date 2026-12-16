"""Profili a fette dei monumenti di Lione (profile_stack) senza modello 3D pubblico ne' Overpass.
Fonti: sagoma e altezza dei muri da BD TOPO (data_lyon/buildings.json, campo h) dove l'edificio c'e' e l'altezza regge;
volumi aggiunti (torri, cupole, colonne, fusti) da quote DOCUMENTATE (vedi NOTE sotto, ogni voce porta la sua fonte).
Uso (radice repo, dopo `kit data lyon`): python3 tools/lyon_profiles.py  ->  cities/lyon/models/*_profile.json
Formato come cities/nyc/models/*_profile.json: {height_m, step, slices:[{z0,z1,r}], src, conf, note}."""
import json, math, os
from shapely.geometry import Polygon, Point
from shapely.affinity import rotate, scale, translate
from shapely.ops import unary_union

LAT0, LON0 = 45.7676, 4.8355
KX, KY = math.cos(math.radians(LAT0)) * 111320, 110540
L = lambda la, lo: ((lo - LON0) * KX, (la - LAT0) * KY)
B = None


def bld():
    global B
    if B is None: B = json.load(open('data_lyon/buildings.json'))
    return B


def fp(lat, lon, tol=40.0, pick='contain'):
    """edificio BD TOPO che contiene il punto (o il piu' vicino entro tol m). Ritorna (Polygon, h, y)."""
    P = Point(*L(lat, lon)); best = None
    for e in bld():
        r = e['r']
        if abs(r[0][0] - P.x) > 400 or abs(r[0][1] - P.y) > 400: continue
        pg = Polygon(r)
        if not pg.is_valid: pg = pg.buffer(0)
        d = pg.distance(P)
        if d <= tol and (best is None or d < best[0] or (d == best[0] and pg.area > best[1].area)): best = (d, pg, e['h'], e['y'])
    return best[1], best[2], best[3]


def osmfp(fn, wid):
    """sagoma (metri locali) di un way da un export Overpass locale 'out geom'"""
    d = json.load(open(fn)); els = d['elements'] if isinstance(d, dict) else d
    e = next(e for e in els if e['id'] == wid and e.get('geometry'))
    pg = Polygon([L(g['lat'], g['lon']) for g in e['geometry']])
    return pg if pg.is_valid else pg.buffer(0)


O4, OC = 'cities/lyon/orbit/osm/osm_monuments_4.json', 'cities/lyon/orbit/osm/osm_confluences.json'
O1, O2 = 'cities/lyon/orbit/osm/osm_monuments.json', 'cities/lyon/orbit/osm/osm_monuments_2.json'


def mrr(pg):
    """centro, lato lungo, lato corto, angolo (gradi) del lato lungo, del rettangolo minimo ruotato"""
    r = pg.minimum_rotated_rectangle; c = list(r.exterior.coords)[:4]
    e1 = (c[1][0] - c[0][0], c[1][1] - c[0][1]); e2 = (c[2][0] - c[1][0], c[2][1] - c[1][1])
    l1, l2 = math.hypot(*e1), math.hypot(*e2); e = e1 if l1 >= l2 else e2
    return (r.centroid.x, r.centroid.y), max(l1, l2), min(l1, l2), math.degrees(math.atan2(e[1], e[0]))


def box(cx, cy, Lx, Wy, ang): return translate(rotate(Polygon([(-Lx / 2, -Wy / 2), (Lx / 2, -Wy / 2), (Lx / 2, Wy / 2), (-Lx / 2, Wy / 2)]), ang, origin=(0, 0)), cx, cy)
def circ(cx, cy, r, n=24): return Point(cx, cy).buffer(r, resolution=max(2, n // 4))


class Stack:
    def __init__(s): s.sl = []
    def add(s, pg, z0, z1):
        if pg is None or pg.is_empty or z1 <= z0: return s
        for g in (pg.geoms if hasattr(pg, 'geoms') else [pg]):
            if g.area < 0.5: continue
            s.sl.append({'z0': round(z0, 2), 'z1': round(z1, 2), 'r': [[round(x, 2), round(y, 2)] for x, y in g.simplify(0.3).exterior.coords][:-1]})
        return s
    def taper(s, pg, z0, z1, k1, n=4, c=None):
        """da pg a pg*k1 (verso il centro c) in n gradini"""
        c = c or (pg.centroid.x, pg.centroid.y)
        for i in range(n):
            k = 1 + (k1 - 1) * (i + 0.5) / n
            s.add(scale(pg, k, k, origin=c), z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n)
        return s
    def save(s, path, **meta):
        H = max(q['z1'] for q in s.sl); d = {'height_m': round(H, 1), 'step': 3.0, 'slices': s.sl, **meta}
        os.makedirs(os.path.dirname(path), exist_ok=True); json.dump(d, open(path, 'w'))
        print(f"{os.path.basename(path)}: h={H:.0f} m, {len(s.sl)} fette")


def corners(pg, inset):
    (cx, cy), l, w, a = mrr(pg)
    pts = [(-(l / 2 - inset), -(w / 2 - inset)), (l / 2 - inset, -(w / 2 - inset)), (l / 2 - inset, w / 2 - inset), (-(l / 2 - inset), w / 2 - inset)]
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]


def main():
    M = 'cities/lyon/models/'
    # 1. Basilique de Fourviere: sagoma e muri BD TOPO (31 m); 4 torri ottagonali d'angolo ~48 m (doc.), cupolette; tetto a falde
    pg, h, y = fp(45.76228, 4.82259)
    s = Stack().add(pg, 0, 12).add(pg, 12, 24).add(pg.buffer(-0.6), 24, h)
    s.taper(pg.buffer(-3.0), h, h + 7, 0.55, n=3)
    for (x, yy) in corners(pg, 6.5):
        s.add(circ(x, yy, 5.6, 8), 0, 40).add(circ(x, yy, 5.9, 8), 40, 44)
        for i in range(4): s.add(circ(x, yy, 5.9 * (1 - (i + 0.5) / 4.6), 8), 44 + 2.2 * i, 44 + 2.2 * (i + 1))
    s.save(M + 'fourviere_bdtopo.json', src='BD TOPO (sagoma, h=31 m) + torri 4x ottagonali ~53 m da foto/descrizione S10', conf='medium', note='sagoma e muri reali BD TOPO; torri e cupolette parametriche (quote documentate in modo approssimato, non rilevate)')
    # 2. Saint-Jean: sagoma BD TOPO 21 m; navata piu' alta (documentata ~32 m), 2 torri di facciata sul lato Saona (~44 m)
    pg = osmfp(O1, 136200148); h = 21.0   # sagoma OSM; muri 21 m da BD TOPO
    (cx, cy), l, w, a = mrr(pg)
    nave = pg.intersection(box(cx, cy, l * 0.78, w * 0.46, a))
    s = Stack().add(pg, 0, 12).add(pg, 12, h).add(nave, h, 32).taper(nave.buffer(-1.0), 32, 39, 0.45, n=3)
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    for sg in (-1, 1):
        px, py = cx + sg * (l / 2 - 6) * ca, cy + sg * (l / 2 - 6) * sa
        if px > cx: continue   # facciata verso la Saona (ovest): una sola estremita'
        for off in (-1, 1):
            tx, ty = px - off * 7 * sa, py + off * 7 * ca
            s.add(box(tx, ty, 8.5, 8.5, a), 0, 40).taper(box(tx, ty, 8.5, 8.5, a), 40, 48, 0.4, n=3)
    s.save(M + 'saintjean_profile.json', src='BD TOPO (sagoma, h=21 m); navata 32 m e torri 44 m da S11 (descrizione)', conf='medium', note='sagoma reale BD TOPO; navata e torri parametriche; fasi 1180-1476 su 296 anni compresse nello zoom')
    # 3. Tour Part-Dieu 'Crayon': sagoma cilindrica BD TOPO (1597 m2; l'h=76 di BD TOPO e' sbagliata), 164 m totali (S9)
    pg, h, y = fp(45.76112, 4.85379); c = (pg.centroid.x, pg.centroid.y); r = math.sqrt(pg.area / math.pi)
    s = Stack()
    for z in range(0, 132, 12): s.add(circ(*c, r, 32), z, z + 12)
    s.add(circ(*c, r, 32), 132, 137)
    for i in range(9): s.add(circ(*c, max(0.8, r * (1 - (i + 0.5) / 8.0)), 32), 137 + 3 * i, 137 + 3 * (i + 1))
    s.save(M + 'partdieu_bdtopo.json', src='S9: 164 m, completata 1977; sagoma BD TOPO', conf='medium', note=f'cilindro r={r:.1f} m da area BD TOPO; punta a matita 137-164 m; altezza BD TOPO 76 m ignorata (contraddice S9)')
    # 4. Tour Incity: sagoma OSM (way 368018684, height 170 m, 39 piani); 202 m con la punta (S45)
    pg = osmfp(O2, 368018684); c = (pg.centroid.x, pg.centroid.y)
    s = Stack().add(pg, 0, 60).add(pg.buffer(-1.5), 60, 170).taper(pg.buffer(-3), 170, 202, 0.12, n=5)
    s.save(M + 'incity_profile.json', src='OSM way 368018684 (height 170 m, 39 livelli); punta fino a 202 m da S45', conf='medium', note='sagoma e 170 m da OSM; ultimi 32 m (punta) da S45, forma stimata; gradoni intermedi non modellati')
    # 5. Musee des Confluences: sagoma BD TOPO 7804 m2, h 18 m (2014); 'cristallo' alto ~40 m documentato [Likely]
    pg = osmfp(OC, 440270631); h = 18.0; (cx, cy), l, w, a = mrr(pg)   # sagoma OSM; 18 m = BD TOPO
    cr = box(cx - 0.18 * l * math.cos(math.radians(a)), cy - 0.18 * l * math.sin(math.radians(a)), 0.30 * l, 0.62 * w, a)
    s = Stack().add(pg.buffer(-5), 0, 9).add(pg, 9, h).taper(pg, h, h + 8, 0.7, n=2).taper(cr, 0, 40, 0.35, n=5)
    s.save(M + 'confluences_profile.json', src='OSM way 440270631 (sagoma, senza altezze) + BD TOPO 18 m + cristallo ~40 m [Likely]', conf='low', note='nuvola = sagoma BD TOPO rastremata, cristallo = prisma rastremato; le facciate vere (acciaio+vetro) non modellate')
    # 6. Tour metallique de Fourviere (1894, 85,9 m): 4 gambe che convergono, due piattaforme
    (tx, ty) = osmfp(O2, 45144233).centroid.coords[0]; s = Stack()
    n = 10
    for i in range(n):
        z0, z1 = 86 * i / n, 86 * (i + 1) / n; sp = 7.0 * (1 - (i + 0.5) / n) + 0.6
        s.add(unary_union([box(tx + sx * sp, ty + sy * sp, 1.0, 1.0, 0) for sx in (-1, 1) for sy in (-1, 1)]), z0, z1)
        if i in (3, 6): s.add(box(tx, ty, 2 * sp + 1.5, 2 * sp + 1.5, 0), z0, z0 + 1.5)
    s.save(M + 'tourmetal_profile.json', src='S2/Wikipedia: 85,9 m, 1892-94', conf='low', note='4 gambe piene al posto del traliccio; posizione stimata ~100 m a ovest della basilica')
    # 7. Hotel de Ville (1646-72): sagoma BD TOPO 23 m + beffroi centrale ~40 m (stimato)
    pg, h, y = fp(45.76761, 4.83491); (cx, cy), l, w, a = mrr(pg)
    s = Stack().add(pg, 0, h).taper(pg.buffer(-1.5), h, h + 7, 0.8, n=2).taper(box(cx, cy, 14, 10, a), h, 44, 0.6, n=4)
    s.save(M + 'hoteldeville_bdtopo.json', src='BD TOPO (sagoma, 23 m); beffroi stimato', conf='low', note='volume dell edificio reale; beffroi centrale e tetto mansardato stimati')
    # 8. Opera: sagoma OSM (way 10061086, height 42 m); corpo storico 20 m + volta Nouvel 1993 fino a 42 m
    pg = osmfp(O2, 10061086); (cx, cy), l, w, a = mrr(pg)
    s = Stack().add(pg, 0, 20)
    for i in range(7):
        k = math.cos(math.asin((i + 0.5) / 7.5)); s.add(box(cx, cy, l, w * k * 0.9, a), 20 + 22 / 7 * i, 20 + 22 / 7 * (i + 1))
    s.save(M + 'opera_profile.json', src='OSM way 10061086 (height 42 m)', conf='medium', note='sagoma e 42 m da OSM; corpo 1831 stimato a 20 m (tetto); la volta a botte vetrata e\' del 1993: la fase 1827-31 mostra il volume attuale')
    # 8b. Saint-Nizier (sagoma OSM, altezze documentate approssimate): navata 24 m, 2 torri di facciata 50 m con guglie fino a ~72 m
    pg = osmfp(O2, 60801683); (cx, cy), l, w, a = mrr(pg); ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    s = Stack().add(pg, 0, 24).taper(pg.buffer(-2), 24, 33, 0.5, n=3)
    for sg in (-1, 1):
        px, py = cx + (-(l / 2 - 5)) * ca, cy - (l / 2 - 5) * sa
        tx, ty = px - sg * (w / 2 - 6) * sa, py + sg * (w / 2 - 6) * ca
        s.add(box(tx, ty, 8, 8, a), 0, 50).taper(box(tx, ty, 8, 8, a), 50, 72, 0.08, n=6)
    s.save(M + 'stnizier_profile.json', src='OSM way 60801683 (sagoma); altezze stimate', conf='low', note='sagoma da OSM; navata 24 m e torri/guglie 50-72 m stimate; quale estremita\' e\' la facciata e\' indovinato (ovest)')
    # 8c. Ainay: sagoma OSM, navata 19 m, campanile ~35 m (stimati)
    pg = osmfp(O2, 82254733); (cx, cy), l, w, a = mrr(pg)
    s = Stack().add(pg, 0, 19).taper(pg.buffer(-1.5), 19, 25, 0.6, n=2).add(box(cx, cy, 9, 9, a), 19, 38).taper(box(cx, cy, 9, 9, a), 38, 44, 0.3, n=2)
    s.save(M + 'ainay_profile.json', src='OSM way 82254733 (sagoma); altezze stimate', conf='low', note='sagoma da OSM; navata e campanile (sulla crociera) stimati')
    # 9. Hotel-Dieu: sagoma BD TOPO (18.207 m2); cupola ~40 m (stimata)
    pg = osmfp(O4, 654805094); h = 24.0; (cx, cy), l, w, a = mrr(pg)   # sagoma OSM; 24 m da BD TOPO
    s = Stack().add(pg, 0, h); dm = circ(cx, cy, 13, 24); s.add(dm, h, h + 14)
    for i in range(5): s.add(circ(cx, cy, 13 * math.cos(math.asin((i + 0.5) / 5.4)), 24), h + 14 + 2.4 * i, h + 14 + 2.4 * (i + 1))
    s.save(M + 'hoteldieu_profile.json', src='OSM way 654805094 (sagoma storica); 24 m BD TOPO; cupola stimata', conf='low', note='sagoma OSM; muri 24 m da BD TOPO; cupola di Soufflot stimata e centrata sul baricentro (puo\' non coincidere con la vera)')
    # 10. Palais de Justice (1835-42): sagoma BD TOPO 20 m + peristilio di 24 colonne (S: Wikipedia, 24 colonne corinzie)
    pg = osmfp(O4, 68308931); h = 20.0; (cx, cy), l, w, a = mrr(pg)   # sagoma OSM (way 68308931); 20 m BD TOPO
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    s = Stack().add(pg, 0, h)
    for wid in range(474692833, 474692839): s.add(osmfp(O4, wid), 0, 17)   # 6 piccoli rettangoli OSM: avancorpi
    nx, ny = -sa, ca; sgn = 1 if (cx + nx * w / 2) > cx and nx > 0 else -1   # lato verso la Saona (est: x maggiore)
    if nx < 0: sgn = -1
    fx, fy = cx + sgn * nx * (w / 2 + 2.5), cy + sgn * ny * (w / 2 + 2.5); span = min(l * 0.8, 70.0)
    cols = []
    for i in range(24):
        u = -span / 2 + span * i / 23; cols.append(circ(fx + u * ca, fy + u * sa, 0.9, 8))
    s.add(unary_union(cols), 0, 14).add(box(fx, fy, span + 2, 5.5, a), 14, 17).taper(box(fx, fy, span + 2, 5.5, a), 17, 21, 0.4, n=2)
    s.save(M + 'justice_profile.json', src='BD TOPO (sagoma 20 m); 24 colonne documentate', conf='medium', note='sagoma reale; peristilio di 24 colonne (numero documentato) sul fronte verso la Saona; frontone semplificato')


if __name__ == '__main__': main()
