"""Q-0011: after the third-star (light-travel-time) orbit, look for a second one in the leftover timing.
RULE (written before any result): a second orbit counts only if (1) its best score (chi2 gain of a sine wave added
to the first-orbit residuals, best over the period scan) beats the 95th percentile of 300 null copies (residuals
shuffled in whole-sector blocks, same scan), and (2) a made-up wobble of the same size and period, planted in the
residuals at 3 phases, comes back within 30% in size and 20% in period in at least 2 of 3 plants."""
import sys, json, numpy as np
sys.path.insert(0,'/root/work3/scripts')
import fit_ltte as F
from scipy.optimize import least_squares
rng=np.random.default_rng(20261208)

def first_orbit(tic, seed):
    T,y,e,fl=F.series_raw(tic); T0=T.mean()
    def model(p,T=T,fl=fl):
        P2,tp,A,ee,w,c0,c1,ds=p
        return c0+c1*(T-T0)+ds*(fl==1)+F.ltte(T,P2,T0+tp,A,ee,w)
    best=None
    P0=seed['P2']
    for P2 in P0*np.array([1,0.97,1.03]):
      for w in (seed.get('w',1.0),0.5,2.5,4.5):
        for tp in np.linspace(0,P2,4,endpoint=False):
            try: s=least_squares(lambda p:(y-model(p))/e,[P2,tp,seed['A_min'],min(seed['e'],.85),w,0,0,0],
               bounds=([P2*.9,-1e5,0,0,-10,-1e3,-1,-1e3],[P2*1.1,1e5,1e3,.95,10,1e3,1,1e3]),max_nfev=300)
            except Exception: continue
            if best is None or s.cost<best.cost: best=s
    r=y-model(best.x); chi=2*best.cost; n=len(y); scale=np.sqrt(chi/(n-8))
    return T,y,e*scale,fl,r,best.x,scale,chi/(n-8)

def scan(T,r,e,periods):
    """best chi2 gain of a free sine+cos (plus offset) at each trial period; returns (gain, period, amp)"""
    w=1/e; base=np.sum((r*w)**2); best=(0,None,None)
    for P in periods:
        X=np.column_stack([np.ones_like(T),np.sin(2*np.pi*T/P),np.cos(2*np.pi*T/P)])
        c,*_=np.linalg.lstsq(X*w[:,None],r*w,rcond=None)
        g=base-np.sum(((r-X@c)*w)**2)
        if g>best[0]: best=(g,P,float(np.hypot(c[1],c[2])))
    return best

def block_shuffle(r,fl,T):
    # sector blocks: split by gaps > 5 d; permute blocks' residual vectors onto other blocks of similar size
    o=np.argsort(T); idx=np.split(o,np.flatnonzero(np.diff(T[o])>5)+1)
    out=r.copy(); lens=np.array([len(i) for i in idx])
    for sz in np.unique(lens):
        grp=[i for i in idx if len(i)==sz]
        perm=rng.permutation(len(grp))
        for a,b in zip(grp,perm): out[a]=r[grp[b]]
    # blocks with a unique size are left in place; shuffle within them as well so nothing is untouched
    for i in idx:
        if (lens==len(i)).sum()==1: out[i]=rng.permutation(r[i])
    return out

def run(tic, seed, nnull=300):
    T,y,e,fl,r,x,scale,chi2r=first_orbit(tic,seed)
    span=T.max()-T.min(); periods=np.exp(np.linspace(np.log(30),np.log(1.5*span),90))
    g,P,A=scan(T,r,e,periods)
    null=[scan(T,block_shuffle(r,fl,T),e,periods)[0] for _ in range(nnull)]
    thr=float(np.percentile(null,95))
    def rec(Pp,Ap):
        k=0
        for ph in (0,2.1,4.2):
            g2,P2,A2=scan(T,block_shuffle(r,fl,T)+Ap*np.sin(2*np.pi*T/Pp+ph),e,periods)
            k+=bool(abs(P2-Pp)/Pp<0.2 and abs(A2-Ap)/Ap<0.3 and g2>thr)
        return k
    inj=rec(P,A) if g>thr else None
    sens={}
    for Pp in (150,400,900):
        if Pp>1.5*span: continue
        for Ap in (0.1,0.2,0.4,0.8,1.6,3.2):
            if rec(Pp,Ap)>=2: sens[Pp]=Ap; break
        else: sens[Pp]=None
    return dict(tic=tic,n=len(T),span=float(span),orbit1_P=float(x[0]),orbit1_A=float(x[2]),orbit1_e=float(x[3]),chi2r_before_scaling=float(chi2r),
                resid_rms_min=float(np.sqrt(np.mean(r**2))),best_gain=float(g),best_P=float(P),best_A_min=A,null95=thr,null_max=float(max(null)),
                beats_null=bool(g>thr),planted_recovered=inj,smallest_recovered_amp_by_period=sens,counts=bool(g>thr and (inj or 0)>=2))
if __name__=='__main__':
    out={}
    for tic in map(int,sys.argv[1:]):
        import os; sp=f'/root/work3/seed_{tic}.json'; seed=json.load(open(sp if os.path.exists(sp) else f'/home/user/transit-trials/searches/TTS-0074/data/fits/{tic}.json'))
        out[tic]=run(tic,seed); print(json.dumps(out[tic]),flush=True)
        json.dump(out[tic],open(f'/root/work3/out/{tic}.json','w'))
