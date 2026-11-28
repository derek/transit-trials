# Pixel test for the single event of TIC 193980106 (sector 83, TESScut 21x21 cutout):
# per-pixel linear baseline from +-0.6 d around the event (event masked), difference image = baseline - in-event.
# Then fit the difference image with one Gaussian PSF placed at each Gaia star (G<17) within 120"; the star
# whose PSF fits best hosts the dip. Control: inject a fake dip on the target in the same pixels and re-run.
import numpy as np,sys,json
from astropy.io import fits; from astropy.wcs import WCS
sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
TC=3575.8388; D=6.3/24
h=fits.open('/root/.cache/lccache/tesscut/0193/tic193980106/s0083_21x21.fits')
d=h[1].data; w=WCS(h[2].header); t=d['TIME']; F=d['FLUX'].astype(float); q=d['QUALITY']
ok=(q==0)&np.isfinite(t)&np.all(np.isfinite(F),axis=(1,2)); t=t[ok]; F=F[ok]
g=lc.gaia_cone(193980106,radius_arcsec=150); g=g[g.phot_g_mean_mag<17].copy()
# proper motion to TESS epoch (2024.7)
dt=2024.7-2016.0
ra=g.ra+g.pmra.fillna(0)/3.6e6/np.cos(np.radians(g.dec))*dt; de=g.dec+g.pmdec.fillna(0)/3.6e6*dt
x,y=w.all_world2pix(ra,de,0); g['x']=x; g['y']=y
win=np.abs(t-TC)<0.4*D; side=(np.abs(t-TC)>0.6*D)&(np.abs(t-TC)<0.6)
def diffimg(F):
    A=np.vstack([np.ones(side.sum()),t[side]-TC]).T
    co,_,_,_=np.linalg.lstsq(A,F[side].reshape(side.sum(),-1),rcond=None)
    base=(np.vstack([np.ones(win.sum()),t[win]-TC]).T@co).reshape(win.sum(),*F.shape[1:])
    DI=(base-F[win]).mean(0)
    res=F[side]-(A@co).reshape(side.sum(),*F.shape[1:]); E=res.std(0)/np.sqrt(win.sum())*1.5   # 1.5: allow red noise
    return DI,E,F[side].mean(0)
DI,E,IM=diffimg(F)
ny,nx=IM.shape; YY,XX=np.mgrid[:ny,:nx]
t0=g.iloc[0]
# PSF width from the direct image of the target
def gau(x0,y0,s): G=np.exp(-((XX-x0)**2+(YY-y0)**2)/(2*s*s)); return G/G.sum()
best=None
for s in np.arange(0.6,1.6,0.05):
    m=np.abs(XX-t0.x)<3; m&=np.abs(YY-t0.y)<3; G=gau(t0.x,t0.y,s)
    a=(G[m]*IM[m]).sum()/(G[m]**2).sum(); c2=((IM[m]-a*G[m])**2).sum()
    if best is None or c2<best[0]: best=(c2,s)
S=best[1]
def hostfit(DI,E):
    out=[]
    for r in g.itertuples():
        G=gau(r.x,r.y,S); wgt=1/E**2; a=(G*DI*wgt).sum()/(G*G*wgt).sum(); chi=(((DI-a*G)/E)**2).sum()
        out.append((r.source_id,round(r.sep_arcsec,1),round(r.phot_g_mean_mag,2),chi,a))
    out.sort(key=lambda z:z[3]); return out
H=hostfit(DI,E)
# flux-weighted centroid of the difference image vs target
m=(np.hypot(XX-t0.x,YY-t0.y)<3)
cx=(DI[m]*XX[m]).sum()/DI[m].sum(); cy=(DI[m]*YY[m]).sum()/DI[m].sum()
res=dict(psf_sigma_pix=float(S),target_xy=[float(t0.x),float(t0.y)],diff_centroid_xy=[float(cx),float(cy)],
  offset_arcsec=float(np.hypot(cx-t0.x,cy-t0.y)*21),
  host_ranking=[dict(source_id=int(a),sep=b,G=c,chi2=float(round(d_,1)),amp=float(e)) for a,b,c,d_,e in H[:6]],
  dchi2_next_vs_best=float(H[1][3]-H[0][3]))
# CONTROL: fake 0.68% dip injected on the target's PSF (scaled to the target's flux) at a quiet time
TCf=TC-3.0; inj=F.copy(); Gt=gau(t0.x,t0.y,S); flux_t=(Gt*IM).sum()/(Gt*Gt).sum()
mf=np.abs(t-TCf)<0.5*D; inj[mf]-=0.0068*flux_t*Gt
tsave=TC; TC=TCf; win=np.abs(t-TC)<0.4*D; side=(np.abs(t-TC)>0.6*D)&(np.abs(t-TC)<0.6)
DIc,Ec,_=diffimg(inj); Hc=hostfit(DIc,Ec)
res['control_best_host']=[int(Hc[0][0]),Hc[0][1],float(round(Hc[1][3]-Hc[0][3],1))]
# NULL: same diff-image at 40 random quiet times -> how often does any non-target star 'win' by chance
rng=np.random.default_rng(3); wins=[]
for tt in rng.uniform(t.min()+1,t.max()-1,60):
    if abs(tt-tsave)<1: continue
    TC=tt; win=np.abs(t-TC)<0.4*D; side=(np.abs(t-TC)>0.6*D)&(np.abs(t-TC)<0.6)
    if win.sum()<10 or side.sum()<30: continue
    a,b,_=diffimg(F); wins.append(float((a/b)[np.hypot(XX-t0.x,YY-t0.y)<2].sum()))
res['null_target_signal_sigma_p99']=float(np.percentile(np.abs(wins),99)) if wins else None
TC=tsave; win=np.abs(t-TC)<0.4*D; side=(np.abs(t-TC)>0.6*D)&(np.abs(t-TC)<0.6); a,b,_=diffimg(F); res['event_target_signal_sigma']=float((a/b)[np.hypot(XX-t0.x,YY-t0.y)<2].sum())
res['depth_from_pixels']=float(H[0][4]/flux_t) if H[0][0]==t0.source_id else None
json.dump(res,open('c1/pix.json','w'),indent=1); print(json.dumps(res,indent=1))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,3,figsize=(14,4.5))
for a_,im,ti in zip(ax,[IM,DI,DI/E],['mean image','difference (out - in)','difference / error']):
    p=a_.imshow(im,origin='lower',cmap='viridis'); plt.colorbar(p,ax=a_); a_.set_title(ti)
    a_.plot(g.x,g.y,'r+',ms=6); a_.plot(t0.x,t0.y,'wx',ms=10)
    for r in g[g.phot_g_mean_mag<13.5].itertuples(): a_.annotate(f'G{r.phot_g_mean_mag:.1f}',(r.x,r.y),color='w',fontsize=7)
plt.tight_layout(); plt.savefig('c1/pix.png',dpi=70)
