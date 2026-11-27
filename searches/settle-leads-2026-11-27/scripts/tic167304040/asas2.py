from base import *
import json
px,py=np.load('tpl.npy')
def tpl(p): return np.interp(((p+0.25)%1)-0.25,px,py)
T,F=np.load('asas_clean.npy'); sd=0.0208
def scan(Tm,Fm,grid):
    out=[]
    for dt in grid:
        x=tpl(ph(Tm-dt))-1; X=np.vstack([x,np.ones_like(x)]).T; co,*_=np.linalg.lstsq(X,Fm-1,rcond=None); r=Fm-1-X@co
        out.append((dt,np.sum(r**2)/sd**2,co[0]))
    return np.array(out)
def fit(Tm,Fm):
    o=scan(Tm,Fm,np.arange(-0.3,0.5,0.004)); i=np.argmin(o[:,1]); c=o[i,0]
    o=scan(Tm,Fm,np.arange(c-0.03,c+0.03,0.0005)); i=np.argmin(o[:,1]); return o[i,0],o[i,1],o[i,2]
def boot(Tm,Fm,n=200,seed=1):
    rng=np.random.default_rng(seed); d=[]
    for _ in range(n):
        k=rng.integers(0,len(Tm),len(Tm)); d.append(fit(Tm[k],Fm[k])[0])
    return np.std(d)
# seasons: split at gaps > 60 d
o=np.argsort(T); T=T[o]; F=F[o]; cuts=np.where(np.diff(T)>60)[0]+1; rows=[]
segs=np.split(np.arange(len(T)),cuts)
# merge into ~yearly; also 2-season groups
def do(idx,label):
    Tm,Fm=T[idx],F[idx]; p=ph(Tm); nin=int(((np.abs(p-0.025)<0.03)|(np.abs(p-0.025-SECOFF)<0.035)).sum())
    dt,c,a=fit(Tm,Fm); e=boot(Tm,Fm,120)
    rows.append(dict(label=label,T=float(Tm.mean()),n=len(Tm),n_in=nin,oc_min=dt*1440,e_min=e*1440,depth_scale=a)); print(rows[-1],flush=True)
for i,s in enumerate(segs):
    if len(s)>=40: do(s,f'season{i}')
pd.DataFrame(rows).to_csv('asas_seasons.csv',index=False)
