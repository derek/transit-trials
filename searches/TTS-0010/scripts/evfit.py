# Per-event fit for a long-period signal: transit shape fixed (authors' k, b, a/R*), free mid-time,
# free depth scale and a quadratic baseline over +-0.8 d. Errors: delta-chi2=1 x red-noise beta.
# usage: evfit.py <key> <src> k b aR  -> out/evfit_<key>_<src>.json
import sys,json,os; sys.path.insert(0,'.')
import numpy as np, batman
from cfg import STARS
key,src=sys.argv[1],sys.argv[2]; k,b,aR=map(float,sys.argv[3:6]); S=STARS[key]; P,T0,D=S['P'],S['T0'],S['dur']
z=np.load(os.path.expanduser(f"~/work/data/lc_{S['tic']}_{src}.npz")); t,f,sec,cad,bkg=z['t'],z['f'],z['sector'],z['cad'],z['bkg']
U=[0.39,0.21] if S['tic']==402710280 else [0.45,0.20]
inc=np.degrees(np.arccos(b/aR))
def model(tt,tc,c):
    pm=batman.TransitParams(); pm.t0=tc; pm.per=P; pm.rp=k; pm.a=aR; pm.inc=inc; pm.ecc=0; pm.w=90; pm.u=U; pm.limb_dark='quadratic'
    return batman.TransitModel(pm,tt,supersample_factor=max(1,int(c/0.0014)),exp_time=c).light_curve(pm)
out=[]
n0=np.arange(np.floor((t.min()-T0)/P)-1,np.ceil((t.max()-T0)/P)+2)
for n in n0:
    tp=T0+n*P; w=np.abs(t-tp)<0.8
    if np.sum(np.abs(t[w]-tp)<0.5*D)<5: continue
    tt,ff,c=t[w],f[w],float(np.median(cad[w]))
    grid=np.arange(-0.12,0.12001,0.5/1440); chi=[]
    for dt in grid:
        m=model(tt,tp+dt,c)-1
        A=np.vstack([np.ones_like(tt),tt-tp,(tt-tp)**2,m]).T
        a,res,_,_=np.linalg.lstsq(A,ff,rcond=None); r=ff-A@a; chi.append((np.sum(r**2),a[3],r))
    i=int(np.argmin([x[0] for x in chi])); s2=chi[i][0]/(len(tt)-5); C=np.array([x[0] for x in chi])/s2
    ok=C-C[i]<1; lo,hi=grid[ok].min(),grid[ok].max(); r=chi[i][2]
    # red-noise beta from 10-60 min bins
    betas=[]
    for bm in [10,20,30,45,60]:
        nb=max(1,int(round(bm/1440/c))); 
        if nb<2: continue
        m_=len(r)//nb*nb; rb=r[:m_].reshape(-1,nb).mean(1); betas.append(np.std(rb)/(np.std(r)/np.sqrt(nb))*np.sqrt(len(rb)/(len(rb)-1)))
    beta=max(1.0,float(np.median(betas))) if betas else 1.0
    m=model(tt,tp+grid[i],c)-1; A=np.vstack([np.ones_like(tt),tt-tp,(tt-tp)**2,m]).T
    cov=np.linalg.inv(A.T@A)*s2
    depth_model=-(model(np.array([tp+grid[i]]),tp+grid[i],0.0007)[0]-1)*chi[i][1]
    cover=np.sum(np.abs(tt-(tp+grid[i]))<0.5*D)*c/D
    # background change at the event (scattered light check)
    bb=bkg[w]; inb=np.abs(tt-(tp+grid[i]))<0.5*D
    out.append(dict(epoch=int(n),sector=int(np.median(sec[w])),cad_s=round(c*86400),tc_btjd=float(tp+grid[i]),tc_err_min=float((hi-lo)/2*1440*beta),
        oc_min=float(grid[i]*1440),scale=float(chi[i][1]),scale_err=float(np.sqrt(cov[3,3])*beta),depth_ppm=float(depth_model*1e6),
        depth_err_ppm=float(depth_model*1e6*np.sqrt(cov[3,3])*beta/max(chi[i][1],1e-9)),beta=beta,sigma_ppm=float(np.sqrt(s2)*1e6),coverage=float(cover),
        n=int(len(tt)),bkg_in_over_out=float(np.median(bb[inb])/np.median(bb[~inb])) if inb.any() and (~inb).any() and np.median(bb[~inb])!=0 else None))
    print({kk:(round(v,4) if isinstance(v,float) else v) for kk,v in out[-1].items()})
json.dump(out,open(os.path.expanduser(f'~/work/out/evfit_{key}_{src}.json'),'w'),indent=1)
