import csv,collections,math,json,urllib.request
R=list(csv.DictReader(open('d/b.csv')))
def num(s):
    try:return float(s)
    except:return 0
for r in R:
    y=int(num(r['year_built'])); r['y']=y if 1800<=y<=2026 else 0
    r['a']=num(r['bldg_sq_fo']); r['s']=max(num(r['stories']),num(r['no_stories']))
    r['x']=num(r['x_coord']); r['q']=num(r['y_coord'])
def rep(n,L):
    if L: print(f"{n}: {len(L)} con_anno {100*sum(r['y']>0 for r in L)/len(L):.1f}%")
rep('tutti',R)
for k in ('bldg_statu','non_standa'):
    for v,c in collections.Counter(r[k] for r in R).most_common(8): rep(f'{k}={v!r}',[r for r in R if r[k]==v])
for lo,hi in [(0,1),(1,500),(500,800),(800,1500),(1500,3000),(3000,10000),(10000,1e12)]:
    rep(f'sqft {lo}-{hi}',[r for r in R if lo<=r['a']<hi])
for lo,hi in [(0,1),(1,2),(2,4),(4,10),(10,999)]:
    rep(f'piani {lo}-{hi}',[r for r in R if lo<=r['s']<hi])
m=[r for r in R if not r['y']]
print('mancanti',len(m),'senza sqft e piani',sum(r['a']==0 and r['s']==0 for r in m),'no coord',sum(r['x']==0 for r in m))
# principali = quelli con sqft>=800 oppure piani>=2
M=[r for r in R if r['a']>=800 or r['s']>=2]; rep('principali(>=800sqft o >=2 piani)',M)
# recuperabili dal vicinato: mediana dei 8 vicini con anno
known=collections.defaultdict(list)
for r in R:
    if r['y'] and r['x']: known[(int(r['x']//500),int(r['q']//500))].append(r)
def near(r):
    cx,cy=int(r['x']//500),int(r['q']//500)
    L=[k for i in(-1,0,1) for j in(-1,0,1) for k in known.get((cx+i,cy+j),[]) if k is not r]
    return sorted(L,key=lambda k:(k['x']-r['x'])**2+(k['q']-r['q'])**2)[:8]
import random,statistics
random.seed(1)
S=random.sample([r for r in R if r['y'] and r['x']],5000)
e=[]
for r in S:
    n=near(r)
    if n:e.append(abs(statistics.median(k['y'] for k in n)-r['y']))
e.sort(); print('errore vicinato (anni) mediana',e[len(e)//2],'p75',e[len(e)*3//4],'p90',e[len(e)*9//10])
h=collections.Counter(r['y']//10*10 for r in R if r['y']); print(sorted(h.items()))

print('--- area')
A={}
for r in csv.DictReader(open('d/s.csv')): A[r['bldg_id']]=(num(r['shape_area']),r['bldg_name1'])
for n,L in (('con anno',[r for r in R if r['y']]),('mancanti',m)):
    a=sorted(A[r['bldg_id']][0] for r in L if A.get(r['bldg_id'],(0,))[0]>0)
    if a: print(n,len(a),'area p10/50/90/99',[round(a[int(len(a)*p)]) for p in(.1,.5,.9,.99)])
for t in(600,800,1500,5000):
    print('mancanti area>=',t,sum(A.get(r['bldg_id'],(0,))[0]>=t for r in m),'con anno',sum(A.get(r['bldg_id'],(0,))[0]>=t for r in R if r['y']))
# State Plane IL East ft: centro Loop circa x=1176000 y=1900000
C=[r for r in R if math.hypot(r['x']-1176000,r['q']-1900000)<16404]
rep('centro 5km',C); rep('centro 5km principali',[r for r in C if r['a']>=800 or r['s']>=2])
rep('centro 5km piani>=10',[r for r in C if r['s']>=10])
big=sorted([r for r in m if r['s']>=20 or A.get(r['bldg_id'],(0,))[0]>=30000],key=lambda r:-A.get(r['bldg_id'],(0,))[0])
print('grandi senza anno',len(big))
h=collections.Counter(r['y'] for r in R if r['y']>=2000); print(sorted(h.items()))
for k in('willis','sears','hancock','tribune','wrigley','trump','aqua','marina city','water tower'):
    for r in R:
        nm=A.get(r['bldg_id'],(0,''))[1]
        if k in nm.lower(): print(k,'|',nm,r['y'],r['s'])

print('--- vicino')
sm=[r for r in m if 0<A.get(r['bldg_id'],(0,))[0]<800 and r['x']]
d=[]
for r in random.sample(sm,5000):
    n=near(r); d.append(math.hypot(n[0]['x']-r['x'],n[0]['q']-r['q']) if n else 1e9)
print('piccoli senza anno',len(sm),'con edificio datato entro 100 ft %.0f%%'%(100*sum(v<=100 for v in d)/len(d)),'entro 200 ft %.0f%%'%(100*sum(v<=200 for v in d)/len(d)))
