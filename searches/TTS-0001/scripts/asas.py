import numpy as np, re
def load(fn,desig):
    T=[];M=[];cur=None;use=False
    for l in open(fn):
        if l.startswith('#desig='): use=(l.split('=')[1].strip()==desig)
        if l.startswith('#') or not l.strip(): continue
        p=l.split()
        if use and p[11] in 'AB':
            mags=np.array(p[1:6],float)
            T.append(float(p[0])+2450000); M.append(mags)
    return np.array(T),np.array(M)
def tess_to_hjd(btjd): return btjd+2457000   # BJD_TDB vs HJD_UTC differ < ~1.3 min here; fine for folding
for name,fn,desig,P,t0,sp,ap in [('F TIC53820968','/tmp/claude-0/dl/asas/065443-2856.9.txt','065443-2856.9',4.992027,2202.2618,0.5,1),
                                 ('A TIC64143368 (blended in ASAS with TIC64143376)','/tmp/claude-0/dl/asas/070541-2716.9.txt' if False else '/tmp/claude-0/dl/asas/070542-2717.1.txt','070541-2716.9',6.620050,2203.9768,0.5248,3)]:
    t,m=load(fn,desig)
    best=None
    for a in range(5):
        x=m[:,a]; ok=x<29; s=np.std(x[ok]); 
        if best is None or s<best[1]: best=(a,s)
    a=best[0]; x=m[:,a]; ok=x<29; t=t[ok]; x=x[ok]
    med=np.median(x); clip=np.abs(x-med)<0.5; t=t[clip]; x=x[clip]
    ph=((t-tess_to_hjd(t0))/P)%1
    hw=0.6*(0.03 if 'F' in name else 0.034)/2
    pri=(ph<hw)|(ph>1-hw); sec=np.abs(ph-sp)<hw; out=~((np.abs(((ph+0.5)%1)-0.5)<2*hw)|(np.abs(ph-sp)<2*hw))
    base=np.median(x[out]); sd=1.4826*np.median(np.abs(x[out]-base))
    def dd(mm): return np.median(x[mm])-base, sd/np.sqrt(mm.sum())*1.25, mm.sum()
    print(name,f"aperture {a}, N={len(x)}, HJD {t.min():.0f}-{t.max():.0f}, out-of-eclipse V={base:.3f} (scatter {sd:.3f})")
    print('   primary  dV=%.3f±%.3f (n=%d)'%dd(pri),'  secondary dV=%.3f±%.3f (n=%d)'%dd(sec))
    np.save(f"asas_{name[0]}.npy",np.vstack([t,x]))
