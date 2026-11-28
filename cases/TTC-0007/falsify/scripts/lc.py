import numpy as np, sys
sys.path.insert(0,'scripts'); from common import *
z=np.load('lc_raw.npz'); 
def build(key='f3',P=P0,t0=T0,qcut=True,mask=1.0):
    t,f,q,s,bk=z['t'],z[key],z['q'],z['s'],z['bkg']
    m=(~np.isin(s,[13,30]))&np.isfinite(f)
    if qcut: m&=(q==0)
    t,f,s,bk=t[m],f[m],s[m],bk[m]
    T=[];F=[];S=[];B=[]
    for sec in np.unique(s):
        k=s==sec; tt,ff=t[k],f[k]/np.median(f[k])
        fd=detr(tt,ff,np.abs(phase(tt,P,t0))<mask*D)
        T.append(tt);F.append(fd);S.append(s[k]);B.append(bk[k])
    t,f,s,b=map(np.concatenate,(T,F,S,B)); g=np.isfinite(f)
    return t[g],f[g],s[g],b[g]
if __name__=='__main__':
    t,f,s,b=build()
    # robust per-sector scatter & clip only positive outliers (flares) and wild points
    sd=np.array([1.4826*np.median(np.abs(f[s==k]-1)) for k in s]) if False else None
    sds={k:1.4826*np.median(np.abs(f[s==k]-1)) for k in np.unique(s)}
    e=np.array([sds[k] for k in s])
    keep=np.abs(f-1)<6*e
    t,f,s,b,e=t[keep],f[keep],s[keep],b[keep],e[keep]
    np.savez('lc_det.npz',t=t,f=f,s=s,b=b,e=e)
    x=phase(t); ine=np.abs(x)<0.35*D; oot=(np.abs(x)>D)&(np.abs(x)<5*D)
    w=1/e**2
    def dep(m): 
        a=ine&m; bb=oot&m
        d=np.average(f[bb],weights=w[bb])-np.average(f[a],weights=w[a]); return d,1/np.sqrt(w[a].sum()),a.sum()
    print('ALL depth %.4f +- %.4f n=%d'%dep(np.ones(len(t),bool)))
    for lab,m in [('30min S1-12',s<=13),('10min S27-39',(s>=27)&(s<=39)),('200s S61-69',(s>=61)&(s<=69)),('200s S87-98',s>=87)]:
        print(lab,'depth %.4f +- %.4f n=%d'%dep(m))
    # per-transit
    ep=np.round((t-T0)/P0).astype(int); rows=[]
    for k in np.unique(ep[ine]):
        a=ine&(ep==k); bb=oot&(ep==k)
        if a.sum()<1 or bb.sum()<5: continue
        # coverage: fraction of the |x|<0.35D window covered
        cad=np.median(np.diff(t[ep==k])); cov=a.sum()*cad/(0.7*D)
        d=np.mean(f[bb])-np.average(f[a]); er=np.std(f[bb])/np.sqrt(a.sum())
        rows.append((k,T0+k*P0,s[a][0],a.sum(),cov,d,er))
    R=np.array(rows); np.save('pertransit.npy',R)
    print('N transits',len(R)); 
    for r in R: print('%4d %9.3f S%02d n=%3d cov=%.2f depth=%.4f +- %.4f  (%.1f)'%(r[0],r[1],r[2],r[3],r[4],r[5],r[6],r[5]/r[6]))
    wv=1/R[:,6]**2; dm=np.sum(R[:,5]*wv)/wv.sum(); chi=np.sum((R[:,5]-dm)**2*wv)
    print('weighted mean depth %.4f +- %.4f; chi2 const %.1f / %d dof'%(dm,1/np.sqrt(wv.sum()),chi,len(R)-1))
    print('n transits with depth<1 sigma:',np.sum(R[:,5]/R[:,6]<1),' negative:',np.sum(R[:,5]<0))
