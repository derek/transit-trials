import numpy as np, warnings; warnings.filterwarnings('ignore')
src=open('oos.py').read().split('for key in T:')[0]; exec(src)
P,t0=1.880819,2202.2457; hw=0.10/P*0.25; ecl=0.12/P/2*1.3
res=[]
for sec in (7,33,34,61,87,88,108,109,110):
    t,f=lc('E',sec)
    if np.std(f)>0.1: continue
    ph=((t-t0)/P)%1
    # per-sector: fit harmonics (orbital) + low-order poly in time per orbit-chunk, masking both eclipses
    m=~((np.abs(((ph+0.5)%1)-0.5)<ecl)|(np.abs(ph-0.5)<ecl))
    X=lambda tt,pp: np.vstack([np.ones_like(tt),tt-tt.mean(),(tt-tt.mean())**2]+[g(2*np.pi*j*pp) for j in (1,2,3,4) for g in (np.cos,np.sin)]).T
    c,*_=np.linalg.lstsq(X(t[m],ph[m]),f[m],rcond=None); r=f/(X(t,ph)@c)
    pri=np.abs(((ph+0.5)%1)-0.5)<hw; s=np.abs(ph-0.5)<hw
    res.append((sec,1-np.median(r[pri]),1-np.median(r[s]),1.25*np.std(r[s])/np.sqrt(s.sum()),c[3:5],np.hypot(*c[5:7])*2))
    print(f"s{sec}: primary {1-np.median(r[pri]):.4f}  secondary {1-np.median(r[s]):.4f}±{1.25*np.std(r[s])/np.sqrt(s.sum()):.4f}   ellipsoidal(cos2) amp p2p {2*np.hypot(*c[5:7]):.4f}  cos1 {c[3]:.4f} sin1 {c[4]:.4f}")
