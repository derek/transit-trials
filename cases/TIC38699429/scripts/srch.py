import numpy as np, json, sys, os, glob, time, warnings
warnings.filterwarnings('ignore')
from astropy.timeseries import BoxLeastSquares
from wotan import flatten
DUR=np.array([0.025,0.04,0.06,0.09,0.13])
def binlc(t,f,b):
    k=np.floor((t-t[0])/b).astype(np.int64); u,inv,c=np.unique(k,return_inverse=True,return_counts=True)
    return np.bincount(inv,t)/c, np.bincount(inv,f)/c, c
def prep(fn):
    z=np.load(fn); t=z['t'];f=z['f'].astype(float);s=z['s']
    o=np.argsort(t); t,f,s=t[o],f[o],s[o]
    # per-sector clip extreme outliers & bin 10 min
    tb,fb,c=binlc(t,f,10/1440.)
    fl=flatten(tb,fb,method='biweight',window_length=0.6,break_tolerance=0.3,edge_cutoff=0.)
    g=np.isfinite(fl); tb,fl=tb[g],fl[g]
    sd=1.4826*np.median(np.abs(fl-np.median(fl)))
    g=(fl<1+4*sd)&(fl>1-15*sd)    # clip upward outliers (flares), keep dips
    return tb[g],fl[g],sd
def seasons(t,gap=60):
    br=np.where(np.diff(t)>gap)[0]
    return np.split(np.arange(len(t)),br+1)
def pgrid(B,pmin=0.5,pmax=40,os=3):
    # duration ~ 0.04*(P/5)^(1/3); dP = D P/(os B)
    P=[pmin]
    while P[-1]<pmax:
        D=max(0.025,0.04*(P[-1]/5)**(1/3)); P.append(P[-1]*(1+D/(os*B)))
    return np.array(P)
def search(t,f,sd):
    idx=seasons(t); 
    Bmax=max(t[i[-1]]-t[i[0]] for i in idx)
    P=pgrid(max(Bmax,30))
    tot=np.zeros(len(P)); per=[]
    for i in idx:
        if len(i)<300: continue
        bls=BoxLeastSquares(t[i],f[i],dy=np.full(len(i),sd))
        r=bls.power(P,DUR,objective='likelihood')
        dchi=np.clip(r.power,0,None); per.append((r,i)); tot+=dchi
    return P,tot,per
if __name__=='__main__':
    for fn in sys.argv[1:]:
        t0=time.time(); t,f,sd=prep(fn); t1=time.time(); P,tot,per=search(t,f,sd); print(fn,len(t),len(P),len(per),round(t1-t0,1),round(time.time()-t1,1))
