from base import *
import json
px,py=np.load('tpl.npy')
def tpl(p): return np.interp(((p+0.25)%1)-0.25,px,py)
def shift_fit(T,F,grid,which='both'):
    out=[]
    for dt in grid:
        p=ph(T-dt); x=tpl(p)-1
        if which=='pri': x=np.where(np.abs(p)<0.1,x,0)
        if which=='sec': x=np.where(np.abs(p-SECOFF)<0.1,x,0)
        X=np.vstack([x,np.ones_like(x)]).T; co,*_=np.linalg.lstsq(X,F-1,rcond=None); r=F-1-X@co
        out.append((dt,np.sum(r**2),co[0]))
    return np.array(out)
def best(T,F,which='both',lo=-0.08,hi=0.08):
    o=shift_fit(T,F,np.arange(lo,hi,0.002),which); i=np.argmin(o[:,1]); c=o[i,0]
    o=shift_fit(T,F,np.arange(c-0.004,c+0.004,0.0001),which); i=np.argmin(o[:,1]); c0=o[i,1]
    # parabola error: dchi2=1 with chi2 scaled to reduced 1
    sc=c0/(len(T)-3); k=np.abs(o[:,0]-o[i,0])<0.002; q=np.polyfit(o[k,0],o[k,1]/sc,2); err=1/np.sqrt(q[0]) if q[0]>0 else np.nan
    return o[i,0],err,o[i,2]
rows=[]
for src,col in [('spoc2min','pdcsap_flux'),('tess-spoc','pdcsap_flux'),('qlp','sap_flux')]:
    try: t,f,s=load(src,col)
    except Exception as e: print(src,'ERR',e); continue
    for sec in np.unique(s):
        m=s==sec; fn=norm_sector(t[m],f[m]); ok=np.isfinite(fn)&(np.abs(fn-1)<0.4); T=t[m][ok]; F=fn[ok]
        p=ph(T); ine=(np.abs(p)<0.03)|(np.abs(p-SECOFF)<0.035)
        if ine.sum()<8: continue
        r=dict(src=src,sec=int(sec),T=float(T.mean()),n=int(len(T)))
        for w in ['both','pri','sec']:
            try: dt,e,a=best(T,F,w); r[w]=dt*1440; r[w+'_e']=e*1440; r[w+'_a']=a
            except Exception as ex: r[w]=np.nan; r[w+'_e']=np.nan
        rows.append(r); print({k:(round(v,2) if isinstance(v,float) else v) for k,v in r.items()},flush=True)
pd.DataFrame(rows).to_csv('tess_shift.csv',index=False)
