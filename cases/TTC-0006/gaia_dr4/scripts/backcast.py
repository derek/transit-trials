import sys, os, json, csv
OM='/home/user/transit-trials/cases/TTC-0006/orbit-model'
sys.path.insert(0, os.path.join(OM,'scripts'))
import numpy as np, pandas as pd, photodyn as PD
sys.argv=['x',OM,'/tmp']; 
src=open('/mnt/project-files/zenodo-carousel/upload/code/eclipse_forecast.py').read()
src=src.split('best = json.load')[0]       # reuse events() only
exec(src)
best=json.load(open(os.path.join(OM,'data','best_fit.json'))); pb=[best[n] for n in PD.NAMES]
E=pd.read_csv('dl/ep_5268829762908402560.csv'); E=E[np.isfinite(E.g_flux)]
t=(E.g_obs_time+2455197.5-18.6/86400-2457000).values
ks=np.arange(int(np.floor((t.min()-KREF)/best['P1']))-27-1, int(np.ceil((t.max()-KREF)/best['P1']))-27+2)
rows=list(csv.DictReader(open(os.path.join(OM,'data','posterior_samples_thinned.csv'))))
rng=np.random.default_rng(20261202); pick=rng.choice(len(rows),60,replace=False)
res={}
for kind in ('pri','sec'):
    A=[events([float(rows[i][n]) for n in PD.NAMES], ks, kind) for i in pick]
    T=np.array([a[:,0] for a in A]); D=np.array([a[:,1] for a in A])
    res[kind]=(np.median(T,0), np.percentile(T,2.5,0), np.percentile(T,97.5,0), np.median(D,0))
f=E.g_flux.values; 
out=[]
for j,tj in enumerate(t):
    for kind,(Tm,Tlo,Thi,Dm) in res.items():
        i=np.argmin(np.abs(Tm-tj)); off=(tj-Tm[i])*24
        out.append(dict(btjd=tj, kind=kind, off_h=off, spread_h=(Thi[i]-Tlo[i])*24, model_depth=Dm[i], flux=f[j]))
O=pd.DataFrame(out); O.to_csv('carousel_backcast_matches.csv',index=False)
far=O.groupby('btjd').off_h.apply(lambda x: np.abs(x).min()>2.5)
clean=far[far].index; med=np.median(E.g_flux.values[np.isin(t,clean)]); sc=1.4826*np.median(np.abs(E.g_flux.values[np.isin(t,clean)]/med-1))
print('clean points',len(clean),'scatter',round(sc,5))
near=O[np.abs(O.off_h)<1.6].copy(); near['depth_meas']=1-near.flux/med; near['sigma']=near.depth_meas/sc
print(near.round(4).to_string())
