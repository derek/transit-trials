import os; WORK=os.environ.get('T3_WORK','work')   # scratch folder for inputs/outputs (see ../README.md)
import sys,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, photodyn as PD, fitlc as F, priors as PR
m=F.m; N=PD.NAMES; mode=sys.argv[1]
best=json.load(open(WORK+'/fit_best.json')); p={k:best[k] for k in N}
pr=lambda q: PR.prior(q,N)
if mode=='noprior': m.u=(0.47,0.19); pr=None
elif mode=='ld_sun': m.u=(0.30,0.27)
elif mode=='ld_cool': m.u=(0.55,0.15)
elif mode=='loose': m.u=(0.47,0.19); pr=lambda q: PR.prior(q,N,sR=0.16,sF=0.56,sL=0.64)
for it in range(3): p,r=F.fit(p,list(N),prior=pr,max_nfev=200)
q=[p[n] for n in N]; c2=float(np.sum(m.resid(q)**2))
rad=np.radians; mut=np.degrees(np.arccos(np.cos(rad(p['i1']))*np.cos(rad(p['i2']))+np.sin(rad(p['i1']))*np.sin(rad(p['i2']))*np.cos(rad(p['O2']))))
out=dict(mode=mode,chi2=c2,mutual=float(mut),e2=p['h2']**2+p['k2']**2,**p)
json.dump(out,open(WORK+f'/sens_{mode}.json','w'),indent=1)
print(mode,'chi2',round(c2,1),{k:round(out[k],4) for k in ['m1','m2','m3','R1','R2','fr','l3','P2','e2','i2','O2','mutual']},flush=True)
