import numpy as np,json,sys,srchk,pandas as pd
def evdepths(tic,P,t0,D):
    t,f,sd=srchk.prep(f'lcs/{tic}.npz')
    ep=np.round((t-t0)/P).astype(int); x=t-(t0+ep*P)
    intr=np.abs(x)<D/2; near=(np.abs(x)>D)&(np.abs(x)<2.5*D)
    E=[]
    for e in np.unique(ep[intr]):
        a=intr&(ep==e); b=near&(ep==e)
        if a.sum()>=3 and b.sum()>=4: E.append((e,np.mean(f[b])-np.mean(f[a])))
    return np.array(E)
def oe(E):
    if len(E)<4: return np.nan,np.nan,np.nan
    o=E[E[:,0]%2==1,1]; v=E[E[:,0]%2==0,1]
    if len(o)<2 or len(v)<2: return np.nan,np.nan,np.nan
    eo=np.std(o,ddof=1)/np.sqrt(len(o)); ev=np.std(v,ddof=1)/np.sqrt(len(v))
    return o.mean(),v.mean(),abs(o.mean()-v.mean())/np.hypot(eo,ev)
if __name__=='__main__':
    V=[json.loads(l) for l in open(sys.argv[1])]
    for v in V:
        E=evdepths(v['tic'],v['P'],v['t0'],v['dur_h']/24)
        o,e,s=oe(E)
        frac_pos=(E[:,1]>0).mean() if len(E) else np.nan
        print(v['tic'],round(v['P'],4),'nEv',len(E),'odd %.0f even %.0f ppm  robust OE %.1f sig  frac events w/ dip %.2f  median ev depth %.0f'%(o*1e6,e*1e6,s,frac_pos,np.median(E[:,1])*1e6 if len(E) else np.nan))
