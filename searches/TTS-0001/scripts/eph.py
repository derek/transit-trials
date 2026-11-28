import numpy as np, search
from scipy.optimize import curve_fit
g=lambda x,a,mu,s,c,b: c+b*(x-mu)-a*np.exp(-0.5*((x-mu)/s)**2)
def eph(tic,P,t0,win):
    t,f,h=search.load(search.bytic[tic]); o=np.argsort(t); t,f=t[o],f[o]
    out=[]
    for ph0 in (0.0,0.5):
        T=[];E=[];D=[];n=np.arange(-5,40)
        for k in n:
            tc=t0+(k+ph0)*P; w=np.abs(t-tc)<win
            if w.sum()<win*2*144*0.6: continue
            try:
                p,cv=curve_fit(g,t[w],f[w],p0=[0.01,tc,0.04,1,0]); 
                if p[0]>0 and np.sqrt(cv[1,1])<0.01 and abs(p[1]-tc)<0.1: T.append(p[1]);E.append(k);D.append(p[0])
            except: pass
        if len(T)>2:
            A=np.polyfit(E,T,1,cov=True); res=np.array(T)-np.polyval(A[0],E)
            out.append((ph0,len(T),A[0][0],np.sqrt(A[1][0,0]),A[0][1],np.sqrt(A[1][1,1]),np.median(D),np.std(res)*1440))
    return out
for tic,P,t0,win in [(65538814,1.88075,2202.2439,0.15),(53820968,4.99224,2202.2611,0.2),(96795845,2.86669,2202.4909,0.15),(64143376,6.6198,2203.9767,0.2),(96517332,2.8104,2202.896,0.12)]:
    for r in eph(tic,P,t0,win):
        print(f"TIC {tic} phase{r[0]}: N={r[1]} P={r[2]:.5f}±{r[3]:.5f} T0={r[4]:.4f}±{r[5]:.4f} depth={r[6]:.4f} O-C rms={r[7]:.1f}min")
