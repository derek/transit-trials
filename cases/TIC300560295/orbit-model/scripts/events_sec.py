import os; WORK=os.environ.get('T3_WORK','work')   # scratch folder for inputs/outputs (see ../README.md)
import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import events as ev
df=pd.read_csv(WORK+'/events_free.csv')
c=np.polyfit(df.k,df.tc,1); P=c[0]
oc=df.tc-np.polyval(c,df.k)
t=ev.t
ks=np.arange(np.floor((t.min()-c[1])/P)-1,np.ceil((t.max()-c[1])/P)+1)
rows=[]
TAU=0.0547
for k in ks:
    tlin=c[1]+(k+0.8105)*P; tc0=tlin+np.interp(tlin,df.tc,oc)
    # coarse grid search in tc for robustness (shallow eclipse)
    best=None
    for dt in np.arange(-0.06,0.0601,0.01):
        r=ev.fit_event(tc0+dt,p0=(1.9,TAU),fix_tau=TAU)
        if r is None: continue
        if abs(r['tc']-tc0)>0.1 or r['b']>=2: continue
        if best is None or r['chi2r']<best['chi2r']: best=r
    if best is None: continue
    best['k']=int(k); best['tlin']=tlin; rows.append(best)
d=pd.DataFrame(rows); d['oc_min']=(d.tc-d.tlin)*1440; d['e_tc_min']=d.e_tc*1440
d.to_csv(WORK+'/events_sec.csv',index=False)
print(len(d)); print(d[['k','tc','oc_min','e_tc_min','b','e_b','depth','chi2r','sec']].round(4).to_string())
