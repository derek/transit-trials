import numpy as np, json, sys, os, warnings
warnings.filterwarnings('ignore')
from astropy.timeseries import BoxLeastSquares, LombScargle
import srchk as srch2
def refine(t,f,sd,P0):
    B=t.max()-t.min(); D0=0.13*(P0/10)**(1/3)
    span=D0*P0/(1.5*200)*3  # +-3 semi-coherent steps
    step=0.3*D0*P0/(B)
    P=np.arange(P0-span,P0+span,step)
    durs=np.array([0.33,0.5,0.7,1.0,1.4])*D0
    bls=BoxLeastSquares(t,f,dy=np.full(len(t),sd))
    r=bls.power(P,durs,objective='snr',oversample=20)
    j=np.argmax(r.power)
    return bls,r.period[j],r.transit_time[j],r.duration[j],r.depth[j],r.depth_snr[j]
def stats(t,f,sd,P,t0,D,s_lab):
    ph=((t-t0)/P+0.5)%1-0.5; x=ph*P
    intr=np.abs(x)<D/2
    ep=np.round((t-t0)/P).astype(int)
    out={}
    dep=lambda m: (1-np.mean(f[m]), sd/np.sqrt(max(m.sum(),1))) if m.sum()>0 else (np.nan,np.nan)
    out['depth'],out['depth_e']=dep(intr)
    out['odd'],out['odd_e']=dep(intr&(ep%2==1)); out['even'],out['even_e']=dep(intr&(ep%2==0))
    # secondary: scan phases 0.3-0.7 for max dip of same duration
    xs=((t-t0)/P)%1
    sec=[]; 
    for c in np.arange(0.3,0.7,0.005):
        m=np.abs(xs-c)<D/2/P
        if m.sum()>3: sec.append((1-np.mean(f[m]),c,sd/np.sqrt(m.sum())))
    sec=max(sec) if sec else (np.nan,np.nan,np.nan)
    out['sec'],out['sec_ph'],out['sec_e']=sec
    m5=np.abs(xs-0.5)<D/2/P; out['sec05'],out['sec05_e']=dep(m5)
    # per-transit SNR
    evs=[]
    for e in np.unique(ep[intr]):
        m=intr&(ep==e)
        if m.sum()>=2: evs.append((int(e),(1-np.mean(f[m]))/(sd/np.sqrt(m.sum())),int(m.sum())))
    ev=np.array([v[1] for v in evs]) if evs else np.array([0.])
    out['ntr']=len(evs); out['max_ev_frac']=float(np.max(ev)**2/np.sum(np.clip(ev,0,None)**2)) if np.sum(ev>0) else 1
    out['ev_med']=float(np.median(ev))
    # per-season depth
    sz=[]
    for i in srch2.seasons(t):
        m=intr[i]
        if m.sum()>3: sz.append(round(float((1-np.mean(f[i][m]))/(sd/np.sqrt(m.sum()))),1))
    out['season_snr']=sz
    # shape: depth in central half vs outer half
    cen=np.abs(x)<D/4; edg=intr&~cen
    out['cen'],_=dep(cen); out['edg'],_=dep(edg)
    # folded out-of-transit structure: chi2/dof of binned fold away from transit
    nb=max(int(P/D),10); b=np.floor(xs*nb).astype(int)
    S=np.bincount(b,1-f,nb); C=np.bincount(b,None,nb); g=C>3
    v=np.where(g,S/np.maximum(C,1),0); e=sd/np.sqrt(np.maximum(C,1))
    ph_c=(np.arange(nb)+0.5)/nb; away=g&(np.abs(((ph_c+0.5)%1)-0.5)>1.5*D/P)
    out['oot_chi2']=float(np.mean((v[away]/e[away])**2)) if away.sum() else np.nan
    return out
def vet(tic,P0,lcdir='lcs'):
    fn=f'{lcdir}/{tic}.npz'; t,f,sd=srch2.prep(fn)
    bls,P,t0,D,d,snr=refine(t,f,sd,P0)
    o=dict(tic=tic,P=float(P),t0=float(t0),dur_h=float(D*24),depth_ppm=float(d*1e6),snr=float(snr),sd=float(sd))
    o.update(stats(t,f,sd,P,t0,D,None))
    # LS rotation on undetrended binned
    z=np.load(fn); tt,ff,_=srch2.binlc(np.sort(z['t']),z['f'][np.argsort(z['t'])].astype(float),1/24.)
    ls=LombScargle(tt,ff); fr,pw=ls.autopower(minimum_frequency=1/15,maximum_frequency=12,samples_per_peak=3)
    o['rotP']=float(1/fr[np.argmax(pw)]); o['rotPow']=float(pw.max())
    # centroid in vs out (raw, per sector median-subtracted)
    ph=((z['t']-t0)/P+0.5)%1-0.5; intr=np.abs(ph*P)<D/2; near=(np.abs(ph*P)<3*D)&~intr
    dc=[]
    for c in ['c1','c2']:
        v=z[c].astype(float); s=z['s']; vv=v.copy()
        for sec in np.unique(s):
            m=s==sec; vv[m]=v[m]-np.nanmedian(v[m])
        a=np.nanmean(vv[intr])-np.nanmean(vv[near]); e=np.nanstd(vv[near])/np.sqrt(max(intr.sum(),1))
        dc.append((float(a),float(e)))
    o['cen_shift']=dc
    return o
if __name__=='__main__':
    print(json.dumps(vet(int(sys.argv[1]),float(sys.argv[2])),indent=0))
