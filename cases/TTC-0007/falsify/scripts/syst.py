import numpy as np, sys, json, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,'scripts'); from common import *
import lc2
z=np.load('lc_psf.npz'); info=json.load(open('psfinfo.json'))
def depth(t,f,e,P=P0,t0=T0):
    x=phase(t,P,t0); ine=np.abs(x)<0.35*D; oot=(np.abs(x)>D)&(np.abs(x)<5*D); w=1/e**2
    return np.average(f[oot],weights=w[oot])-np.average(f[ine],weights=w[ine]),1/np.sqrt(w[ine].sum()),ine.sum()
t,f,s,e=lc2.build(); d0=depth(t,f,e); print('real: depth %.4f formal err %.4f n_in %d'%d0)
# (c) null ephemerides: same period, shifted epochs avoiding +-3D of real transit; and random periods
rng=np.random.default_rng(42); nul=[]
for i in range(150):
    P=P0 if i<75 else rng.uniform(6,20); sh=rng.uniform(0.05,0.95)*P
    # mask the real transit out so it cannot leak into nulls
    tt,ff,ss,ee=lc2.build(P=P,t0=T0+sh); real=np.abs(phase(tt))<1.5*D
    d=depth(tt[~real],ff[~real],ee[~real],P,T0+sh); nul.append((P,sh,d[0],d[1],d[2]))
nul=np.array(nul); np.save('nulls.npy',nul); zs=nul[:,2]/nul[:,3]
print('nulls: N=%d  depth mean %.5f  std %.5f  (formal err median %.5f) -> error inflation %.2f ; max |z| %.1f'%(len(nul),nul[:,2].mean(),nul[:,2].std(),np.median(nul[:,3]),np.std(zs),np.abs(zs).max()))
print('real depth in units of empirical null scatter: %.1f sigma'%(d0[0]/nul[:,2].std()))
# (a) background & (b) neighbours folded on the real ephemeris, same detrending
q=z['q']; bk=z['bk']
tb,fb,sb,eb=lc2.build(arr=bk+200.0)   # add pedestal so normalisation is stable
db=depth(tb,fb,eb); print('background (per-pixel, model constant term): fractional change in transit %.5f +- %.5f  (%.1f sigma)'%(db[0],db[1],db[0]/db[1]))
nbz=np.load('lc_nb.npz'); g=gaia()
for k in nbz.files:
    a=nbz[k]; i=int(k[1:]); m=(a[2]==0)&~np.isin(a[3],[3,87]); tt,ff,ss=a[0][m],a[1][m],a[3][m]
    T=[];F=[];E=[]; med_all=[]
    for sec in np.unique(ss):
        kk=ss==sec; med=np.median(ff[kk]); 
        if med<=5: continue
        fd=detr(tt[kk],ff[kk]/med,np.abs(phase(tt[kk]))<D); er=1.4826*np.nanmedian(np.abs(fd-1)); ok=np.isfinite(fd)&(np.abs(fd-1)<6*er)
        T.append(tt[kk][ok]);F.append(fd[ok]);E.append(np.full(ok.sum(),er)); med_all.append(med)
    if not T: continue
    dd=depth(*map(np.concatenate,(T,F,E))); mf=np.median(med_all)
    print('neighbour %2d sep %5.1f" G=%.2f flux %.0f e/s: depth %.4f +- %.4f (%.1f sigma) = %.2f e/s  [target dip is ~2.6 e/s]'%(i,g.sep[i],g.phot_g_mean_mag[i],mf,dd[0],dd[1],dd[0]/dd[1],dd[0]*mf))
# (d) quality flags / gaps near transits
tr,qr,sr=z['t'],z['q'],z['s']; ep=np.unique(np.round((t-T0)/P0).astype(int)); R=np.load('pertransit.npy')
x=phase(t); ine=np.abs(x)<0.35*D; oot=(np.abs(x)>D)&(np.abs(x)<5*D); epn=np.round((t-T0)/P0).astype(int)
rows=[]
for k in ep:
    tc=T0+k*P0; a=ine&(epn==k); b=oot&(epn==k)
    if a.sum()<1 or b.sum()<5: continue
    near=(np.abs(tr-tc)<0.25); nflag=np.sum(qr[near]!=0); 
    # distance to nearest data gap (>0.2 d) edge
    edges=np.r_[tr[0],tr[np.where(np.diff(tr)>0.2)[0]],tr[np.where(np.diff(tr)>0.2)[0]+1],tr[-1]]; dg=np.min(np.abs(edges-tc))
    rows.append((k,tc,np.mean(f[b])-np.mean(f[a]),np.std(f[b])/np.sqrt(a.sum()),nflag,dg,np.bitwise_or.reduce(qr[near]) if near.sum() else 0))
R=np.array(rows); np.save('pertransit_psf.npy',R)
w=1/R[:,3]**2; wm=lambda m: (np.sum(R[m,2]*w[m])/w[m].sum(),1/np.sqrt(w[m].sum()),m.sum())
print('transits measured:',len(R)); print('  all: %.4f +- %.4f (n=%d)'%wm(np.ones(len(R),bool)))
print('  transits with a flagged cadence within 6 h: %.4f +- %.4f (n=%d)'%wm(R[:,4]>0)); print('  transits with none: %.4f +- %.4f (n=%d)'%wm(R[:,4]==0))
print('  transits within 1 d of a data gap/edge: %.4f +- %.4f (n=%d)'%wm(R[:,5]<1)); print('  transits >1 d from any gap: %.4f +- %.4f (n=%d)'%wm(R[:,5]>=1))
print('  quality bits seen near transits:',np.unique(R[:,6].astype(int)))
chi=np.sum((R[:,2]-wm(np.ones(len(R),bool))[0])**2*w); print('  constant-depth chi2 %.1f for %d dof; transits >3 sigma detected individually: %d; depth<=0: %d'%(chi,len(R)-1,np.sum(R[:,2]/R[:,3]>3),np.sum(R[:,2]<=0)))
# top-heaviness: remove the 10 deepest transits
o=np.argsort(-R[:,2]/R[:,3]); m=np.ones(len(R),bool); m[o[:10]]=False; print('  after dropping the 10 most significant transits: %.4f +- %.4f (n=%d)'%wm(m))
