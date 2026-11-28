# Difference-image test (adapted from toi-revet/TIC279475441/scripts/diffcen.py, run-2 lineage).
# Per sector: detrend every pixel (transit-masked running median 0.5-1 d), difference image (out minus in),
# free PSF fit -> offset from the target's own out-of-transit position; stack saved for hostfit.py.
# usage: diffcen.py <key> [inject=none|target|nbr:<source_id>]
import sys,os,json,glob; sys.path.insert(0,'/mnt/project-files/shared-data'); sys.path.insert(0,'.')
import numpy as np, pandas as pd, lccache as lc
from astropy.io import fits; from astropy.wcs import WCS
from astropy.coordinates import SkyCoord; import astropy.units as u
from scipy.optimize import least_squares
from scipy.ndimage import median_filter
from cfg import STARS
key=sys.argv[1]; inj=sys.argv[2] if len(sys.argv)>2 else 'none'; shift=float(sys.argv[3]) if len(sys.argv)>3 else 0.0; scale=float(sys.argv[4]) if len(sys.argv)>4 else 1.5
S=STARS[key]; P,T0,D=S['P'],S['T0'],S['dur']; tic=S['tic']; T0=T0+shift*P
g0=lc.gaia_for_tic(tic); RA,DE,PMRA,PMDE=float(g0['ra']),float(g0['dec']),float(g0['pmra']),float(g0['pmdec'])
gg=pd.read_csv(os.path.expanduser(f'~/work/out/gaia_120_{tic}.csv'))
tcs=None
if key=='A': tcs=np.array([e['tc_btjd'] for e in json.load(open(os.path.expanduser('~/work/out/evfit_A_tc.json')))])+shift*P
others=[s for k,s in STARS.items() if s['tic']==tic and k!=key and s['T0'] is not None]
def phase_x(t):
    if tcs is not None:
        x=np.full(len(t),9.0)
        for c in tcs: w=np.abs(t-c)<P/2; x[w]=t[w]-c
        return x
    return (((t-T0)/P+0.5)%1-0.5)*P
