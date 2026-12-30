# corridoi autostrade (OSM motorway, solo su terra) -> history.gutting: corridoi.py o_roads.json gut.json land.json
import json,math,sys
from shapely.geometry import LineString
from shapely.ops import unary_union
KX=math.cos(math.radians(41.8819))*111320;KY=110540
L=[]
for e in json.load(open(sys.argv[1]))['elements']:
    if e.get('tags',{}).get('highway') in('motorway','motorway_link') and 'geometry' in e:
        g=LineString([((n['lon']+87.6278)*KX,(n['lat']-41.8819)*KY) for n in e['geometry']])
        if math.hypot(*g.coords[0])<10000: L.append(g.buffer(65,cap_style=2))
U=unary_union(L).simplify(8)
out=[]
from shapely.geometry import box
T=[q for ix in range(-20,20) for iy in range(-20,20) for q in [U.intersection(box(ix*500,iy*500,(ix+1)*500,(iy+1)*500))] if not q.is_empty]
P=[p for t in T for p in getattr(t,'geoms',[t]) if p.geom_type=='Polygon']
LAND=unary_union([__import__('shapely').Polygon(l['ext'],l.get('holes') or []).buffer(0) for l in json.load(open(sys.argv[3]))]).buffer(-8)
P=[p for q in P for c in [q.intersection(LAND)] for p in getattr(c,'geoms',[c]) if p.geom_type=='Polygon' and not p.is_empty]
for i,p in enumerate(P):
    assert not p.interiors or max(__import__('shapely').Polygon(h).area for h in p.interiors)<80000
    if p.area>3000: out.append([f'Expressway corridor {i+1} (homes before 1960)',1960.0,[[round(41.8819+y/KY,5),round(-87.6278+x/KX,5)] for x,y in p.exterior.coords]])
json.dump(out,open(sys.argv[2],'w'));print(len(out),'corridoi')
