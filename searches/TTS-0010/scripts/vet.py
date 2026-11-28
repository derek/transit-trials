# Light-curve vetting of one claimed signal: fold depth/SNR, per-sector (held-out), odd/even,
# secondary eclipse (phase 0.5 and a 0.3-0.7 scan), P/2..P/5 and 2P checks, per-event depths and times.
# Errors: from boxes at 300 random phases of the same light curve (includes red noise), not white noise.
# usage: vet.py <key> <src> [P T0 override]  -> ~/work/out/vet_<key>_<src>.json
import sys,json,os; sys.path.insert(0,'.')
import numpy as np
from cfg import STARS
key,src=sys.argv[1],sys.argv[2]; S=STARS[key]; P,T0,D=S['P'],S['T0'],S['dur']
if len(sys.argv)>4: P,T0=float(sys.argv[3]),float(sys.argv[4])
z=np.load(os.path.expanduser(f"~/work/data/lc_{S['tic']}_{src}.npz")); t,f,sec=z['t'],z['f'],z['sector']
# mask the OTHER claimed signals of the same star
for k2,s2 in STARS.items():
    if k2!=key and s2['tic']==S['tic'] and s2['T0'] is not None and abs(s2['P']-P)>0.01:
        x=(((t-s2['T0'])/s2['P']+0.5)%1-0.5)*s2['P']; m=np.abs(x)>0.6*s2['dur']+0.01; t,f,sec=t[m],f[m],sec[m]
rng=np.random.default_rng(42)
def boxdepth(tc_list,half=0.4*D,near=(0.75*D,0.75*D+0.5)):
    """depth of a box centred on each time in tc_list, relative to a local baseline; returns per-event (depth, n_in)"""
    out=[]
    for tc in tc_list:
        x=t-tc; i=np.abs(x)<half; o=(np.abs(x)>near[0])&(np.abs(x)<near[1])
        if i.sum()<3 or o.sum()<6: out.append((np.nan,0)); continue
        out.append((np.median(f[o])-np.mean(f[i]),int(i.sum())))
    return np.array(out,dtype=float).reshape(-1,2)
def epochs(P_,T0_,phase=0.0):
    n=np.arange(np.floor((t.min()-T0_)/P_)-1,np.ceil((t.max()-T0_)/P_)+2)
    tc=T0_+(n+phase)*P_
    cov=np.array([np.sum(np.abs(t-c)<0.5*D) for c in tc]); full=np.array([np.sum(np.abs(t-c)<0.5*D)/max(1,(D/np.median(np.diff(t))))>0.5 for c in tc])
    return n[cov>0],tc[cov>0]
def fold_depth(P_,T0_,phase=0.0,sel=None):
    n,tc=epochs(P_,T0_,phase)
    if sel is not None: m=np.asarray(sel(n,tc),bool); n,tc=n[m],tc[m]
    if len(tc)==0: return np.nan,0,n
    d=boxdepth(tc); ok=np.isfinite(d[:,0])&(d[:,1]>0)
    if ok.sum()==0: return np.nan,0,n[ok]
    w=d[ok,1]; return float(np.sum(w*d[ok,0])/w.sum()),int(ok.sum()),n[ok]
# noise: same statistic at random phases (avoiding transit and secondary)
def noise(sel=None,nrand=300):
    vals=[]
    for ph in rng.uniform(0.08,0.92,nrand*2):
        if abs(ph-0.5)<0.06: continue
        v,nn,_=fold_depth(P,T0,ph,sel)
        if nn>0: vals.append(v)
        if len(vals)>=nrand: break
    vals=np.array(vals); return float(1.4826*np.median(np.abs(vals-np.median(vals)))),float(np.median(vals))
res=dict(key=key,src=src,P=P,T0=T0,dur_h=D*24,points=int(len(t)),sectors=sorted(set(sec.tolist())))
d0,n0,eps=fold_depth(P,T0); s0,m0=noise(); res.update(depth_ppm=d0*1e6,depth_err_ppm=s0*1e6,snr=d0/s0,n_events=n0,rand_median_ppm=m0*1e6)
# per sector
ps={}
for s in res['sectors']:
    sel=lambda n,tc,s=s: np.array([np.any((sec==s)&(np.abs(t-c)<1)) for c in tc],bool)
    d,nn,_=fold_depth(P,T0,0,sel)
    if nn: e,_=noise(sel,150); ps[int(s)]=dict(depth_ppm=d*1e6,err_ppm=e*1e6,n=nn)
res['per_sector']=ps
# odd / even
for nm,par in [('odd',1),('even',0)]:
    sel=lambda n,tc,par=par: (n.astype(int)%2)==par
    d,nn,_=fold_depth(P,T0,0,sel); e,_=noise(sel,200); res[nm]=dict(depth_ppm=d*1e6,err_ppm=e*1e6,n=nn)
res['odd_even_sigma']=abs(res['odd']['depth_ppm']-res['even']['depth_ppm'])/np.hypot(res['odd']['err_ppm'],res['even']['err_ppm']) if res['odd']['n'] and res['even']['n'] else None
# secondary eclipse: phase 0.5 and scan
d,nn,_=fold_depth(P,T0,0.5); res['secondary']=dict(depth_ppm=d*1e6,err_ppm=s0*1e6,n=nn,sigma=d/s0 if nn else None)
scan=[]
for ph in np.arange(0.3,0.701,0.005):
    d,nn,_=fold_depth(P,T0,ph)
    if nn: scan.append((float(ph),d*1e6,d/s0))
res['secondary_scan_max']=max(scan,key=lambda r:r[2]) if scan else None
# shorter periods P/k: depth at the extra epochs only
alias={}
for kk in [2,3,4,5]:
    vals=[]
    for j in range(1,kk):
        d,nn,_=fold_depth(P,T0,j/kk); 
        if nn: vals.append((j,d*1e6,nn))
    if vals:
        w=np.array([v[2] for v in vals]); dd=np.array([v[1] for v in vals])
        dm=float(np.sum(w*dd)/w.sum()); alias[f'P/{kk}']=dict(extra_epoch_depth_ppm=dm,n=int(w.sum()),
            sigma_below_claimed=float((res['depth_ppm']-dm)/s0/1e6) if True else None)
res['shorter_period_tests']=alias
# per event
D_=boxdepth([T0+n*P for n in eps]); res['events']=[dict(epoch=int(n),tc=float(T0+n*P),depth_ppm=float(d*1e6),n_in=int(m),sector=int(sec[np.argmin(np.abs(t-(T0+n*P)))])) for n,(d,m) in zip(eps,D_)]
dd=np.array([e['depth_ppm'] for e in res['events']]); res['median_over_mean']=float(np.median(dd)/np.mean(dd)) if len(dd) else None
res['max_single_share']=float(np.max(dd)/np.sum(dd[dd>0])) if np.sum(dd>0) else None
os.makedirs(os.path.expanduser('~/work/out'),exist_ok=True)
json.dump(res,open(os.path.expanduser(f'~/work/out/vet_{key}_{src}.json'),'w'),indent=1,default=float)
short={k:v for k,v in res.items() if k!='events'}
print(json.dumps(short,indent=0,default=lambda o: round(float(o),3)))
if len(res['events'])<=30:
    for e in res['events']: print('  ev',e)