def psf(xx,yy,x0,y0,s): return np.exp(-((xx-x0)**2+(yy-y0)**2)/(2*s*s))
win=1.0 if key=='A' else 0.5
res=[]; stack=[]
for sec,fn in sorted(lc.tesscut(tic,size=15).items()):
    h=fits.open(fn); d=h[1].data; w=WCS(h[2].header)
    t=d['TIME']; fl=d['FLUX'].astype(float); q=(d['QUALITY']==0)&np.isfinite(t)&np.all(np.isfinite(fl),axis=(1,2)); t=t[q]; fl=fl[q]
    if len(t)<200: continue
    yr=2016+(np.median(t)+2457000-2457389.0)/365.25; dt=yr-2016
    tc=SkyCoord((RA+PMRA*dt/3.6e6/np.cos(np.radians(DE)))*u.deg,(DE+PMDE*dt/3.6e6)*u.deg)
    px,py=[float(v) for v in w.world_to_pixel(tc)]
    yy,xx=np.mgrid[:fl.shape[1],:fl.shape[2]]
    x=phase_x(t); ine=np.abs(x)<0.35*D; intr=np.abs(x)<0.8*D
    for o in others:
        xo=(((t-o['T0'])/o['P']+0.5)%1-0.5)*o['P']; bad=np.abs(xo)<0.8*o['dur']; ine&=~bad; intr|=bad
    if ine.sum()<3: continue
    O0=np.median(fl,0); box=(np.abs(xx-px)<=2.5)&(np.abs(yy-py)<=2.5)
    if inj!='none':
        ro=least_squares(lambda p:((p[0]*psf(xx,yy,p[1],p[2],p[3])+p[4]-O0)[box]),[O0[box].max(),px,py,0.8,np.median(O0)],bounds=([0,px-1.5,py-1.5,0.4,-np.inf],[np.inf,px+1.5,py+1.5,2,np.inf]))
        A0,ox0,oy0,s0=ro.x[:4]; dep=scale*S['depth']
        if inj=='target': X,Y,amp=ox0,oy0,dep*A0*2*np.pi*s0**2
        else:
            sid=int(inj.split(':')[1]); r_=gg[gg.source_id==sid].iloc[0]
            cn=SkyCoord(r_.ra*u.deg,r_.dec*u.deg); X,Y=[float(v) for v in w.world_to_pixel(cn)]; X+=ox0-px; Y+=oy0-py
            amp=dep*A0*2*np.pi*s0**2   # same lost flux as the dip on the target
        fl=fl.copy(); fl[np.abs(x)<0.5*D]-=amp*psf(xx,yy,X,Y,s0)[None]/(2*np.pi*s0**2)
    cad=np.median(np.diff(t)); n=int(win/cad)|1; R=np.empty_like(fl)
    for seg in np.split(np.arange(len(t)),np.where(np.diff(t)>0.3)[0]+1):
        if len(seg)<n//2 or intr[seg].all(): R[seg]=np.nan; continue
        y=fl[seg].copy(); m=intr[seg]; tt=t[seg]
        if m.any():
            yf=y.reshape(len(seg),-1)
            for j in range(yf.shape[1]): yf[m,j]=np.interp(tt[m],tt[~m],yf[~m,j])
            y=yf.reshape(y.shape)
        R[seg]=fl[seg]-median_filter(y,size=(n,1,1),mode='nearest')
    gd=np.all(np.isfinite(R),axis=(1,2)); oot=gd&~intr; a=gd&ine
    if a.sum()<3: continue
    Dimg=-R[a].mean(0); E=R[oot].std(0)/np.sqrt(a.sum())
    bad=~(np.isfinite(E)&(E>0)&np.isfinite(Dimg)); E[bad]=1e30; Dimg[bad]=0
    O=np.median(fl[oot],0)
    ro=least_squares(lambda p:((p[0]*psf(xx,yy,p[1],p[2],p[3])+p[4]-O)[box]),[O[box].max(),px,py,0.8,np.median(O)],bounds=([0,px-1.5,py-1.5,0.4,-np.inf],[np.inf,px+1.5,py+1.5,2,np.inf]))
    A0,ox,oy,s=ro.x[:4]
    rd=least_squares(lambda p:((p[0]*psf(xx,yy,p[1],p[2],s)+p[3]-Dimg)/E).ravel(),[max(Dimg[box].max(),1e-3),ox,oy,0],bounds=([-np.inf,ox-3,oy-3,-np.inf],[np.inf,ox+3,oy+3,np.inf]))
    J=rd.jac; cov=np.linalg.pinv(J.T@J)*max(np.sum(rd.fun**2)/(rd.fun.size-4),1)
    c0=w.pixel_to_world(ox,oy); c1=w.pixel_to_world(rd.x[1],rd.x[2])
    dE=(c1.ra.deg-c0.ra.deg)*np.cos(np.radians(DE))*3600; dN=(c1.dec.deg-c0.dec.deg)*3600
    ex,ey=np.sqrt(cov[1,1])*21,np.sqrt(cov[2,2])*21
    res.append(dict(sector=int(sec),nin=int(a.sum()),depth=float(rd.x[0]/A0),depth_e=float(np.sqrt(cov[0,0])/A0),dE=float(dE),dN=float(dN),
                    err=float(np.hypot(ex,ey)/np.sqrt(2)),oot_offset_from_gaia=float(c0.separation(tc).arcsec),psf_sigma=float(s)))
    stack.append((int(sec),Dimg,E,O,px,py,ox,oy,yr,fn))
    print(sec,{k:round(v,3) if isinstance(v,float) else v for k,v in res[-1].items()},flush=True)
tag=f'{key}_{inj.replace(":","_")}'+(f'_s{shift}' if shift else '')+(f'_x{scale}' if len(sys.argv)>4 else '')
json.dump(res,open(os.path.expanduser(f'~/work/out/diffcen_{tag}.json'),'w'),indent=0)
r=[x for x in res if x['err']<60 and x['psf_sigma']<1.5]
w_=np.array([1/x['err']**2 for x in r]); dE=np.array([x['dE'] for x in r]); dN=np.array([x['dN'] for x in r])
mE=np.sum(w_*dE)/w_.sum(); mN=np.sum(w_*dN)/w_.sum(); e=1/np.sqrt(w_.sum())
chi=np.sum(w_*((dE-mE)**2+(dN-mN)**2))/max(2*len(r)-2,1); ee=e*max(1,np.sqrt(chi))
summ=dict(tag=tag,sectors_used=[x['sector'] for x in r],mean_dE=float(mE),mean_dN=float(mN),err=float(ee),chi2r=float(chi),offset=float(np.hypot(mE,mN)),offset_sigma=float(np.hypot(mE,mN)/ee))
print(json.dumps(summ)); json.dump(summ,open(os.path.expanduser(f'~/work/out/diffcen_{tag}_summary.json'),'w'),indent=1)
np.save(os.path.expanduser(f'~/work/out/stack_{tag}.npy'),np.array(stack,dtype=object),allow_pickle=True)
