"""Fit the per-sector eclipse times (data/eclipse_times_by_sector.txt, from s03 printed output):
average of the two eclipses per sector, error = timing error (+) half the primary-secondary difference (spot
scale). Compares a steady period, a steadily changing period (parabola), a cubic, and parabola + one cycle.
Information only: no null or planted-orbit check was run, so the cycle fit is a lead, not a measurement."""
import json, numpy as np, os
H=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(H,'..','data')
R=[l.split() for l in open(os.path.join(D,'eclipse_times_by_sector.txt'))]
by={}
for sec,src,br,tm,oc,er in R: by.setdefault(int(sec),{})[br]=(float(tm),float(oc),float(er),src)
rows=[(s,d['pri'][0],(d['pri'][1]+d['sec'][1])/2,abs(d['pri'][1]-d['sec'][1])/2,np.hypot(d['pri'][2],d['sec'][2])/2,d['pri'][3])
      for s,d in sorted(by.items()) if 'pri' in d and 'sec' in d]
A=np.array([r[1:5] for r in rows]); t,y,h,e=A.T
spot=np.sqrt(np.mean(h**2)); sig=np.hypot(e,spot); x=(t-2600)/1000
res={'spot_scale_s':float(spot),'n_sectors':len(y)}
for deg,name in ((1,'steady_period'),(2,'steady_period_change'),(3,'cubic')):
    c=np.polyfit(x,y,deg,w=1/sig); r=y-np.polyval(c,x)
    res[name]=dict(chi2=float(np.sum((r/sig)**2)),dof=len(y)-deg-1,rms_s=float(np.std(r)))
best=None
for Po in np.exp(np.linspace(np.log(300),np.log(8000),3000)):
    X=np.vstack([np.ones_like(x),x,x**2,np.sin(2*np.pi*t/Po),np.cos(2*np.pi*t/Po)]).T
    co,*_=np.linalg.lstsq(X/sig[:,None],y/sig,rcond=None); chi=float(np.sum(((y-X@co)/sig)**2))
    if best is None or chi<best[0]: best=(chi,float(Po),float(np.hypot(co[3],co[4])))
res['parabola_plus_cycle']=dict(chi2=best[0],dof=len(y)-6,period_d=best[1],amplitude_s=best[2],periods_tried=3000)
res['rows']=[dict(sector=r[0],tmid_btjd=r[1],oc_mean_s=r[2],half_pri_minus_sec_s=r[3],err_s=r[4],source=r[5]) for r in rows]
json.dump(res,open(os.path.join(D,'eclipse_timing_summary.json'),'w'),indent=1)
print(json.dumps({k:v for k,v in res.items() if k!='rows'},indent=1))
