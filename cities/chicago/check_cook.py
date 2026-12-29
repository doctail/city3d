exec(open('check_anni.py').read().split("print('--- area')")[0].split("def rep")[0])
import csv,collections,math,random,re
def num(s):
    try:return float(s)
    except:return 0
area={r['bldg_id']:num(r['shape_area']) for r in csv.DictReader(open('d/s.csv'))}
Y={}
def add(p,y):
    y=int(num(y)); k=re.sub(r'\D','',p)[:10]
    if 1830<=y<=2026 and len(k)==10: Y[k]=min(y,Y.get(k,9999))
for f in('res','con'):
    for r in csv.DictReader(open(f'd/{f}.csv')): add(r['pin'],r['char_yrblt'])
for r in csv.DictReader(open('d/com.csv')):
    for p in (r['keypin']+','+r['pins']).split(','): add(p.strip(),r['yearbuilt'])
P={}
for r in csv.DictReader(open('d/par.csv')):
    if num(r['x_3435']): P[r['pin10']]=(num(r['x_3435']),num(r['y_3435']))
G=collections.defaultdict(list)
for k,(x,y) in P.items(): G[(int(x//300),int(y//300))].append((x,y,k))
print('particelle',len(P),'con anno Cook',sum(k in Y for k in P))
def lot(r,R=150):
    cx,cy=int(r['x']//300),int(r['q']//300); b=None
    for i in(-1,0,1):
        for j in(-1,0,1):
            for x,y,k in G.get((cx+i,cy+j),[]):
                d=(x-r['x'])**2+(y-r['q'])**2
                if d<=R*R and (b is None or d<b[0]): b=(d,k)
    return b[1] if b else None
random.seed(1)
K=[r for r in R if r['y'] and area.get(r['bldg_id'],0)>=800 and r['x']]
M=[r for r in R if not r['y'] and area.get(r['bldg_id'],0)>=800 and r['x']]
for R0 in(40,80,150):
    e=[];S=random.sample(K,20000)
    for r in S:
        k=lot(r,R0)
        if k in Y:e.append(abs(Y[k]-r['y']))
    e.sort()
    got=sum(lot(r,R0) in Y for r in M)
    print(f'raggio {R0}: verifica copre {100*len(e)/len(S):.0f}% errore mediana {e[len(e)//2]} p75 {e[len(e)*3//4]} p90 {e[len(e)*9//10]} | recupera {got}/{len(M)} ({100*got/len(M):.0f}%)')
for n in('WRIGLEY BUILDING','MARINA CITY','WATER TOWER','SHEDD AQUARIUM'):
    names={r['bldg_id']:r['bldg_name1'] for r in csv.DictReader(open('d/s.csv'))}
    for r in R:
        if names.get(r['bldg_id'])==n and not r['y']:
            k=lot(r,150); print(n,'Cook:',Y.get(k))
