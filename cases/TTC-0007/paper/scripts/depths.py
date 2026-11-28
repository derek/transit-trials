# Depth consistency across observing seasons and cadences (fixed shape, fit only a depth scale per group).
import numpy as np, json, tfit
F=json.load(open('../data/tfit.json')); p=np.array([F[n][0] for n in ['t0','P','k','b','log_rho','q1','q2','jit30','jit10','jit200']])
z=np.load('../../falsify/data/lc_psf_det.npz'); P0,T00,D=11.718181,1329.5262,1.40/24
sec=z['s'][np.abs((((z['t']-T00)/P0+0.5)%1-0.5)*P0)<4*D]
m=tfit.model(p); dip=1-m; sig2=tfit.e**2+p[7:][tfit.grp]**2
groups={'S1-S13 (2018-19, 30 min)':(sec<=13),'S27-S39 (2020-21, 10 min)':(sec>=27)&(sec<=39),'S61-S69 (2023, 200 s)':(sec>=61)&(sec<=69),'S87-S98 (2024-25, 200 s, held out)':sec>=87}
out={}; vals=[]
for k,g in groups.items():
    w=dip[g]**2/sig2[g]; a=np.sum((1-tfit.f[g])*dip[g]/sig2[g])/np.sum(w); e=1/np.sqrt(np.sum(w))
    out[k]=dict(scale=float(a),err=float(e),depth_pct=float(a*F['depth_k2'][0]*100),depth_err_pct=float(e*F['depth_k2'][0]*100)); vals.append((a,e))
    print(k,out[k])
v=np.array(vals); mu=np.sum(v[:,0]/v[:,1]**2)/np.sum(1/v[:,1]**2); chi=np.sum(((v[:,0]-mu)/v[:,1])**2)
from scipy.stats import chi2 as C
out['chi2']=float(chi); out['dof']=len(v)-1; out['p']=float(C.sf(chi,len(v)-1)); print('chi2 %.1f dof %d p %.3f'%(chi,len(v)-1,out['p']))
json.dump(out,open('../data/depths.json','w'),indent=1)
