import sys,json,time,pickle; sys.path.insert(0,'.')
import numpy as np
from kit import vantage_kit as V, drone_kit as DK
M=V.CityMask('data_marseille'); dem=DK.load_dem('data_marseille')
sc=json.load(open('/tmp/claude-0/s0/schedule_marseille.json'))
Y=np.array(sc['years'],float); yat=lambda t: float(np.interp(t,Y[:,0],Y[:,1]))
stays=[dict(t0=a,t1=b,x=x,y=y,name=n) for a,b,x,y,n in sc['drone']['stays'] if n!='finale']
cfg=V.cfg_of({})
t=time.time(); ts,P,L,info=V.plan(M,dem,yat,sc['duration'],sc['title_t'],-600.0,stays,cfg); print('plan',time.time()-t)
pickle.dump((ts,P,L,info),open('/tmp/claude-0/plan.pkl','wb'))
tab=info['tab']
for i in range(0,len(tab['y']),12): print(tab['y'][i],round(tab['D'][i]),tab['T'][i,:2].round(),round(tab['el'][i],1),round(tab['share'][i],2))
for t_ in (0,5,10,20,60,120,200,300,400,500,600,677): i=int(t_*24); print(t_,round(yat(ts[i])),'P',P[i].round(),'L',L[i].round(),'D',round(info['D'][i]),'el',round(info['el'][i],1))
