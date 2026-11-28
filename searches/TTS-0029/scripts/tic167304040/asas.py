from base import *
from scipy.optimize import least_squares
px,py=np.load('tpl.npy')
def tpl(p): return np.interp(((p+0.25)%1)-0.25,px,py)
rows=[];ds=-1
for ln in open('dl/asas3.txt'):
    if ln.startswith('#dataset'): ds+=1; continue
    if ln.startswith('#') or not ln.strip(): continue
    c=ln.split()
    if len(c)<13: continue
    rows.append((float(c[0]),[float(x) for x in c[1:6]],[float(x) for x in c[6:11]],c[11],ds))
hjd=np.array([r[0] for r in rows]); mags=np.array([r[1] for r in rows]); errs=np.array([r[2] for r in rows]); gr=np.array([r[3] for r in rows]); dset=np.array([r[4] for r in rows])
print('n',len(hjd),'grades',{g:(gr==g).sum() for g in set(gr)},'datasets',np.bincount(dset))
# pick aperture with smallest out-of-eclipse scatter
t=hjd-7000+ (64.184+ (hjd>3736.5)*1.0)/86400.
ok=np.isin(gr,['A','B'])
p=ph(t); oot=(np.abs(p)>0.035)&(np.abs(p-SECOFF)>0.04)
for a in range(5):
    m=ok&oot&(mags[:,a]<29); print('ap',a,'oot sd',np.std(mags[m,a]-np.median(mags[m,a])), 'robust',1.4826*np.median(np.abs(mags[m,a]-np.median(mags[m,a]))))
A=2; m=ok&(mags[:,A]<29); T=t[m]; M=mags[m,A]; D=dset[m]
# per-dataset zero point from oot median, clip 4 sigma
Mz=M.copy()
for d in np.unique(D):
    k=(D==d); o=k&oot[m]; Mz[k]-=np.median(M[o]) if o.sum()>5 else np.median(M[k])
sd=1.4826*np.median(np.abs(Mz[oot[m]])); keep=(Mz>-4*sd)&(Mz<0.35); T=T[keep]; Mz=Mz[keep]; print('sd',sd,'n',len(T), 'span BTJD',T.min(),T.max())
F=10**(-0.4*Mz)
def chi(dt,a,Tm,Fm,which='both'):
    p=ph(Tm-dt); mod=1+a*(tpl(p)-1)
    c=np.sum(((Fm-mod)/sd)**2); return c
def scan(Tm,Fm,grid,which='both'):
    best=None; out=[]
    for dt in grid:
        # linear solve for depth scale a and offset c
        p=ph(Tm-dt); x=tpl(p)-1
        if which=='pri': x=np.where(np.abs(p)<0.1,x,0); 
        if which=='sec': x=np.where(np.abs(p-SECOFF)<0.1,x,0)
        X=np.vstack([x,np.ones_like(x)]).T; co,*_=np.linalg.lstsq(X,Fm-1,rcond=None); r=Fm-1-X@co
        out.append((dt,np.sum(r**2)/sd**2,co[0]))
    return np.array(out)
grid=np.arange(-0.6,0.6,0.002)
import json; res={}
chunks=[('all',T.min()-1,T.max()+1),('2000-03',T.min()-1,-4250),('2003-06',-4250,-3150),('2006-09',-3150,T.max()+1)]
for nm,lo,hi in chunks:
    k=(T>lo)&(T<hi)
    for which in ['both','pri','sec']:
        o=scan(T[k],F[k],grid,which); i=np.argmin(o[:,1]); c0=o[i,1]
        # 1-sigma: dchi2=1 width (after rescaling chi2 to reduced=1)
        sc=c0/(k.sum()-3); near=o[(o[:,1]-c0)/sc<1]; 
        # null: chi2 with no eclipse
        cn=np.sum((F[k]-np.mean(F[k]))**2)/sd**2
        # second-best minimum away from best by >0.05 d
        far=o[np.abs(o[:,0]-o[i,0])>0.08]; j=np.argmin(far[:,1])
        res[f'{nm}_{which}']=dict(n=int(k.sum()),Tmid=float(T[k].mean()),dt_d=float(o[i,0]),dt_min=float(o[i,0]*1440),lo_min=float(near[:,0].min()*1440),hi_min=float(near[:,0].max()*1440),depth_scale=float(o[i,2]),chi2r=float(sc),det_dchi2=float((cn-c0)/sc),next_best_dt_d=float(far[j,0]),next_best_dchi2=float((far[j,1]-c0)/sc))
        print(nm,which,{a:round(b,3) for a,b in res[f'{nm}_{which}'].items()})
json.dump(res,open('asas_shift.json','w'),indent=1)
np.save('asas_clean.npy',np.vstack([T,F]))
