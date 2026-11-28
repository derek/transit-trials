import numpy as np, json, sys, os, glob, time, warnings
warnings.filterwarnings('ignore')
from numba import njit
from scipy.ndimage import median_filter
DB=0.13/6  # phase bin at P=10 d; scales P^1/3
KD=np.array([2,4,6,9])  # 0.33..1.5 x D0(P)
def binlc(t,f,b):
    k=np.floor((t-t[0])/b).astype(np.int64); u,inv,c=np.unique(k,return_inverse=True,return_counts=True)
    return np.bincount(inv,t)/c, np.bincount(inv,f)/c, c
def detrend(t,f,win=0.75,cad=10/1440.):
    out=np.empty_like(f); br=np.where(np.diff(t)>0.3)[0]; 
    n=int(win/cad)|1
    for seg in np.split(np.arange(len(t)),br+1):
        if len(seg)<n//2: out[seg]=np.nan; continue
        # two-pass: median, clip dips, median again
        m1=median_filter(f[seg],size=n,mode='nearest')
        r=f[seg]-m1; s=1.4826*np.median(np.abs(r)); x=f[seg].copy(); bad=np.abs(r)>3*s
        x[bad]=m1[bad]
        m2=median_filter(x,size=n,mode='nearest'); out[seg]=f[seg]/m2
        # drop 0.25 d at each segment edge? keep but flag via ramps: mild
    return out
def prep(fn):
    z=np.load(fn); t=z['t'];f=2.0-z['f'].astype(float)
    o=np.argsort(t); t,f=t[o],f[o]
    tb,fb,c=binlc(t,f,15/1440.)
    fl=detrend(tb,fb,cad=15/1440.)
    g=np.isfinite(fl); tb,fl=tb[g],fl[g]
    sd=1.4826*np.median(np.abs(fl-np.median(fl)))
    g=(fl<1+4*sd)&(fl>1-20*sd)
    return tb[g],fl[g],sd
@njit(cache=True,fastmath=True)
def bls1(t,y,P,KD,DB0):
    nP=len(P); best=np.zeros(nP); bt0=np.zeros(nP); bk=np.zeros(nP,np.int64); bdep=np.zeros(nP)
    for ip in range(nP):
        p=P[ip]; DB=DB0*(p/10.0)**(1/3.); nb=int(p/DB)+1
        S=np.zeros(nb); C=np.zeros(nb)
        ip_=1.0/p
        for i in range(len(t)):
            x=(t[i]-t[0])*ip_; b=int((x-np.floor(x))*nb)
            if b>=nb: b=nb-1
            S[b]+=y[i]; C[b]+=1
        for kk in range(len(KD)):
            k=KD[kk]
            s=0.0;c=0.0
            for j in range(k): s+=S[j];c+=C[j]
            for j in range(nb):
                if c>=3 and s>0:
                    v=s*s/c
                    if v>best[ip]: best[ip]=v; bt0[ip]=t[0]+(j+k/2.0)/nb*p; bk[ip]=k; bdep[ip]=s/c
                jj=(j+k)%nb; s+=S[jj]-S[j]; c+=C[jj]-C[j]
    return best,bt0,bk,bdep
def pgrid(B,pmin=0.5,pmax=40,os=1.5):
    P=[pmin]
    while P[-1]<pmax:
        D=0.13*(P[-1]/10)**(1/3)*0.5; P.append(P[-1]*(1+D/(os*B)))
    return np.array(P)
def seasons(t,gap=60):
    return np.split(np.arange(len(t)),np.where(np.diff(t)>gap)[0]+1)
def search(t,f,sd):
    idx=[i for i in seasons(t) if len(i)>500]
    B=max(t[i[-1]]-t[i[0]] for i in idx); P=pgrid(max(B,27))
    y=1-f; tot=np.zeros(len(P)); per=[]
    for i in idx:
        b,t0,k,d=bls1(t[i],y[i],P,KD,DB); tot+=b/sd**2; per.append((b/sd**2,t0,k,d))
    return P,tot,per

from scipy.ndimage import median_filter as mf
def sde(tot,w=2001):
    m=mf(tot,size=w,mode='nearest'); r=tot-m; s=1.4826*mf(np.abs(r),size=w,mode='nearest')
    z=r/np.maximum(s,1e-9); z[:1000]=0; z[-300:]=0
    return np.nan_to_num(z)
def peaks(P,z,n=5):
    out=[]; zz=z.copy()
    for _ in range(n):
        j=int(np.argmax(zz)); out.append(j)
        bad=np.zeros(len(P),bool)
        for h in [1/3,1/2,1,2,3,2/3,3/2]:
            bad|=np.abs(P/(P[j]*h)-1)<0.002
        zz[bad]=-1e9
    return out
def run(fn):
    tic=int(os.path.basename(fn)[:-4])
    try:
        t,f,sd=prep(fn); P,tot,per=search(t,f,sd); z=sde(tot)
        res=[]
        for j in peaks(P,z):
            # season-wise detail
            ss=[(float(p[0][j]),float(p[1][j]),int(p[2][j]),float(p[3][j])) for p in per]
            res.append(dict(P=float(P[j]),sde=float(z[j]),dchi=float(tot[j]),seasons=ss))
        return dict(tic=tic,n=len(t),sd=float(sd),nseas=len(per),peaks=res)
    except Exception as e:
        return dict(tic=tic,err=str(e))
if __name__=='__main__':
    from multiprocessing import Pool
    out=sys.argv[1]; done=set()
    if os.path.exists(out):
        for l in open(out): done.add(json.loads(l)['tic'])
    import time
    while True:
        fs=[f for f in glob.glob('lcs/*.npz') if int(os.path.basename(f)[:-4]) not in done]
        fin=open('fetch.log').read().find('FETCHDONE')>=0
        if not fs:
            if fin: break
            time.sleep(60); continue
        with Pool(int(sys.argv[2])) as p, open(out,'a') as fo:
            for r in p.imap_unordered(run,fs[:400]):
                fo.write(json.dumps(r)+'\n'); fo.flush(); done.add(r['tic'])
        print(len(done),time.strftime('%H:%M'),flush=True)
    print('SEARCHDONE',flush=True)
