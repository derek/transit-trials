# Time-averaging (beta) test: how much do residuals bin down slower than white noise on transit timescales?
# Delta-chi2 values from white-noise fits should be divided by beta^2 for a red-noise-robust version.
import numpy as np, json, tfit
F=json.load(open('../data/tfit_6000.json')); p=np.array([F[n][0] for n in ['t0','P','k','b','log_rho','q1','q2','jit30','jit10','jit200']])
r=tfit.f-tfit.model(p); t=tfit.t; out={}
for g,lab in enumerate(['30min','10min','200s']):
    m=tfit.grp==g; rr=r[m]; tt=t[m]; s1=np.std(rr); bet=[]
    for binh in (0.5,1.0,1.5,2.0):
        b=binh/24; k=np.floor((tt-tt[0])/b).astype(int); u,inv,c=np.unique(k,return_inverse=True,return_counts=True)
        mb=np.bincount(inv,rr)/c; ok=c>=max(2,int(0.7*b/np.median(np.diff(tt))))
        n=np.mean(c[ok]); exp=s1/np.sqrt(n)*np.sqrt(ok.sum()/(ok.sum()-1)); bet.append(np.std(mb[ok])/exp)
    out[lab]=dict(beta_by_bin=dict(zip(['0.5h','1h','1.5h','2h'],[float(x) for x in bet])),beta=float(np.median(bet)))
    print(lab,out[lab])
json.dump(out,open('../data/rednoise.json','w'),indent=1)
