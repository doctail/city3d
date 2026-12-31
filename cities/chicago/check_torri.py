import json,csv,re,math,collections
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
from pyproj import Transformer
exec(open('check_cook.py').read().split("random.seed(1)")[0])
T=Transformer.from_crs(4326,3435,always_xy=True)
F=json.load(open('d/g.geojson'))['features']; F=[f for f in F if f['geometry']]
GG=[shape(f['geometry']) for f in F]; tree=STRtree(GG)
def n(s):
    try:return float(re.sub(r'[^\d.]','',str(s).split(';')[0]) or 0)
    except:return 0
O=[]
for e in json.load(open('d/osm.json'))['elements']:
    t=e['tags'];c=e.get('center')
    if not c or t.get('building')=='construction':continue
    h=n(t.get('height'));l=n(t.get('building:levels'))
    O.append(dict(name=t.get('name',''),h=h or l*3.3,l=l,sd=(re.findall(r'(?:18|19|20)\d\d',t.get('start_date',''))or[''])[0],part='building:part' in t and 'building' not in t,lat=c['lat'],lon=c['lon']))
# una torre per punto: piu' alta entro 40 m
O.sort(key=lambda o:(o['part'],-o['h']));U=[]
for o in O:
    o['x'],o['y']=T.transform(o['lon'],o['lat'])
    d=next((u for u in U if math.hypot(u['x']-o['x'],u['y']-o['y'])<130),None)
    if d:
        d['sd']=d['sd'] or o['sd']; d['h']=max(d['h'],o['h'])
    else:U.append(o)
for o in U:
    p=Point(T.transform(o['lon'],o['lat']))
    ids=[i for i in tree.query(p.buffer(60)) if GG[i].area and True]
    # tree in gradi: ricerca con raggio ~25 m
    pg=Point(o['lon'],o['lat']); ids=[i for i in tree.query(pg.buffer(0.0003)) if GG[i].distance(pg)<0.00025]
    P=[F[i]['properties'] for i in ids]
    best=max(P,key=lambda q:n(q.get('stories')),default=None)
    k=lot({'x':o['x'],'q':o['y']},200); o['cook']=Y.get(k,0)
    o['st']=n(best.get('stories')) if best else None
    o['yb']=int(n(best.get('year_built'))) if best else 0
    o['cat']='assente' if best is None else ('ok' if o['st']*3.3>=0.5*o['h'] else 'bassa')
    o['anno']=int(o['sd'] or 0) or o['yb'] or o['cook']
print('torri OSM >=~90 m:',len(U),collections.Counter(o['cat'] for o in U))
new=[o for o in U if int(o['sd'] or o['cook'] or o['yb'] or 0)>=2009]
print('dal 2009:',len(new),collections.Counter(o['cat'] for o in new),'senza alcun anno:',sum(not o['anno'] for o in U))
for o in sorted(new,key=lambda o:-o['h']): print(f"{o['name'][:34]:34} {o['h']:.0f}m start={o['sd']} cook={o['cook']} sagoma={o['yb']}/{o['st']} {o['cat']}")
json.dump([{k:o[k] for k in('name','lat','lon','h','anno','sd','cat')} for o in U],open('d/torri.json','w'),indent=0)
bad=[o for o in U if o['cat']!='ok']
print('--- non ok piu\' alte'); [print(f"{o['name'][:34]:34} {o['h']:.0f}m {o['anno']} {o['cat']} st={o['st']}") for o in sorted(bad,key=lambda o:-o['h'])[:15]]
print('--- anno discordante start vs sagoma >5:',sum(1 for o in U if o['sd'] and o['yb'] and abs(int(o['sd'])-o['yb'])>5),'su',sum(1 for o in U if o['sd'] and o['yb']))
