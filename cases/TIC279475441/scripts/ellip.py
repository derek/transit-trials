# Ellipsoidal / beaming / reflection test. A star-mass companion on a 2.68 d orbit around this 2.2 Rsun
# star would stretch it into an egg shape: brightness wiggles twice per orbit with amplitude
#   A_ell ~ alpha * (M_c/M_*) * (R_*/a)^3 sin^2 i  (alpha ~1.3 for this star)  -> ~4400 ppm for 0.3 Msun.
# Fit per orbit segment a cubic Legendre baseline + global harmonics cos/sin(2 pi phi), cos/sin(4 pi phi)
# to undetrended flux (transits masked). Errors: jackknife over sectors (includes red noise).
# usage: ellip.py <src> [inject_ppm]   (inject: add -A cos(4 pi phi) before fitting, for the recovery check)
import sys; sys.path.insert(0,'/mnt/project-files/shared-data')
import numpy as np, lccache as lc, json
from numpy.polynomial import legendre as L
src=sys.argv[1]; injA=float(sys.argv[2])*1e-6 if len(sys.argv)>2 else 0.0
P=2.6812207710; T0=2460931.895775-2457000; DUR=1.7/24
d=lc.lightcurve(279475441,src); g=d.good()
t=np.asarray(g['time'],float); s=np.asarray(g['sector'],int)
f=np.asarray(g['pdcsap_flux' if src=='tess-spoc' else 'sap_flux'],float)
ok=np.isfinite(t)&np.isfinite(f)&(f>0); t,f,s=t[ok],f[ok],s[ok]
ph=((t-T0)/P)%1; x=(ph+0.5)%1-0.5
for sec in np.unique(s): m=s==sec; f[m]/=np.median(f[m])
f=f*(1-injA*np.cos(4*np.pi*ph))
keep=np.abs(x*P)>1.0*DUR; t,f,s,ph=t[keep],f[keep],s[keep],ph[keep]
# segments: split at gaps > 1 d
seg=np.r_[0,np.cumsum(np.diff(t)>1.0)]
# sigma-clip 5 sigma per segment against a running median-free robust level
cols=[]; 
for k in np.unique(seg):
    m=seg==k; tt=t[m]; u=2*(tt-tt.min())/max(np.ptp(tt),1e-3)-1
    for o in range(4):
        c=np.zeros(len(t)); c[m]=L.legval(u,[0]*o+[1]); cols.append(c)
H=np.vstack([np.cos(2*np.pi*ph),np.sin(2*np.pi*ph),np.cos(4*np.pi*ph),np.sin(4*np.pi*ph)]).T
A=np.hstack([np.array(cols).T,H])
def solve(mask):
    Am=A[mask]; keepc=np.any(Am!=0,axis=0); c,*_=np.linalg.lstsq(Am[:,keepc],f[mask],rcond=None)
    full=np.zeros(A.shape[1]); full[keepc]=c; return full
c=solve(np.ones(len(t),bool)); r=f-A@c; sd=1.4826*np.median(np.abs(r))
good=np.abs(r)<5*sd; c=solve(good)
secs=np.unique(s); J=[]
for sec in secs: J.append(solve(good&(s!=sec))[-4:])
J=np.array(J); n=len(secs); jk=np.sqrt((n-1)/n*np.sum((J-J.mean(0))**2,axis=0))
names=['cos1(reflection,-)','sin1(beaming)','cos2(ellipsoidal,-)','sin2']
res={nm:dict(ppm=float(c[-4+i]*1e6),err_ppm=float(jk[i]*1e6)) for i,nm in enumerate(names)}
res['A_ell_ppm']=float(-c[-2]*1e6); res['A_ell_err_ppm']=float(jk[2]*1e6); res['inject_ppm']=injA*1e6; res['src']=src; res['n_sectors']=int(n); res['npts']=int(good.sum())
print(json.dumps(res,indent=1)); json.dump(res,open(f'ellip_{src}_inj{int(round(injA*1e6))}.json','w'),indent=1)
