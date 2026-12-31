# sc.html = https://www.skyscrapercenter.com/city/chicago (nella cartella corrente)
import json,re,collections,csv,sys
t=open('sc.html').read(); i=t.find('let buildings = [')+len('let buildings = ')
L,_=json.JSONDecoder().raw_decode(t[i:])
print(len(L), collections.Counter(b.get('status') for b in L))
print([k for k in L[0] if re.search('complet|start|status|year|propos',k)])
b=L[0]; print({k:b[k] for k in b if re.search('complet|start|status|year',k) and k!='linked_building_completed'})
with open(sys.argv[1] if len(sys.argv)>1 else 'torri_ctbuh.csv','w') as f:
    w=csv.writer(f); w.writerow(['nome','lat','lon','altezza_m','anno'])
    for b in L:
        if b['status']=='COM' and b.get('completed') and b.get('latitude'):
            w.writerow([b['name_intl'],b['latitude'],b['longitude'],b.get('height_architecture') or '',b['completed']])
