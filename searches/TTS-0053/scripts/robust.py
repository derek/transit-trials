import sys, json, numpy as np
sys.path.insert(0, '/home/user/transit-trial/tools')
from numba import njit, prange
from transit import data, periodic as pe, inject

@njit(cache=True, parallel=True)
def bls_loo(t, y, P, KD, DB0, tref):
    nP=len(P); best=np.zeros(nP); bestl=np.zeros(nP)
    for ip in prange(nP):
        p=P[ip]; DB=DB0*(p/10.0)**(1/3.); nb=int(p/DB)+1
        x0=(t-tref)/p; ep=np.floor(x0).astype(np.int64); nep=ep[-1]+2
        S=np.zeros((nep,nb)); C=np.zeros((nep,nb))
        for i in range(len(t)):
            b=int((x0[i]-ep[i])*nb)
            if b>=nb: b=nb-1
            S[ep[i],b]+=y[i]; C[ep[i],b]+=1
        St=S.sum(0); Ct=C.sum(0)
        for kk in range(len(KD)):
            k=KD[kk]
            for j in range(nb):
                s=0.0; c=0.0
                for q in range(k):
                    jj=(j+q)%nb; s+=St[jj]; c+=Ct[jj]
                if c<3 or s<=0: continue
                v=s*s/c
                if v>best[ip]: best[ip]=v
                # per-epoch contributions
                mx=-1e30; cm=0.0
                for e in range(nep-1):
                    se=0.0; ce=0.0
                    for q in range(k):
                        jj=j+q
                        if jj<nb: se+=S[e,jj]; ce+=C[e,jj]
                        else: se+=S[e+1,jj-nb]; ce+=C[e+1,jj-nb]
                    if se>mx: mx=se; cm=ce
                s2=s-mx; c2=c-cm
                if c2>=3 and s2>0:
                    v2=s2*s2/c2
                    if v2>bestl[ip]: bestl[ip]=v2
    return best, bestl

def spectra(L, st, pmin=20.0):
    t,f,sd,_=pe.prep(L,star=st); D0=pe.ref_duration(st)
    P=pe.grid(t[-1]-t[0], D0, pmin, pe.max_period(t))
    b,bl=bls_loo(t,1-f,P,pe.KD,D0/6.0,t[0])
    return P,b/sd**2,bl/sd**2

if __name__=='__main__':
    jobs=[]
    A=json.load(open('/tmp/claude-0/lp/after_long.json'))
    for r in A:
        if r['kind']=='inj': jobs.append((r['tic'], r['truth']))
    for tic,(P0,t0,dh,dep) in jobs[int(sys.argv[1]):int(sys.argv[2])]:
        L=inject.periodic(data.load(tic),P0,t0,dh,dep); st=data.star(tic)
        P,b,bl=spectra(L,st)
        z=pe.sde(b); zl=pe.sde(bl)
        m=np.abs(P/P0-1)<0.003
        print('P0 %.1f  sde_old %.1f (max elsewhere %.1f)  sde_loo %.1f (max elsewhere %.1f)'%(P0, z[m].max(), z[~m].max(), zl[m].max(), zl[~m].max()), flush=True)
