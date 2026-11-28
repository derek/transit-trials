import numpy as np, warnings; warnings.filterwarnings('ignore')
src=open('oos.py').read().split('for key in T:')[0]; exec(src)
from scipy.ndimage import median_filter
E={'E':(1.880819,2202.2457,0.10),'F':(4.992027,2202.2618,0.10),'G':(2.866535,2202.4940,0.08),'A':(6.620050,2203.9768,0.13)}
for k,(P,t0,dur) in E.items():
    TT=[];FF=[]
    for sec in (7,33,34,61,87,88,108,109,110):
        try: t,f=lc(k,sec)
        except: continue
        if np.std(f)>0.1: continue
        n=int(1.0/np.median(np.diff(t)))|1
        # mask eclipses before detrending
        TT.append(t); FF.append(f/median_filter(f,size=n,mode='nearest'))
    t=np.concatenate(TT); f=np.concatenate(FF)
    cyc=np.round((t-t0)/P); ph=(t-t0)/P-cyc
    def dep(m): 
        x=f[m]; return 1-np.median(x), 1.2533*np.std(x)/np.sqrt(len(x))
    hw=0.25*dur/P
    pri=np.abs(ph)<hw
    odd=pri&(cyc%2==1); even=pri&(cyc%2==0)
    secph=0.5248 if k=='A' else 0.5
    ph2=((t-t0)/P-secph+0.5)%1-0.5; sec=np.abs(ph2)<hw
    cyc2=np.floor((t-t0)/P)
    so=sec&(cyc2%2==1); se=sec&(cyc2%2==0)
    d=lambda m: "%.4f±%.4f"%dep(m)
    print(f"{k}: primary odd {d(odd)} even {d(even)} | secondary {d(sec)} (odd {d(so)}, even {d(se)}) | at P/2 phase-0.25 check {d(np.abs(ph-0.25)<hw)}")
