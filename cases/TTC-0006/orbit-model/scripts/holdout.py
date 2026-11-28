"""Predict-the-future test: fit the model using only eclipses up to 2023 (sectors 1-69), then compare its
forecast with the 2025-26 eclipses (sectors 88-98) it never saw. Also a no-third-star fit for reference."""
import os; WORK=os.environ.get('T3_WORK','work')   # scratch folder for inputs/outputs (see ../README.md)
import sys,time,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, photodyn as PD, fitlc as F, priors as PR
m=F.m; N=PD.NAMES; m.u=(0.47,0.19)
ALL=list(N); pr=lambda q: PR.prior(q,N)
best=json.load(open(WORK+'/fit_best.json')); best={k:best[k] for k in N}
full=(m.t.copy(),m.f.copy(),m.e.copy(),m.w.copy())
late=m.cen[m.w]>3500
out={}
# --- (1) hold-out
m.t,m.f,m.e,m.w=[a[~late] for a in full]
p=dict(best)
for it in range(3): p,r=F.fit(p,ALL,prior=pr,max_nfev=200)
m.t,m.f,m.e,m.w=full
q=[p[n] for n in N]; res=m.resid(q)
c_train=float(np.sum(res[~late]**2)); c_test=float(np.sum(res[late]**2)); n_test=int(late.sum())
resb=m.resid([best[n] for n in N]); c_test_best=float(np.sum(resb[late]**2))
# per-eclipse timing/depth of the forecast against the held-out windows: fit a time shift and depth scale per window
fl=m.flux(q); rows=[]
for j in np.unique(m.w[late]):
    w=m.w==j; t=m.t[w]; d=1-m.f[w]; e=m.e[w]
    best_s=None
    for sh in np.arange(-20,20.01,0.25)/1440:
        mod=1-m.flux(q,t=t-sh,w=m.w[w]); a=np.sum(mod*d)/np.sum(mod*mod); c=np.sum(((d-a*mod)/e)**2)
        if best_s is None or c<best_s[0]: best_s=(c,sh*1440,a)
    rows.append((int(j),int(m.typ[j]),float(m.cen[j]),best_s[1],best_s[2]))
rows=np.array(rows)
out['holdout']=dict(params=p,chi2_train=c_train,chi2_test=c_test,n_test=n_test,chi2_test_fullfit=c_test_best,
    pri_time_err_min=dict(mean=float(rows[rows[:,1]==0,3].mean()),rms=float(np.sqrt(np.mean(rows[rows[:,1]==0,3]**2)))),
    sec_time_err_min=dict(mean=float(rows[rows[:,1]==1,3].mean()),rms=float(np.sqrt(np.mean(rows[rows[:,1]==1,3]**2)))),
    pri_depth_ratio=float(np.median(rows[rows[:,1]==0,4])),sec_depth_ratio=float(np.median(rows[rows[:,1]==1,4])))
print('holdout: test chi2',round(c_test,1),'n',n_test,' (full fit gives',round(c_test_best,1),')',out['holdout']['pri_time_err_min'],out['holdout']['sec_time_err_min'],out['holdout']['pri_depth_ratio'],out['holdout']['sec_depth_ratio'],flush=True)
# what a model with NO third star would have forecast: frozen binary fitted to <=2023
p0=dict(best); p0['m3']=1e-6
free=['P1','Tc1','h1','k1','i1','R1','R2','fr','l3','m1','m2']
m.t,m.f,m.e,m.w=[a[~late] for a in full]
for it in range(2): p0,r=F.fit(p0,free,prior=pr,max_nfev=200)
m.t,m.f,m.e,m.w=full
r0=m.resid([p0[n] for n in N])
out['no_third_star_trained_to_2023']=dict(chi2_train=float(np.sum(r0[~late]**2)),chi2_test=float(np.sum(r0[late]**2)))
# --- (2) no third star, all data
p1=dict(best); p1['m3']=1e-6
for it in range(2): p1,r=F.fit(p1,free,prior=pr,max_nfev=200)
out['no_third_star_all']=dict(chi2=float(np.sum(m.resid([p1[n] for n in N])**2)),n=len(m.t),chi2_full_model=float(np.sum(resb**2)))
print(out['no_third_star_trained_to_2023'],out['no_third_star_all'])
json.dump(out,open(WORK+'/holdout.json','w'),indent=1)
