import json, sys, numpy as np
from transit import data, single
from prewhiten import prewhiten, TIC
import lccache as lc
def qlp_L():
    d=lc.lightcurve(TIC,'qlp'); s=np.asarray(d['sector']); m=np.isin(s,[89,90])
    f=np.asarray(d['det_flux'])[m]; t=np.asarray(d['time'])[m]; q=np.asarray(d['quality'])[m]
    return dict(t=t,f=f.astype(float),e=np.asarray(d['det_flux_err'])[m],q=np.where(np.isfinite(f)&(q==0),0,1),s=s[m].astype(int))
def plant(L,tc,depth=0.0070,dur=10.7/24):
    LL={k:np.array(v,copy=True) for k,v in L.items()}
    x=np.abs(LL['t']-tc)/(dur/2); LL['f']=LL['f']*(1-depth*np.clip((1-x)/0.15,0,1)); return LL
res={}
for name,L in [('spoc',data.load(TIC,'tess-spoc')),('qlp89-90',qlp_L())]:
    P,info=prewhiten(L)
    ev=single.search(P,thr=5.0); nu=single.search(P,sign=-1,thr=5.0)
    nullmax=max([e[3] for e in nu],default=5.0)
    print(name,'freqs',info); print(' real',[(round(e[0],2),e[1],round(e[2]*1e6),round(e[3],1),e[4]) for e in ev[:5]]); print(' flip',[(round(e[0],2),e[1],round(e[2]*1e6),round(e[3],1),e[4]) for e in nu[:5]])
    rs=np.random.default_rng(11); good=np.where((L['q']==0)&np.isfinite(L['f']))[0]; rec=[]
    for i in range(40):
        tc=float(L['t'][rs.choice(good)]); PP,_=prewhiten(plant(L,tc)); e2=single.search(PP,thr=5.0)
        hit=[e for e in e2 if abs(e[0]-tc)<0.3]; ses=max([e[3] for e in hit],default=0.0)
        rec.append(dict(tc=tc,ses=ses,depth=max([e[2] for e in hit],default=0.0),found=ses>max(nullmax,8.3)))
    k=sum(r['found'] for r in rec); print(' planted 0.7% x 10.7 h found',k,'/40 (above flipped max %.1f); median SES %.1f, median recovered depth %d ppm'%(max(nullmax,8.3),np.median([r['ses'] for r in rec]),np.median([r['depth'] for r in rec])*1e6))
    res[name]=dict(freqs=info,real=ev,null=nu,nullmax=nullmax,planted=rec,found=k)
json.dump(res,open('hunt_final.json','w'),default=float)
