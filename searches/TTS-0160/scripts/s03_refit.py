"""Information only (model chosen after seeing the Gaia times): does any parabola + one repeating cycle fit the
TESS sector times and the two Gaia DR4 epochs together? Same period grid as TTS-0091 (3,000 periods, 300-8000 d).
Usage: python3 s03_refit.py TTS0091_TIMES GAIA_TIMING_JSON OUT_JSON"""
import sys, json, numpy as np
tt, gj, out = sys.argv[1:4]
R=[l.split() for l in open(tt)]; by={}
for sec,src,br,tm,o,e in R: by.setdefault(int(sec),{})[br]=(float(tm),float(o),float(e))
rows=[(d['pri'][0],(d['pri'][1]+d['sec'][1])/2,abs(d['pri'][1]-d['sec'][1])/2,np.hypot(d['pri'][2],d['sec'][2])/2) for s,d in sorted(by.items()) if 'pri' in d and 'sec' in d]
t,y,h,e=np.array(rows).T; spot=np.sqrt(np.mean(h**2)); sig=np.hypot(e,spot)
G=json.load(open(gj))
for k in ('gaia_first_half','gaia_second_half'):
    t=np.r_[t,G[k]['btjd_mid']]; y=np.r_[y,G[k]['oc_s']]; sig=np.r_[sig,np.hypot(G[k]['err_s'],spot)]
x=(t-2600)/1000; res={'n_points':len(y)}
for deg,name in ((2,'steady_period_change'),(3,'cubic')):
    c=np.polyfit(x,y,deg,w=1/sig); r=y-np.polyval(c,x); res[name]=dict(chi2=float(np.sum((r/sig)**2)),dof=len(y)-deg-1)
best=None
for Po in np.exp(np.linspace(np.log(300),np.log(8000),3000)):
    X=np.vstack([np.ones_like(x),x,x**2,np.sin(2*np.pi*t/Po),np.cos(2*np.pi*t/Po)]).T
    co,*_=np.linalg.lstsq(X/sig[:,None],y/sig,rcond=None); chi=float(np.sum(((y-X@co)/sig)**2))
    if best is None or chi<best[0]: best=(chi,float(Po),float(np.hypot(co[3],co[4])))
res['parabola_plus_cycle']=dict(chi2=best[0],dof=len(y)-6,period_d=best[1],amplitude_s=best[2])
Po=1871.2256550335217
X=np.vstack([np.ones_like(x),x,x**2,np.sin(2*np.pi*t/Po),np.cos(2*np.pi*t/Po)]).T
co,*_=np.linalg.lstsq(X/sig[:,None],y/sig,rcond=None)
res['parabola_plus_1871d_cycle']=dict(chi2=float(np.sum(((y-X@co)/sig)**2)),dof=len(y)-5,amplitude_s=float(np.hypot(co[3],co[4])))
json.dump(res,open(out,'w'),indent=1); print(json.dumps(res,indent=1))
